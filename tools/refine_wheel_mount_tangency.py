"""One native parameter-edit experiment for four localized NM1 pad tangencies.

The retained rejected model is immutable. Only two floorbar driving widths and
the positive floorbar's persisted placement are edited through native tools.
The existing planned receiving-cell work runs only after the native mesh gate.
"""
from datetime import datetime, timezone
import hashlib
import io
import json
import math
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode = True
from rebuild_wheel_mount import (ROOT, OUT, NATIVE, SOURCE, SOURCE_SHA, CANONICAL,
    CANONICAL_SHA, DEFAULT_EXECUTABLE, NativeCadClient, Inspector, sha, bind,
    require, save_native, write, repair_M3, hex_z, cylinder_z, mesh_review,
    compact_native_stl, occurrences, good_pair, find_base64, GEOMETRY)

DONOR = NATIVE / "NM1-clean-rebuild-rejected.limo"
DONOR_SHA = "e6d64e5d506e33e464c3477ad90d504f5c3040c577f4a075b72ff06c19f86c4e"
REPORT = OUT / "native-NM1-tangency-correction.json"
DEST = NATIVE / "Roller-300-NM1-wheel-mount-final.limo"
FAIL = NATIVE / "NM1-tangency-correction-rejected.limo"
WITNESS = NATIVE / "NM1-final-hardware-witness.limo"


def export_stl(c, body, record, save):
    args = {"body_ids": [body], "scope": "definition",
            "linear_deflection": .03, "angular_deflection": .15}
    result = c._request("tools/call", {"name": "solid_export_stl", "arguments": args})
    if result.get("isError"):
        require(len(json.dumps(result)) < 64000, "Bound native failure response")
        record["native_export_failure"] = {"arguments": args, "raw_response": result}
        save()
        raise RuntimeError("Native STL export rejected; exact bounded native response retained")
    value = result.get("structuredContent")
    if value is None:
        values = [json.loads(x["text"]) for x in result.get("content", []) if x.get("type") == "text"]
        require(len(values) == 1, "Unexpected export response")
        value = values[0]
    return find_base64(value)[1]


