"""Author one separate NM1 mount candidate using the installed native CAD.

The old NIW4/NIW3 models and canonical chassis stay bytewise untouched. No
desktop, renderer, migration or slicer is launched. Qualification is geometric.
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
from inspect_wheel_mount import ROOT, OUT, SOURCE, SOURCE_SHA, CANONICAL, CANONICAL_SHA, sha, bind
from inspect_wheel_mount_local import Inspector
from refine_indoor_wheel import cylinder_z
from check_battery_corridors import occurrences, query
from native_cad_client import NativeCadClient, DEFAULT_EXECUTABLE, find_base64
from design_organic_wheel import mesh_review
from finish_organic_wheel_hardware import compact_native_stl

NATIVE = OUT / "native"
DEST = NATIVE / "Roller-300-NM1-wheel-mount.limo"
REPORT = OUT / "native-NM1-mount.json"
WITNESS = NATIVE / "NM1-hardware-void-witness.limo"
SOURCE_REPORT = ROOT / "design/indoor-wheel-2026-10-18/native-organic-light-R2-prototype.json"
GEOMETRY = ["sketches", "extrudes", "revolves", "sweeps", "lofts", "ribs", "fillets", "chamfers",
            "holes", "datum_planes", "body_features"]


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def bytes_below(directory):
    return sum(p.stat().st_size for p in directory.rglob("*") if p.is_file())


def write(path, data):
    require(not path.exists(), "Refuse to overwrite "+str(path))
    require(bytes_below(NATIVE)+len(data) <= 20*1024*1024, "20MiB native budget")
    require(bytes_below(OUT)+len(data) <= 32*1024*1024, "32MiB study budget")
    path.write_bytes(data)


def save_native(client, path):
    payload = client.call("cad_project_model", {})["value"]
    model = json.loads(payload)
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,"w",zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("manifest.json",json.dumps({"application":"Limo CAD","application_version":"0.2.2",
            "container_version":1,"format":"limo-cad-project","model":"model.json",
            "model_schema_version":model["schema_version"],"saved_at":datetime.now(timezone.utc).isoformat()},indent=2))
        archive.writestr("model.json",payload)
    write(path,stream.getvalue())
    return model


def triangle_yz(a, name, x0, x1):
    a.call("sketch_begin",{"name":name,"plane":{"type":"origin_plane","plane":"yz"}})
    a.call("sketch_set_grid_snap",{"enabled":False})
    points=[(30,59),(98,59),(30,98)]
    for i in range(3):
        p,q=points[i],points[(i+1)%3]
        a.call("sketch_add_line_locked",{"from":{"x":p[0],"y":p[1]},"to_hint":{"x":q[0],"y":q[1]}})
    a.call("sketch_finish",{})
    a.call("solid_extrude",{"sketch_name":name,"profile_indices":[0],"operation":"new_body",
        "extent":{"type":"symmetric","distance":x1-x0},"taper_angle_deg":0,"flip":False,"target_body_ids":[]})
    body=a.added(); a.move(body,[(x0+x1)/2,0,0])
    return body


def nut_envelope(a, name, x, y):
    # Sharp regular maximum AF7 DIN985 outer envelope, oriented to enter in X.
    a.call("sketch_begin",{"name":name,"plane":{"type":"origin_plane","plane":"xy"}})
    a.call("sketch_set_grid_snap",{"enabled":False})
    radius=7/math.sqrt(3)
    points=[(radius*math.cos(i*math.pi/3),radius*math.sin(i*math.pi/3)) for i in range(6)]
    for i in range(6):
        p,q=points[i],points[(i+1)%6]
        a.call("sketch_add_line_locked",{"from":{"x":p[0],"y":p[1]},"to_hint":{"x":q[0],"y":q[1]},
            "length_mm":radius,"angle_deg":(i*60+120)%360})
    a.call("sketch_finish",{})
    a.call("solid_extrude",{"sketch_name":name,"profile_indices":[0],"operation":"new_body",
        "extent":{"type":"symmetric","distance":5},"taper_angle_deg":0,"flip":False,"target_body_ids":[]})
    b=a.added();a.move(b,[x,y,57])
    return b


def good_pair(client, by, first, second, *, contact=False):
    result=query(client,by[first],by[second]);p=result["pair"]
    require(not p["interfering"] and p["overlap_volume_mm3"]==0,"Native positive overlap")
    require(p["minimum_clearance_mm"]>=.01 or contact and p["minimum_clearance_mm"]==0,
            "Unqualified native separation")
    require(abs(math.dist(p["closest_point_a"],p["closest_point_b"])-p["minimum_clearance_mm"])<.0001,
            "Native point-distance mismatch")
    boxes={b["id"]:b for b in client.call("cad_compare_solids",{})["bodies"]}
    for suffix in ["a","b"]:
        box,point=boxes[p["body_"+suffix]],p["closest_point_"+suffix]
        require(all(box["bbox_min"][i]-.2<=point[i]<=box["bbox_max"][i]+.2 for i in range(3)),
                "Native witness lies outside actual body bounds")
    return result


def main():
    require(sha(SOURCE)==SOURCE_SHA and sha(CANONICAL)==CANONICAL_SHA,"Pinned native source changed")
    require(not REPORT.exists() and not DEST.exists(),"NM1 already exists; do not rerun")
    NATIVE.mkdir(parents=True,exist_ok=True)
    source_record=json.loads(SOURCE_REPORT.read_text(encoding="utf-8"))
    with zipfile.ZipFile(SOURCE) as z:text=z.read("model.json").decode()
    original=json.loads(text)
    manifest_path=DEFAULT_EXECUTABLE.parent/"runtime-manifest.json"
    manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
    require(all(sha(DEFAULT_EXECUTABLE.parent/p["path"])==p["sha256"] for p in manifest["payload"]),"Installed build mismatch")
    record={"schema_version":1,"revision":"NM1","run_complete":False,"status":"IN PROGRESS",
        "created_at_utc":datetime.now(timezone.utc).isoformat(),"owner":"Roller-300",
        "native_output_budget_bytes":20*1024*1024,"study_output_budget_bytes":32*1024*1024,
        "release_condition":"Retain candidate and native evidence while referenced; no source/model cleanup by age or name.",
        "inputs":{"native_source":bind(SOURCE),"source_proof":bind(SOURCE_REPORT),"canonical":bind(CANONICAL),
            "authoring_tool":bind(Path(__file__)),"native_client":bind(ROOT/"tools/native_cad_client.py"),
            "native_frame_crop":bind(OUT/"native-local-frame-inspection.json"),
            "prior_native_union_diagnostic":bind(OUT/"native-union-failure-diagnostic.json")},
        "native_build":{"executable":str(DEFAULT_EXECUTABLE),"executable_sha256":sha(DEFAULT_EXECUTABLE),
            "runtime_manifest_sha256":sha(manifest_path),"all_payload_hashes_match":True},
        "parts":source_record["parts"],"candidate_frame_body_id":96,
        "physical_fit_qualified":False,"strength_qualified":False,"FEA_performed":False,
        "journal_cantilever_eliminated":False,"silent_behavior_qualified":False,
        "mount_rows_per_side_xy_mm":[[-19,57.5],[19,57.5],[-19,92.5],[19,92.5]],
        "design":{"upper_leg_added_X_intervals_mm":[[-20.9,-11.9],[11.9,20.9]],"upper_leg_added_Y_mm":[30.1,60.9],
            "upper_leg_added_Z_mm":[58.8,122.8],"old_outer_legs_retained":True,
            "union_overlap_note":"New leg planes inset0.1mm from coincident old outer/Y planes, with0.2mm overlap below floor-bar top; actual native sections govern dimensions, not an exact9x31 rectangular claim.",
            "inboard_extended_root":{"OD_mm":44,"ID_mm":8,"Y_mm":[30,54]},
            "lower_web_X_intervals_mm":[[-26,-18],[18,26]],"lower_web_YZ_vertices_mm":[[30,59],[98,59],[30,98]],
            "floor_bars_X_intervals_mm":[[-26,-12],[12,26]],"floor_bar_Y_mm":[30,98],
            "floor_bar_blank_Z_mm":[46,59],"foot_top_local_nut_boss_mm":66,
            "washer_pad_D_mm":14,"washer_top_Z_mm":43.5,"pad_top_Z_mm":50,
            "nut_AF_max_mm":7,"nut_height_max_mm":5,"nut_slot_width_Y_mm":7.4,
            "nut_slot_Z_mm":[54.5,59.8],"bolt_through_bore_D_mm":4.4,"bolt_bore_Z_mm":[39,68],
            "nut_insertion":"side entry in +X for positive foot, -X for negative foot; original Y mouths filled by new support then recut in X",
            "nut_retention":"Installed screw prevents nut escape; no off-screw keeper or physical fit claim.",
            "planned_hardware":"M4x20 socket screws, DIN9021/ISO7093 M4 OD12/t1 washer below pad, DIN985 M4 nylon-insert nut; received dimensions/length tolerance HOLD"},
        "native_component_pairs":[],"native_sections":[],"native_hardware_void_pairs":[],"exports":{}}
    def checkpoint():
        data=(json.dumps(record,indent=2)+"\n").encode();require(len(data)<2*1024*1024,"Record budget")
        REPORT.write_bytes(data)
    checkpoint()
    with NativeCadClient(timeout_seconds=180) as c:
        print("Load pinned R2 in owned headless CAD",flush=True)
        loaded=c.call("cad_load_project_model",{"model_json":text});require(not loaded["scene"]["errors"],"Source replay errors")
        a=Inspector(c);a.ids={b["id"] for b in a.bodies()};a.parts=dict(source_record["parts"])
        spindle,frame=61,96
        print("Author continuous deep upper support and lower saddle",flush=True)
        a.combine(spindle,a.ring("NM1 inboard deepened fixed root",44,8,30,54))
        for side in [-1,1]:
            lo,hi=(-20.9,-11.9) if side<0 else (11.9,20.9)
            a.combine(spindle,a.box(f"NM1 continuous deep upper leg {side}",[lo,30.1,58.8],[hi-lo,30.8,64]))
            flo,fhi=(-26,-12) if side<0 else (12,26)
            a.combine(spindle,a.box(f"NM1 continuous floor bar {side}",[flo,30,46],[fhi-flo,68,13]))
            wlo,whi=(-26,-18) if side<0 else (18,26)
            a.combine(spindle,triangle_yz(a,f"NM1 lower outboard triangular web {side}",wlo,whi))
            for row in [57.5,92.5]:
                a.combine(spindle,a.box(f"NM1 local nyloc roof {side} row{row}",[flo,row-5.5,54],[14,11,12]))
        # Reapply the proven R1 outer flats to all new upper material, including
        # the inboard extension. Journal and original bearing datums stay fixed.
        for x in [21,-30]:
            a.combine(spindle,a.box(f"NM1 retain upper retainer relief {x}",[x,29.9,98],[9,31.2,50]),"cut")
        for i in range(3):
            theta=(i+.5)*2*math.pi/3
            x,z=9.25*math.cos(theta),123-9.25*math.sin(theta)
            a.bore(spindle,f"NM1 reopen original tie head driver {i+1}",6.2,29.9,59,x,z)
        print("Author both mirrored frame interfaces and floor-match support",flush=True)
        a.bore(frame,"NM1 right retired output aperture",46,-105.1,-96.5)
        for sign in [-1,1]:
            for x in [-19,19]:
                for row in [57.5,92.5]:
                    a.combine(frame,cylinder_z(a,f"NM1 D14 washer pad X{x} Y{sign*row}",14,43.5,50,x,sign*row))
        a.combine(spindle,frame,"cut",keep=True)
        for sign in [-1,1]:
            for x in [-19,19]:
                for row in [57.5,92.5]:
                    hole=cylinder_z(a,f"NM1 frame through M4 X{x} Y{sign*row}",4.4,39,68,x,sign*row)
                    a.combine(frame,hole,"cut")
        for x in [-19,19]:
            for row in [57.5,92.5]:
                a.combine(spindle,cylinder_z(a,f"NM1 support through M4 X{x} Y{row}",4.4,39,68,x,row),"cut")
                origin=[x-4.4 if x>0 else -26.1,row-3.7,54.5]
                a.combine(spindle,a.box(f"NM1 side entry M4 nyloc X{x} Y{row}",origin,[11.5,7.4,5.3]),"cut")
        record["native_after_metrics"]=a.bodies();checkpoint()
        all_ids=set(a.parts.values())|{frame};by={r["body_id"]:r for r in occurrences(c,all_ids)}
        for changed in [spindle,frame]:
            for name,other in a.parts.items():
                if other==changed:continue
                # Existing rolling race/shoulder contacts and the bolted
                # support/frame contact are intentional; positive overlap fails.
                contact=(changed==spindle and name in ["bearing-reference-1","bearing-reference-2","fixed-end-cap"]) or (changed==frame and other==spindle)
                result=good_pair(c,by,changed,other,contact=contact)
                record["native_component_pairs"].append({"changed_body_id":changed,"other_name":name,"other_body_id":other,"native_query":result})
                checkpoint();print(f"Native module pair {changed}/{other} clear",flush=True)
            if changed==spindle:
                result=good_pair(c,by,spindle,frame,contact=True)
                record["native_component_pairs"].append({"changed_body_id":spindle,"other_name":"candidate-frame","other_body_id":frame,"native_query":result});checkpoint()
        for plane,offset in [("xy",100),("xy",110),("xy",120),("xz",40),("yz",18),("xy",55)]:
            args={"body_id":spindle,"plane":plane,"offset_mm":offset,"deflection_mm":.01,"include_cutaway":False}
            record["native_sections"].append({"arguments":args,"result":c.call("solid_section_review",args)});checkpoint()
        c.call("cad_set_document_name",{"name":"Roller-300 NM1 deep saddle wheel mount - strength and physical fit HOLD"})
        for name,bodies,camera,target in [
            ("16 NM1 deep saddle and four floor bolts",[spindle,frame],[220,-280,180],[0,65,100]),
            ("17 NM1 full wheel and strengthened mounting candidate",list(a.parts.values())+[frame],[330,440,300],[0,100,123])]:
            c.call("upsert_named_view",{"name":name,"visible_body_ids":bodies,"camera":{"position":camera,"target":target,"up":[0,0,1]}})
        clean_payload=c.call("cad_project_model",{})["value"]
        witnesses=[]
        for x in [-19,19]:
            for row in [57.5,92.5]:
                body=nut_envelope(a,f"NM1 WITNESS maximum M4 nyloc X{x} Y{row}",x,row)
                witnesses.append({"role":"DIN985 maximum outer nut","body_id":body,"target_body_id":spindle,"center_xy_mm":[x,row],"AF_mm":7,"Z_mm":[54.5,59.5]})
                body=cylinder_z(a,f"NM1 WITNESS full M4 through space X{x} Y{row}",4.4,39,68,x,row)
                for target in [spindle,frame]:
                    witnesses.append({"role":"D4.4 bolt passage","body_id":body,"target_body_id":target,"center_xy_mm":[x,row],"D_mm":4.4,"Z_mm":[39,68]})
        for i in range(3):
            theta=(i+.5)*2*math.pi/3;x,z=9.25*math.cos(theta),123-9.25*math.sin(theta)
            body=a.ring(f"NM1 WITNESS tie head driver {i+1}",6.2,0,29.9,59,(x,z))
            witnesses.append({"role":"original tie head driver space","body_id":body,"target_body_id":spindle,"D_mm":6.2,"Y_mm":[29.9,59]})
        by={r["body_id"]:r for r in occurrences(c,{spindle,frame}|{w["body_id"] for w in witnesses})}
        for witness in witnesses:
            q=good_pair(c,by,witness["target_body_id"],witness["body_id"],contact=True)
            record["native_hardware_void_pairs"].append({"witness":witness,"native_query":q});checkpoint()
        save_native(c,WITNESS);record["native_hardware_witness_project"]=bind(WITNESS)
        restored=c.call("cad_load_project_model",{"model_json":clean_payload});require(not restored["scene"]["errors"],"Clean replay failed")
        final=save_native(c,DEST)
        for key in GEOMETRY:require(final[key][:len(original[key])]==original[key],"Source native history changed:"+key)
        require(final["views"][:len(original["views"])]==original["views"],"Source views changed")
        require(all(f["status"]["state"]=="ok" for f in final["document"]["history"]["features"]),"Native replay error")
        record.update(native_project=bind(DEST),native_feature_count=len(final["document"]["history"]["features"]),native_error_count=0,
            source_views_preserved=True,native_operation_suffix=final["body_features"][len(original["body_features"]):],
            added_named_views=[v["name"] for v in final["views"][len(original["views"]):]])
        checkpoint()
        export_evidence=io.BytesIO()
        with zipfile.ZipFile(export_evidence,"w",zipfile.ZIP_DEFLATED) as archive:
            for name,body in [("fixed-spindle",spindle),("candidate-frame",frame)]:
                print("Native closed-mesh export: "+name,flush=True)
                _,ascii_stl=find_base64(c.call("solid_export_stl",{"body_ids":[body],"scope":"definition","linear_deflection":.03,"angular_deflection":.15}))
                binary,proof=compact_native_stl(ascii_stl);review=mesh_review(binary)
                require(review["connected_components"]==1 and review["boundary_edge_count"]==0 and review["nonmanifold_edge_count"]==0,"Part is not one connected closed mesh")
                path=NATIVE/("NM1-"+name+".stl");write(path,binary)
                archive.writestr(name+"-native.stl",ascii_stl)
                _,step=find_base64(c.call("solid_export_step",{"body_ids":[body]}));archive.writestr(name+".step",step)
                record["exports"][name]={**bind(path),"body_id":body,"mesh_review":review,"native_ASCII_member":name+"-native.stl",
                    "native_ASCII_sha256":hashlib.sha256(ascii_stl).hexdigest(),"native_ASCII_bytes":len(ascii_stl),
                    "serialization_geometry_proof":proof,"STEP_member":name+".step","STEP_sha256":hashlib.sha256(step).hexdigest(),"STEP_bytes":len(step)}
                checkpoint()
        archive_path=NATIVE/"NM1-native-exports.zip";write(archive_path,export_evidence.getvalue());record["native_export_archive"]=bind(archive_path)
    require(sha(SOURCE)==SOURCE_SHA and sha(CANONICAL)==CANONICAL_SHA,"Source file changed")
    record.update(run_complete=True,status="NATIVE NM1 GEOMETRIC CANDIDATE COMPLETE; full chassis screen pending; strength and physical fit HOLD",
        source_saved_file_unchanged=True,canonical_saved_file_unchanged=True,native_output_bytes=bytes_below(NATIVE),study_output_bytes=bytes_below(OUT))
    checkpoint()
    print(json.dumps({"native_project":record["native_project"],"pairs":len(record["native_component_pairs"]),
        "hardware_voids":len(record["native_hardware_void_pairs"]),"exports":record["exports"]}),flush=True)


if __name__=="__main__":main()
