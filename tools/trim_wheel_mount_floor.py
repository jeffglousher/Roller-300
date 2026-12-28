"""Remove diagnosed below-frame blank remnants, then inspect native topology."""
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode=True
from inspect_wheel_mount import ROOT,OUT,sha,bind
from inspect_wheel_mount_local import Inspector
from design_wheel_mount import write,save_native,good_pair,mesh_review,compact_native_stl
from native_cad_client import NativeCadClient,find_base64
from check_battery_corridors import occurrences


def main():
    prior_path=OUT/"native-NM1-mount.json";prior=json.loads(prior_path.read_text(encoding="utf-8"))
    source=ROOT/prior["native_project"]["path"]
    assert sha(source)==prior["native_project"]["sha256"]
    dest=OUT/"native/Roller-300-NM1-wheel-mount-clean.limo"
    report_path=OUT/"native-NM1-mount-clean.json"
    assert not dest.exists()and not report_path.exists()
    with zipfile.ZipFile(source)as z:text=z.read("model.json").decode()
    record={"schema_version":1,"run_complete":False,"status":"IN PROGRESS","revision":"NM1-mount-clean",
        "owner":"Roller-300","native_output_budget_bytes":20*1024*1024,"study_output_budget_bytes":32*1024*1024,
        "created_at_utc":datetime.now(timezone.utc).isoformat(),
        "inputs":{"mount_checkpoint_record":bind(prior_path),"mount_checkpoint_native":bind(source),
            "raw_spindle_topology":bind(OUT/"native-NM1-spindle-topology.json"),"trim_tool":bind(Path(__file__))},
        "correction_reason":"TheZ46 floor-bar blank left two real below-shell strips after subtracting the frame. Maincomponent startsZ47.95335; strips endZ47.34288. A native flat trim to47.9 removes only those diagnosed remnants, below the actual inner-floor contact.",
        "bottom_trim_Z_mm":47.9,"physical_fit_qualified":False,"strength_qualified":False,
        "native_sections":[],"native_component_pairs":[],"exports":{},
        "parts":prior["parts"],"candidate_frame_body_id":96,"native_build":prior["native_build"]}
    def save():
        raw=(json.dumps(record,indent=2)+"\n").encode();assert len(raw)<1024*1024;report_path.write_bytes(raw)
    save()
    with NativeCadClient(timeout_seconds=180)as c:
        print("Load NM1 checkpoint for diagnosed bottom trim",flush=True)
        loaded=c.call("cad_load_project_model",{"model_json":text});assert not loaded["scene"]["errors"]
        a=Inspector(c);a.ids={b["id"]for b in a.bodies()}
        tool=a.box("NM1 remove diagnosed below-frame remnants",[-27,29,39],[54,70,8.9]);a.combine(61,tool,"cut")
        final=save_native(c,dest);record["native_project"]=bind(dest)
        old=json.loads(text);record["native_operation_suffix"]=final["body_features"][len(old["body_features"]):]
        record["source_view_objects_preserved"]=final["views"]==old["views"]
        record["native_body_metrics"]=a.bodies();record["native_error_count"]=0
        save()
        for plane,offset in [("xy",100),("xy",110),("xz",40),("yz",18)]:
            args={"body_id":61,"plane":plane,"offset_mm":offset,"include_cutaway":False,"deflection_mm":.01}
            record["native_sections"].append({"arguments":args,"result":c.call("solid_section_review",args)});save()
        stream=io.BytesIO()
        with zipfile.ZipFile(stream,"w",zipfile.ZIP_DEFLATED)as archive:
            for name,body in [("fixed-spindle",61),("candidate-frame",96)]:
                print("Inspect native export after trim: "+name,flush=True)
                _,raw=find_base64(c.call("solid_export_stl",{"body_ids":[body],"scope":"definition","linear_deflection":.03,"angular_deflection":.15}))
                binary,proof=compact_native_stl(raw);mesh=mesh_review(binary)
                archive.writestr(name+"-native.stl",raw)
                path=OUT/("native/NM1-clean-"+name+".stl");write(path,binary)
                _,step=find_base64(c.call("solid_export_step",{"body_ids":[body]}));archive.writestr(name+".step",step)
                record["exports"][name]={**bind(path),"body_id":body,"mesh_review":mesh,"native_ASCII_member":name+"-native.stl",
                    "native_ASCII_sha256":hashlib.sha256(raw).hexdigest(),"serialization_geometry_proof":proof,
                    "STEP_member":name+".step","STEP_sha256":hashlib.sha256(step).hexdigest(),"STEP_bytes":len(step)};save()
        archive_path=OUT/"native/NM1-clean-native-exports.zip";write(archive_path,stream.getvalue());record["native_export_archive"]=bind(archive_path);save()
        section=record["native_sections"][0]["result"]
        record["upper_section_is_not_whole_bbox_envelope"]=section["bounds_mm"][2]-section["bounds_mm"][0]<43 and section["bounds_mm"][3]<62
        record["both_exported_parts_one_closed_connected_by_round5_inspection"]=all(
            e["mesh_review"]["connected_components"]==1 and e["mesh_review"]["boundary_edge_count"]==0 and e["mesh_review"]["nonmanifold_edge_count"]==0 for e in record["exports"].values())
        save()
        if record["upper_section_is_not_whole_bbox_envelope"]and record["both_exported_parts_one_closed_connected_by_round5_inspection"]:
            by={r["body_id"]:r for r in occurrences(c,set(prior["parts"].values())|{96})}
            for name,other in [*prior["parts"].items(),("candidate-frame",96)]:
                if other==61:continue
                q=good_pair(c,by,61,other,contact=name in["bearing-reference-1","bearing-reference-2","fixed-end-cap","candidate-frame"])
                record["native_component_pairs"].append({"changed_body_id":61,"other_name":name,"other_body_id":other,"native_query":q});save()
            record["run_complete"]=True
            record["status"]="NM1 FLOOR TRIM VERIFIED; HARDWARE RECEIVING CORRECTION STILL PENDING"
        else:
            record["status"]="REJECTED: BOTTOM TRIM COMPLETE BUT SECTION OR MESH GATE REMAINS UNQUALIFIED"
    save()
    print(json.dumps({"run_complete":record["run_complete"],"section_valid":record["upper_section_is_not_whole_bbox_envelope"],
        "meshes":{n:e["mesh_review"]for n,e in record["exports"].items()}}),flush=True)


if __name__=="__main__":main()