def main():
    require(not REPORT.exists() and not DEST.exists() and not FAIL.exists(), "Experiment already attempted")
    require(sha(DONOR) == DONOR_SHA and sha(SOURCE) == SOURCE_SHA and sha(CANONICAL) == CANONICAL_SHA, "Input pin changed")
    old = json.loads((OUT / "native-NM1-final.json").read_text())
    with zipfile.ZipFile(DONOR) as z: text = z.read("model.json").decode()
    donor = json.loads(text)
    with zipfile.ZipFile(SOURCE) as z: original = json.loads(z.read("model.json"))
    manifest = DEFAULT_EXECUTABLE.parent / "runtime-manifest.json"
    require(all(sha(DEFAULT_EXECUTABLE.parent / p["path"]) == p["sha256"] for p in json.loads(manifest.read_text())["payload"]), "Installed runtime changed")
    record = {"schema_version": 1, "revision": "NM1-local-pad-tangency-correction",
        "run_complete": False, "status": "IN PROGRESS", "owner": "Roller-300",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "native_output_budget_bytes": 26*1024*1024, "study_output_budget_bytes": 32*1024*1024,
        "release_condition": "Retain native candidate and bounded diagnostics while referenced; preserve all donor evidence.",
        "inputs": {"R2_native_source": bind(SOURCE), "canonical": bind(CANONICAL),
            "rejected_donor": bind(DONOR), "rejected_author_record": bind(OUT / "native-NM1-final.json"),
            "localized_export_evidence": bind(OUT / "verification-native-replay.json"),
            "authoring_tool": bind(Path(__file__)), "native_client": bind(ROOT / "tools/native_cad_client.py"),
            "planned_work_helper": bind(ROOT / "tools/rebuild_wheel_mount.py"),
            "budget_reallocation": bind(OUT / "budget-reallocation.json")},
        "native_build": {"executable_sha256": sha(DEFAULT_EXECUTABLE), "runtime_manifest_sha256": sha(manifest), "all_payload_hashes_match": True},
        "parts": old["parts"], "candidate_frame_body_id": 96, "historical_replaced_body_ids": [61],
        "design": dict(old["design"], floor_bar_X_mm=[[-26,-11.8],[11.8,26]]),
        "native_parameter_edits": [], "native_sections": [], "native_component_pairs": [],
        "native_hardware_void_pairs": [], "exports": {}, "candidate_geometry_accepted": False,
        "physical_fit_qualified": False, "strength_qualified": False, "FEA_performed": False,
        "silent_behavior_qualified": False, "journal_cantilever_eliminated": False,
        "full_chassis_screen_performed": False, "input_travel_qualified": False}
    def save():
        raw = (json.dumps(record, indent=2) + "\n").encode()
        require(len(raw) < 2*1024*1024, "Bound report")
        REPORT.write_bytes(raw)
    save()
    with NativeCadClient(timeout_seconds=180) as c:
        try:
            print("Load pinned rejected NM1 for one native parameter edit", flush=True)
            loaded = c.call("cad_load_project_model", {"model_json": text})
            require(not loaded["scene"]["errors"], "Donor replay errors")
            for name in ["NM1 CLEAN floorbar -1", "NM1 CLEAN floorbar 1"]:
                c.call("sketch_edit", {"name": name})
                c.call("sketch_edit_dimension", {"constraint_id": 5, "text": "14.2"})
                c.call("sketch_finish", {})
                record["native_parameter_edits"].append({"tool": "sketch_edit_dimension", "sketch_name": name, "constraint_id": 5, "old_width_mm": 14, "new_width_mm": 14.2})
                save()
            request = {"body_ids": [146], "translation": {"x": 11.8, "y": 30, "z": 47.9},
                "rotation": [0,0,0,1], "pivot": {"x":0,"y":0,"z":123}, "copy": False}
            c.call("solid_edit_move_copy", {"feature_id": 578, "request": request})
            record["native_parameter_edits"].append({"tool": "solid_edit_move_copy", "feature_id": 578, "old_translation_X_mm": 12, "request": request})
            edited = json.loads(c.call("cad_project_model", {})["value"])
            for key in GEOMETRY:
                require(edited[key][:len(original[key])] == original[key], "Original source table changed: " + key)
            changes = [x["feature_id"] for x,y in zip(edited["body_features"], donor["body_features"]) if x != y]
            require(changes == [578] and len(edited["body_features"]) == len(donor["body_features"]), "Unexpected native body edit")
            changed_sketches = [x["name"] for x,y in zip(edited["sketches"], donor["sketches"]) if x != y]
            require(set(changed_sketches) == {"NM1 CLEAN floorbar -1", "NM1 CLEAN floorbar 1"}, "Unexpected sketch edit")
            record["native_edit_scope_verified"] = {"changed_sketches": changed_sketches, "changed_body_feature_ids": changes, "all_original_R2_tables_preserved": True}
            a = Inspector(c); a.ids = {b["id"] for b in a.bodies()}
            for plane, offset in [("xy",100),("xz",40),("yz",19),("xy",52)]:
                args = {"body_id":137,"plane":plane,"offset_mm":offset,"include_cutaway":False,"deflection_mm":.01}
                record["native_sections"].append({"arguments":args,"result":c.call("solid_section_review",args)})
                save()
            raw = export_stl(c,137,record,save)
            binary, serialization = compact_native_stl(raw); mesh = mesh_review(binary)
            record["fresh_support_mesh_gate"] = mesh; save()
            require(mesh["connected_components"] == 1 and mesh["boundary_edge_count"] == 0 and mesh["nonmanifold_edge_count"] == 0, "Edited support mesh is not one closed connected solid")
            print("Localized floorbar edit passed native export and connected mesh gate", flush=True)
            repair_M3(a,record); save()
            ids = set(record["parts"].values()) | {96}
            c.call("project_set_visibility", {"hidden_body_ids":[61],"hidden_datum_plane_ids":original["visibility"]["hidden_datum_plane_ids"],"hidden_sketch_names":original["visibility"]["hidden_sketch_names"]})
            c.call("cad_set_document_name", {"name":"Roller-300 NM1 continuous support candidate - physical fit and strength HOLD"})
            for name,visible in [("16 NM1 continuous support and flat frame pads",[137,96]),("17 NM1 complete wheel mount candidate",list(ids))]:
                c.call("upsert_named_view", {"name":name,"visible_body_ids":visible,"camera":{"position":[260,380,250],"target":[0,90,115],"up":[0,0,1]}})
            final = save_native(c,DEST)
            require(final["views"][:15] == original["views"], "Donor view object changed")
            record.update(native_project=bind(DEST), native_feature_count=len(final["document"]["history"]["features"]), source_view_objects_preserved=True,
                native_operation_suffix=final["body_features"][len(original["body_features"]):], native_error_count=0)
            clean = c.call("cad_project_model", {})["value"]
            save(); print("STABLE FINAL NATIVE " + json.dumps(record["native_project"]), flush=True)
            by = {r["body_id"]:r for r in occurrences(c,ids)}
            for changed in [137,96,1,71]:
                for name,other in [*record["parts"].items(),("candidate-frame",96)]:
                    if other == changed: continue
                    contact = (changed == 137 and name in ["bearing-reference-1","bearing-reference-2","fixed-end-cap","candidate-frame"]) or (changed == 96 and other == 137) or (changed == 1 and name in ["bearing-reference-1","bearing-reference-2","bearing-retainer"]) or (changed == 71 and other == 137)
                    record["native_component_pairs"].append({"changed_body_id":changed,"other_name":name,"other_body_id":other,"native_query":good_pair(c,by,changed,other,contact=contact)})
                    save()
                print("Focused module pairs completed for body " + str(changed), flush=True)
            witnesses=[]
            for x in [-19,19]:
                for row in [57.5,92.5]:
                    b=hex_z(a,f"NM1 WITNESS AF7 M4nut {x} {row}",7,55.4,60.6,x,row)
                    witnesses.append({"role":"AF7 maximum nut envelope through washer tolerance","body_id":b,"target_body_id":137})
                    b=cylinder_z(a,f"NM1 WITNESS upperwasherD12 {x} {row}",12,54.5,55.6,x,row)
                    witnesses.append({"role":"OD12 filled conservative upperwasher envelope","body_id":b,"target_body_id":137})
                    b=cylinder_z(a,f"NM1 WITNESS passageD4.4 {x} {row}",4.4,39,70,x,row)
                    for target in [137,96]: witnesses.append({"role":"D4.4 throughpassage","body_id":b,"target_body_id":target})
            for i in range(3):
                t=(i+.5)*2*math.pi/3;b=a.ring(f"NM1 WITNESS originaltieheaddriver {i+1}",6.2,0,29.9,59,(9.25*math.cos(t),123-9.25*math.sin(t)))
                witnesses.append({"role":"original tie head seat and driver space","body_id":b,"target_body_id":137})
            by={r["body_id"]:r for r in occurrences(c,{137,96}|{w["body_id"] for w in witnesses})}
            for w in witnesses:
                record["native_hardware_void_pairs"].append({"witness":w,"native_query":good_pair(c,by,w["target_body_id"],w["body_id"],contact=True)})
                save()
            save_native(c,WITNESS);record["native_hardware_witness_project"]=bind(WITNESS);save()
            require(not c.call("cad_load_project_model",{"model_json":clean})["scene"]["errors"], "Final clean replay failed")
            stream=io.BytesIO()
            with zipfile.ZipFile(stream,"w",zipfile.ZIP_DEFLATED) as z:
                for name,body in [("fixed-spindle",137),("candidate-frame",96),("wheel-core",1),("fixed-end-cap",71)]:
                    raw=export_stl(c,body,record,save);binary,serialization=compact_native_stl(raw);mesh=mesh_review(binary)
                    require(mesh["connected_components"]==1 and mesh["boundary_edge_count"]==0 and mesh["nonmanifold_edge_count"]==0,"Final mesh failed: "+name)
                    path=NATIVE/("NM1-final-"+name+".stl");write(path,binary);z.writestr(name+"-native.stl",raw)
                    rec={**bind(path),"body_id":body,"mesh_review":mesh,"native_ASCII_member":name+"-native.stl","native_ASCII_sha256":hashlib.sha256(raw).hexdigest(),"serialization_geometry_proof":serialization}
                    if name in ["fixed-spindle","candidate-frame"]:
                        _,step=find_base64(c.call("solid_export_step",{"body_ids":[body]}));z.writestr(name+".step",step)
                        rec.update(STEP_member=name+".step",STEP_sha256=hashlib.sha256(step).hexdigest(),STEP_bytes=len(step))
                    record["exports"][name]=rec;save();print("Final native closed export: "+name,flush=True)
            path=NATIVE/"NM1-final-native-exports.zip";write(path,stream.getvalue());record["native_export_archive"]=bind(path)
        except Exception as error:
            record.update(run_complete=True,candidate_geometry_accepted=False,print_ready=False,status="REJECTED local tangency experiment or downstream gate: "+str(error))
            try:
                if not FAIL.exists():save_native(c,FAIL)
                record["rejected_native_project"]=bind(FAIL)
            except Exception as recovery:record["recovery_error"]=str(recovery)
            save();print(json.dumps({"rejected":True,"error":str(error)}),flush=True);return
    require(sha(DONOR)==DONOR_SHA and sha(SOURCE)==SOURCE_SHA and sha(CANONICAL)==CANONICAL_SHA,"Immutable input changed")
    record.update(run_complete=True,candidate_geometry_accepted=True,print_ready=False,
        status="NM1 native geometric module candidate complete; independent chassis/entry/replay and all physical strength gates remain separate",
        source_saved_file_unchanged=True,canonical_saved_file_unchanged=True,rejected_donor_unchanged=True)
    save();print(json.dumps({"native_project":record["native_project"],"native_export_archive":record["native_export_archive"]}),flush=True)


if __name__ == "__main__": main()
