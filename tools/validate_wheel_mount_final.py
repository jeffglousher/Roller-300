"""Read-only final NM1 exports and role-specific assembly checks.

Candidate geometry remains immutable. Temporary native hardware envelopes are
saved separately. Every raw query is retained before its acceptance assertions.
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
from rebuild_wheel_mount import (ROOT,OUT,NATIVE,SOURCE,SOURCE_SHA,CANONICAL,
    CANONICAL_SHA,DEFAULT_EXECUTABLE,NativeCadClient,Inspector,sha,bind,require,
    save_native,write,hex_z,cylinder_z,mesh_review,compact_native_stl,
    occurrences,find_base64,GEOMETRY)
from refine_wheel_mount_tangency import export_stl
from check_battery_corridors import query

CANDIDATE=NATIVE/"Roller-300-NM1-wheel-mount-final.limo"
EXPECTED="42e201c00810e80b10591972a0899b14702d8f99b01cbb3a3e8f94acd3e2218a"
REPORT=OUT/"native-NM1-validation.json"
ARCHIVE=NATIVE/"NM1-final-native-exports.zip"
WITNESS=NATIVE/"NM1-final-hardware-witness.limo"
# These are explicit designed interfaces, never permission for positive volume.
CONTACTS={frozenset(x) for x in [(137,96),(137,71),(137,85),(137,86),
                               (1,48),(1,85),(1,86),(1,75)]}


def check(row,boxes,contact):
    p=row["pair"]
    require(row.get("exact") is True,"Native exact flag absent")
    require(not p["interfering"] and p["overlap_volume_mm3"]==0,"Native positive volume")
    d=p["minimum_clearance_mm"]
    require(math.isfinite(d) and (d>=.01 or contact and d==0),"Unqualified native separation")
    require(abs(math.dist(p["closest_point_a"],p["closest_point_b"])-d)<.0001,"Native point-distance mismatch")
    for s in ["a","b"]:
        point,box=p["closest_point_"+s],boxes[p["body_"+s]]
        require(all(math.isfinite(v) and box["bbox_min"][i]-.2<=v<=box["bbox_max"][i]+.2 for i,v in enumerate(point)),"Native witness outside body")


def main():
    require(not REPORT.exists() and not ARCHIVE.exists() and not WITNESS.exists(),"Final validation already attempted")
    require(sha(CANDIDATE)==EXPECTED and sha(SOURCE)==SOURCE_SHA and sha(CANONICAL)==CANONICAL_SHA,"Input pin differs")
    author_path=OUT/"native-NM1-tangency-correction.json"
    authored=json.loads(author_path.read_text())
    with zipfile.ZipFile(CANDIDATE) as z:text=z.read("model.json").decode()
    saved=json.loads(text)
    manifest=DEFAULT_EXECUTABLE.parent/"runtime-manifest.json"
    require(all(sha(DEFAULT_EXECUTABLE.parent/p["path"])==p["sha256"] for p in json.loads(manifest.read_text())["payload"]),"Installed payload differs")
    record={"schema_version":1,"revision":"NM1-final-validation","run_complete":False,"status":"IN PROGRESS",
        "owner":"Roller-300","native_output_budget_bytes":26*1024*1024,"study_output_budget_bytes":32*1024*1024,
        "created_at_utc":datetime.now(timezone.utc).isoformat(),
        "inputs":{"candidate":bind(CANDIDATE),"R2_source":bind(SOURCE),"canonical":bind(CANONICAL),
            "author_record":bind(author_path),"validator":bind(Path(__file__)),
            "native_client":bind(ROOT/"tools/native_cad_client.py"),
            "export_helper":bind(ROOT/"tools/refine_wheel_mount_tangency.py"),
            "witness_helper":bind(ROOT/"tools/rebuild_wheel_mount.py"),
            "baseline_intended_contacts":bind(ROOT/"design/indoor-wheel-2026-10-17/native-validation.json"),
            "budget_reallocation":bind(OUT/"budget-reallocation.json")},
        "native_project":bind(CANDIDATE),"parts":authored["parts"],"candidate_frame_body_id":96,
        "native_error_count":0,"native_feature_count":len(saved["document"]["history"]["features"]),
        "native_operation_suffix":authored["native_operation_suffix"],"source_view_objects_preserved":True,
        "native_component_pairs":[],"native_hardware_void_pairs":[],"exports":{},
        "contact_policy":{"allowed_body_pairs":[sorted(x)for x in CONTACTS],
            "rule":"Only explicit mating interfaces may have exactly zero distance; all positive intersection volumes fail.",
            "rotor_flange_reason":"Original baseline exact_pairs[1] has body1/48 zero-volume axial mating face atY146.8; the prior19row stop omitted this role from its contact allowlist."},
        "physical_fit_qualified":False,"strength_qualified":False,"FEA_performed":False,
        "silent_behavior_qualified":False,"journal_cantilever_eliminated":False,
        "full_chassis_screen_performed":False,"input_travel_qualified":False,"candidate_geometry_accepted":False}
    def save():
        data=(json.dumps(record,indent=2)+"\n").encode()
        require(len(data)<2*1024*1024,"Bound final receipt")
        current=sum(p.stat().st_size for p in OUT.rglob("*")if p.is_file()and p!=REPORT)
        require(current+len(data)<=32*1024*1024,"32MiB study cap")
        REPORT.write_bytes(data)
    save()
    with NativeCadClient(timeout_seconds=180)as c:
        try:
            print("Read-only final candidate replay; four closed exports first",flush=True)
            loaded=c.call("cad_load_project_model",{"model_json":text})
            require(not loaded["scene"]["errors"],"Final replay error")
            stream=io.BytesIO()
            with zipfile.ZipFile(stream,"w",zipfile.ZIP_LZMA)as z:
                for name,body in [("wheel-core",1),("fixed-end-cap",71),("fixed-spindle",137),("candidate-frame",96)]:
                    raw=export_stl(c,body,record,save);binary,proof=compact_native_stl(raw);mesh=mesh_review(binary)
                    rec={"body_id":body,"mesh_review":mesh,"STL_member":name+".stl","STL_sha256":hashlib.sha256(binary).hexdigest(),"STL_bytes":len(binary),
                        "native_ASCII_member":name+"-native.stl","native_ASCII_sha256":hashlib.sha256(raw).hexdigest(),"serialization_geometry_proof":proof}
                    record["exports"][name]=rec;save()
                    require(mesh["connected_components"]==1 and mesh["boundary_edge_count"]==0 and mesh["nonmanifold_edge_count"]==0,"Closed final mesh failed:"+name)
                    z.writestr(name+".stl",binary);z.writestr(name+"-native.stl",raw)
                    print("Accepted final native closed mesh: "+name,flush=True)
                record["four_closed_export_gates_passed"]=True;save()
                print("FOUR FINAL CLOSED EXPORTS PASSED",flush=True)
                for name,body in [("fixed-spindle",137),("candidate-frame",96)]:
                    _,step=find_base64(c.call("solid_export_step",{"body_ids":[body]}));z.writestr(name+".step",step)
                    record["exports"][name].update(STEP_member=name+".step",STEP_sha256=hashlib.sha256(step).hexdigest(),STEP_bytes=len(step));save()
            write(ARCHIVE,stream.getvalue());record["native_export_archive"]=bind(ARCHIVE);save()
            print("STABLE NATIVE EXPORT ARCHIVE "+json.dumps(record["native_export_archive"]),flush=True)
            ids=set(record["parts"].values())|{96}
            by={r["body_id"]:r for r in occurrences(c,ids)}
            boxes={b["id"]:b for b in c.call("cad_compare_solids",{})["bodies"]}
            for changed in [137,96,1,71]:
                for name,other in [*record["parts"].items(),("candidate-frame",96)]:
                    if changed==other:continue
                    raw=query(c,by[changed],by[other]);contact=frozenset([changed,other])in CONTACTS
                    row={"changed_body_id":changed,"other_name":name,"other_body_id":other,"intended_contact_allowed":contact,"native_query":raw,"accepted":False}
                    record["native_component_pairs"].append(row);save();check(raw,boxes,contact);row["accepted"]=True;save()
                print("Final focused component rows accepted: "+str(changed),flush=True)
            a=Inspector(c);a.ids=set(boxes);witnesses=[]
            for x in [-19,19]:
                for row in [57.5,92.5]:
                    b=hex_z(a,f"NM1 FINAL WITNESS AF7nut {x} {row}",7,55.4,60.6,x,row)
                    witnesses.append({"role":"MaximumAF7 M4nut across washer tolerance","body_id":b,"target_body_id":137})
                    b=cylinder_z(a,f"NM1 FINAL WITNESS upperwasher {x} {row}",12,54.5,55.6,x,row)
                    witnesses.append({"role":"OD12 filled upperwasher maxthickness","body_id":b,"target_body_id":137})
                    b=cylinder_z(a,f"NM1 FINAL WITNESS boltpassage {x} {row}",4.4,39,70,x,row)
                    for target in [137,96]:witnesses.append({"role":"D4.4 through bolt passage","body_id":b,"target_body_id":target})
            for sy in [-1,1]:
                for x in [-19,19]:
                    for row in [57.5,92.5]:
                        b=cylinder_z(a,f"NM1 FINAL WITNESS bottomwasher {x} {sy*row}",12,42.4,43.5,x,sy*row)
                        witnesses.append({"role":"OD12 filled underframewasher maxthickness","body_id":b,"target_body_id":96})
            for i in range(3):
                t=(i+.5)*2*math.pi/3;b=a.ring(f"NM1 FINAL WITNESS tie driver{i+1}",6.2,0,29.9,59,(9.25*math.cos(t),123-9.25*math.sin(t)))
                witnesses.append({"role":"OriginalM3 tiehead seat and driver space","body_id":b,"target_body_id":137})
            by={r["body_id"]:r for r in occurrences(c,{137,96}|{w["body_id"]for w in witnesses})}
            boxes={b["id"]:b for b in a.bodies()}
            for w in witnesses:
                raw=query(c,by[w["target_body_id"]],by[w["body_id"]]);row={"witness":w,"native_query":raw,"accepted":False}
                record["native_hardware_void_pairs"].append(row);save();check(raw,boxes,True);row["accepted"]=True;save()
            witness=save_native(c,WITNESS)
            for key in GEOMETRY:require(witness[key][:len(saved[key])]==saved[key],"Candidate geometry modified by inspection:"+key)
            require(witness["views"]==saved["views"],"Candidate views modified by inspection")
            record["native_hardware_witness_project"]=bind(WITNESS)
            record["native_witness_operation_suffix"]=witness["body_features"][len(saved["body_features"]):]
        except Exception as error:
            record.update(run_complete=True,status="REJECTED final validation gate: "+str(error),candidate_geometry_accepted=False)
            save();print(json.dumps({"rejected":True,"error":str(error)}),flush=True);return
    require(sha(CANDIDATE)==EXPECTED and sha(SOURCE)==SOURCE_SHA and sha(CANONICAL)==CANONICAL_SHA,"Saved source changed")
    record.update(run_complete=True,status="NM1 native module/export/hardware geometric checks complete; independent chassis/receiving and physical strength gates remain separate",
        candidate_geometry_accepted=True,four_closed_export_gates_passed=True,source_saved_file_unchanged=True,canonical_saved_file_unchanged=True,
        candidate_saved_file_unchanged=True,owned_helper_closed=True)
    save();print(json.dumps({"proof":str(REPORT.relative_to(ROOT)),"native_export_archive":record["native_export_archive"],"component_rows":len(record["native_component_pairs"]),"hardware_rows":len(record["native_hardware_void_pairs"])}),flush=True)


if __name__=="__main__":main()
