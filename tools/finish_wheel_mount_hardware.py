"""Narrow native repairs for three proven M3 receiving-cell findings in NM1.

Keeps the mount-only checkpoint and all NIW3/NIW4 evidence unchanged. No GUI.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import io
import json
import math
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode = True
from inspect_wheel_mount import ROOT, OUT, SOURCE as R2_SOURCE, SOURCE_SHA as R2_SHA, CANONICAL, CANONICAL_SHA, sha, bind
from inspect_wheel_mount_local import Inspector
from inspect_wheel_nut_envelopes import hex_prism
from design_wheel_mount import good_pair, mesh_review, compact_native_stl, GEOMETRY
from check_battery_corridors import occurrences
from native_cad_client import NativeCadClient, find_base64

NATIVE=OUT/"native"
MOUNT_RECORD=OUT/"native-NM1-mount.json"
NUT_RECORD=OUT/"native-nut-envelope-inspection-box-union.json"
REPORT=OUT/"native-NM1-final.json"
DEST=NATIVE/"Roller-300-NM1-wheel-mount-final.limo"
WITNESS=NATIVE/"NM1-final-M3-receiving-witness.limo"
NATIVE_CAP=20*1024*1024
STUDY_CAP=32*1024*1024


def require(ok,message):
    if not ok:raise RuntimeError(message)


def byte_count(path):
    return sum(p.stat().st_size for p in path.rglob("*")if p.is_file())


def write(path,data):
    require(not path.exists(),"Refuse to overwrite retained evidence")
    require(byte_count(NATIVE)+len(data)<=NATIVE_CAP,"Native cap")
    require(byte_count(OUT)+len(data)<=STUDY_CAP,"Study cap")
    path.write_bytes(data)


def save_native(client,path):
    payload=client.call("cad_project_model",{})["value"];m=json.loads(payload)
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,"w",zipfile.ZIP_DEFLATED)as z:
        z.writestr("manifest.json",json.dumps({"application":"Limo CAD","application_version":"0.2.2",
            "container_version":1,"format":"limo-cad-project","model":"model.json","model_schema_version":m["schema_version"],
            "saved_at":datetime.now(timezone.utc).isoformat()},indent=2));z.writestr("model.json",payload)
    write(path,stream.getvalue());return m


def main():
    require(not REPORT.exists()and not DEST.exists(),"Final NM1 correction already exists")
    mount=json.loads(MOUNT_RECORD.read_text(encoding="utf-8"));nuts=json.loads(NUT_RECORD.read_text(encoding="utf-8"))
    require(mount["run_complete"]and nuts["run_complete"],"Predecessor proofs incomplete")
    source=ROOT/mount["native_project"]["path"]
    require(sha(source)==mount["native_project"]["sha256"]and sha(R2_SOURCE)==R2_SHA and sha(CANONICAL)==CANONICAL_SHA,"Source pin changed")
    with zipfile.ZipFile(source)as z:text=z.read("model.json").decode()
    original=json.loads(text)
    record={"schema_version":1,"revision":"NM1-final","run_complete":False,"status":"IN PROGRESS",
        "owner":"Roller-300","native_output_budget_bytes":NATIVE_CAP,"study_output_budget_bytes":STUDY_CAP,
        "release_condition":"Retain final candidate and proofs while referenced; preserve predecessor/source evidence.",
        "created_at_utc":datetime.now(timezone.utc).isoformat(),
        "inputs":{"mount_only_record":bind(MOUNT_RECORD),"mount_only_native":bind(source),"M3_envelope_findings":bind(NUT_RECORD),
            "R2_native_source":bind(R2_SOURCE),"canonical":bind(CANONICAL),"authoring_tool":bind(Path(__file__)),
            "robust_hex_helper":bind(ROOT/"tools/inspect_wheel_nut_envelopes.py")},
        "native_build":mount["native_build"],"parts":mount["parts"],"candidate_frame_body_id":96,
        "one_left_wheel_module_and_both_frame_mount_interfaces":True,
        "physical_fit_qualified":False,"strength_qualified":False,"FEA_performed":False,"silent_behavior_qualified":False,
        "journal_cantilever_eliminated":False,"off_screw_nut_retention_qualified":False,
        "inherited_mount_record":bind(MOUNT_RECORD),"repair_operations":[],"native_component_pairs":[],"M3_void_witness_pairs":[],"exports":{},
        "repair_scope":"Fill malformed flange nut5 and fixed-end-cap tie nut2/3; extend all six flange receiving cells with trueAF6.05 inboard toY137 while preserving closed nutseat143.5. Remaining five flange cells receive extended cuts only. Actual chamfered hardware/printing remain receiving gates.",
        "mount_spindle_and_frame_unchanged_from_mount_checkpoint":True}
    def checkpoint():
        raw=(json.dumps(record,indent=2)+"\n").encode();require(len(raw)<1024*1024,"Compact proof budget");REPORT.write_bytes(raw)
    checkpoint()
    with NativeCadClient(timeout_seconds=180)as c:
        print("Load checked NM1 mount-only checkpoint",flush=True)
        loaded=c.call("cad_load_project_model",{"model_json":text});require(not loaded["scene"]["errors"],"Mount checkpoint replay errors")
        a=Inspector(c);a.ids={b["id"]for b in a.bodies()}
        # Fill only each malformed receiving-cell region, then recut a true
        # clearance hex at its original seated axial plane.
        theta=4*math.pi/3;fx,fz=115*math.cos(theta),123-115*math.sin(theta)
        patch=a.ring("NM1 flange5 local receiving boss restoration",8,0,139.8,143.5,(fx,fz));a.combine(1,patch)
        for i in range(6):
            theta=i*math.pi/3;x,z=115*math.cos(theta),123-115*math.sin(theta)
            cell=hex_prism(a,f"NM1 flange{i+1} trueAF6.05 extended receiving cell",6.05,137,143.5,x,z);a.combine(1,cell,"cut")
            a.bore(1,f"NM1 flange{i+1} restore original D3.4 screw axis",3.4,139,148,x,z)
        record["repair_operations"].append({"target_body_id":1,"role":"flange-nut","index":5,"center_XZ_mm":[fx,fz],
            "local_fill_D_mm":8,"local_fill_Y_mm":[139.8,143.5],"hex_AF_mm":6.05,"hex_Y_mm":[137,143.5],"original_nut_seat_Y_mm":143.5})
        record["flange_entry_changes"]={"cut_AF_mm":6.05,"cut_Y_mm":[137,143.5],"indices":[1,2,3,4,5,6],
            "closed_nut_seat_Y_mm":143.5,"nominal_outer_rim_land_radius_mm":120.8,
            "maximum_clearance_hex_radial_extent_mm":115+6.05/math.sqrt(3),
            "minimum_outer_rim_wall_nominal_mm":120.8-115-6.05/math.sqrt(3),
            "assembly_route":"Radial approach from inside atY137.1..139.5, then advance axially toloadedY141.1..143.5; actual final continuous entry proof is separate."}
        for i in [1,2]:
            theta=(i+.5)*2*math.pi/3;x,z=9.25*math.cos(theta),123-9.25*math.sin(theta)
            diameter=8.2 if i==1 else 11.2
            patch=a.ring(f"NM1 fixed cap tie{i+1} local cell fill",diameter,0,145.25,145.9,(x,z))
            if i==2:
                mask=a.ring("NM1 cap3 repair constrained to nominal cap annulus",27.5,8,145.25,145.9)
                a.combine(patch,mask,"intersect")
            a.combine(71,patch)
            cell=hex_prism(a,f"NM1 fixed cap tie{i+1} trueAF6.05 cell",6.05,145.3,146.1,x,z);a.combine(71,cell,"cut")
            a.bore(71,f"NM1 fixed cap tie{i+1} original D3.4 passage",3.4,144,146.1,x,z)
            record["repair_operations"].append({"target_body_id":71,"role":"fixed-end-cap-tie-nut","index":i+1,
                "center_XZ_mm":[x,z],"local_fill_D_mm":diameter,"local_fill_Y_mm":[145.25,145.9],
                "fill_clipped_to_cap_OD27p5_ID8":i==2,"hex_AF_mm":6.05,"hex_Y_mm":[145.3,146.1],"original_nut_seat_Y_mm":145.3})
            checkpoint()
        ids=set(mount["parts"].values())|{96};by={r["body_id"]:r for r in occurrences(c,ids)}
        for changed in [1,71]:
            for name,other in [*mount["parts"].items(),("candidate-frame",96)]:
                if other==changed:continue
                allow=(changed==1 and name in ["bearing-reference-1","bearing-reference-2","bearing-retainer"]) or (changed==71 and other==61)
                q=good_pair(c,by,changed,other,contact=allow)
                record["native_component_pairs"].append({"changed_body_id":changed,"other_name":name,"other_body_id":other,"native_query":q});checkpoint()
                print(f"Corrected cell body{changed} vs{other} clear",flush=True)
        c.call("cad_set_document_name",{"name":"Roller-300 NM1 deep saddle mount and corrected receiving cells - physical and strength HOLD"})
        c.call("upsert_named_view",{"name":"18 NM1 corrected fastener receiving details","visible_body_ids":[1,71],
            "camera":{"position":[220,-300,250],"target":[0,140,123],"up":[0,0,1]}})
        clean=c.call("cad_project_model",{})["value"]
        witnesses=[]
        # Recheck all seated loaded nuts, so a new repair cannot refill an
        # adjacent previously clear receiving cell. Full entry paths are scoped
        # separately; these are seated envelope witnesses only.
        for role,count,radial,target,interval in [("flange-nut",6,115,1,[141.1,143.5]),("fixed-cap-tie-nut",3,9.25,71,[145.3,147.7])]:
            for i in range(count):
                theta=i*math.pi/3 if count==6 else(i+.5)*2*math.pi/3
                x,z=radial*math.cos(theta),123-radial*math.sin(theta)
                body=hex_prism(a,f"NM1 WITNESS loadedAF5.5 {role}{i+1}",5.5,*interval,x,z)
                witnesses.append({"role":role,"index":i+1,"target_body_id":target,"body_id":body,"center_XZ_mm":[x,z],"AF_mm":5.5,"Y_mm":interval})
        by={r["body_id"]:r for r in occurrences(c,{1,71}|{w["body_id"]for w in witnesses})}
        for witness in witnesses:
            q=good_pair(c,by,witness["target_body_id"],witness["body_id"],contact=True)
            record["M3_void_witness_pairs"].append({"witness":witness,"native_query":q});checkpoint()
        save_native(c,WITNESS);record["native_M3_witness_project"]=bind(WITNESS)
        restored=c.call("cad_load_project_model",{"model_json":clean});require(not restored["scene"]["errors"],"Clean final replay error")
        final=save_native(c,DEST)
        for key in GEOMETRY:require(final[key][:len(original[key])]==original[key],"Mount history prefix changed:"+key)
        require(final["views"][:len(original["views"])]==original["views"],"Saved view prefix changed")
        require(all(f["status"]["state"]=="ok"for f in final["document"]["history"]["features"]),"Native replay error")
        record.update(native_project=bind(DEST),native_error_count=0,native_feature_count=len(final["document"]["history"]["features"]),
            native_operation_suffix=final["body_features"][len(original["body_features"]):],source_view_objects_preserved=True,
            native_body_metrics=a.bodies())
        checkpoint()
        stream=io.BytesIO()
        with zipfile.ZipFile(stream,"w",zipfile.ZIP_DEFLATED)as archive:
            for name,body in [("wheel-core",1),("fixed-end-cap",71)]:
                print("Export final modified "+name,flush=True)
                _,raw=find_base64(c.call("solid_export_stl",{"body_ids":[body],"scope":"definition","linear_deflection":.03,"angular_deflection":.15}))
                binary,proof=compact_native_stl(raw);mesh=mesh_review(binary)
                require(mesh["connected_components"]==1 and mesh["boundary_edge_count"]==0 and mesh["nonmanifold_edge_count"]==0,"Corrected receiving part is not one closed mesh")
                path=NATIVE/("NM1-final-"+name+".stl");write(path,binary);archive.writestr(name+"-native.stl",raw)
                record["exports"][name]={**bind(path),"body_id":body,"mesh_review":mesh,"native_ASCII_member":name+"-native.stl",
                    "native_ASCII_sha256":hashlib.sha256(raw).hexdigest(),"native_ASCII_bytes":len(raw),"serialization_geometry_proof":proof};checkpoint()
        export_path=NATIVE/"NM1-final-receiving-exports.zip";write(export_path,stream.getvalue());record["native_export_archive"]=bind(export_path)
    for item in record["inputs"].values():require(sha(ROOT/item["path"])==item["sha256"],"Input changed during final repair")
    record.update(run_complete=True,status="NATIVE NM1 FINAL CANDIDATE COMPLETE; independent saved replay/chassis screen and physical strength qualification are separate",
        source_saved_file_unchanged=True,canonical_saved_file_unchanged=True,native_output_bytes=byte_count(NATIVE),study_output_bytes=byte_count(OUT))
    checkpoint();print(json.dumps({"native_project":record["native_project"],"M3_seated_nuts":len(record["M3_void_witness_pairs"])}),flush=True)


if __name__=="__main__":main()
