"""One bounded clean native NM1 support rebuild; no legacy stator unions.

All support unions precede cuts. The final flattened frame precedes floor
matching. A failed section/closed-mesh gate rejects this candidate explicitly.
"""
from datetime import datetime, timezone
import hashlib
import io
import json
import math
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode=True
from inspect_wheel_mount import ROOT,OUT,SOURCE,SOURCE_SHA,CANONICAL,CANONICAL_SHA,sha,bind
from inspect_wheel_mount_local import Inspector
from design_wheel_mount import good_pair,mesh_review,compact_native_stl,GEOMETRY
from refine_indoor_wheel import cylinder_z
from inspect_wheel_nut_envelopes import hex_prism
from native_cad_client import NativeCadClient,find_base64,DEFAULT_EXECUTABLE
from check_battery_corridors import occurrences

NATIVE=OUT/"native"
REPORT=OUT/"native-NM1-final.json"
DEST=NATIVE/"Roller-300-NM1-wheel-mount-final.limo"
FAIL=NATIVE/"NM1-clean-rebuild-rejected.limo"
WITNESS=NATIVE/"NM1-final-hardware-witness.limo"


def require(ok,message):
    if not ok:raise RuntimeError(message)


def write(path,data):
    require(not path.exists(),"Refuse to overwrite retained evidence")
    native_bytes=sum(p.stat().st_size for p in NATIVE.rglob("*")if p.is_file())
    study_bytes=sum(p.stat().st_size for p in OUT.rglob("*")if p.is_file())
    require(native_bytes+len(data)<=26*1024*1024,"26MiB native partition")
    require(study_bytes+len(data)<=32*1024*1024,"32MiB aggregate")
    path.write_bytes(data)


def save_native(client,path):
    payload=client.call("cad_project_model",{})["value"];model=json.loads(payload)
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,"w",zipfile.ZIP_DEFLATED)as z:
        z.writestr("manifest.json",json.dumps({"application":"Limo CAD","application_version":"0.2.2","container_version":1,
            "format":"limo-cad-project","model":"model.json","model_schema_version":model["schema_version"],
            "saved_at":datetime.now(timezone.utc).isoformat()},indent=2));z.writestr("model.json",payload)
    write(path,stream.getvalue());return model


def triangle(a,name,x0,x1):
    a.call("sketch_begin",{"name":name,"plane":{"type":"origin_plane","plane":"yz"}})
    a.call("sketch_set_grid_snap",{"enabled":False})
    pts=[(30,58.8),(98,58.8),(30,98)]
    for i in range(3):
        p,q=pts[i],pts[(i+1)%3]
        a.call("sketch_add_line_locked",{"from":{"x":p[0],"y":p[1]},"to_hint":{"x":q[0],"y":q[1]}})
    a.call("sketch_finish",{})
    a.call("solid_extrude",{"sketch_name":name,"profile_indices":[0],"operation":"new_body","extent":{"type":"symmetric","distance":x1-x0},"taper_angle_deg":0,"flip":False,"target_body_ids":[]})
    b=a.added();a.move(b,[(x0+x1)/2,0,0]);return b


def hex_z(a,name,af,z0,z1,x,y):
    body=hex_prism(a,name,af,-(z1-z0)/2,(z1-z0)/2,0,123)
    a.call("solid_move_copy",{"body_ids":[body],"translation":{"x":x,"y":y,"z":(z0+z1)/2-123},
        "rotation":[math.sqrt(.5),0,0,math.sqrt(.5)],"pivot":{"x":0,"y":0,"z":123},"copy":False})
    return body


def repair_M3(a,record):
    theta=4*math.pi/3;fx,fz=115*math.cos(theta),123-115*math.sin(theta)
    a.combine(1,a.ring("NM1 flange5 receiving restoration inside oldboss",8,0,139.8,143.5,(fx,fz)))
    for i in range(6):
        theta=i*math.pi/3;x,z=115*math.cos(theta),123-115*math.sin(theta)
        a.combine(1,hex_prism(a,f"NM1 flange{i+1} AF6.05 extended entry",6.05,137,143.5,x,z),"cut")
        a.bore(1,f"NM1 flange{i+1} D3.4 originalaxis",3.4,139,148,x,z)
    for i in [1,2]:
        theta=(i+.5)*2*math.pi/3;x,z=9.25*math.cos(theta),123-9.25*math.sin(theta)
        patch=a.ring(f"NM1 cap tie{i+1} local receiving restoration",8.2 if i==1 else 11.2,0,145.25,145.9,(x,z))
        if i==2:
            a.combine(patch,a.ring("NM1 cap3 patch limited to original cap annulus",27.5,8,145.25,145.9),"intersect")
        a.combine(71,patch)
        a.combine(71,hex_prism(a,f"NM1 cap tie{i+1} AF6.05 receiving cell",6.05,145.3,146.1,x,z),"cut")
        a.bore(71,f"NM1 cap tie{i+1} originalD3.4axis",3.4,144,146.1,x,z)
    record["M3_changes"]={"flange_indices_extended":[1,2,3,4,5,6],"flange_local_fill_index":5,"AF_mm":6.05,
        "flange_cut_Y_mm":[137,143.5],"flange_closed_nut_seat_Y_mm":143.5,"fixed_cap_indices_rebuilt":[2,3],
        "fixed_cap_cut_Y_mm":[145.3,146.1],"fixed_cap_original_nut_seat_Y_mm":145.3,
        "outer_rim_wall_nominal_mm":120.8-115-6.05/math.sqrt(3),
        "entry_route":"Radial approach atY137.1..139.5, then axial advance toloadedY141.1..143.5; final continuous sweep proof is independent."}


def main():
    require(not REPORT.exists()and not DEST.exists()and not FAIL.exists(),"Clean rebuild already attempted")
    require(sha(SOURCE)==SOURCE_SHA and sha(CANONICAL)==CANONICAL_SHA,"Source pin changed")
    source_proof=ROOT/"design/indoor-wheel-2026-10-18/native-organic-light-R2-prototype.json"
    baseline=json.loads(source_proof.read_text(encoding="utf-8"))
    with zipfile.ZipFile(SOURCE)as z:text=z.read("model.json").decode()
    original=json.loads(text)
    manifest=DEFAULT_EXECUTABLE.parent/"runtime-manifest.json";runtime=json.loads(manifest.read_text(encoding="utf-8"))
    require(all(sha(DEFAULT_EXECUTABLE.parent/p["path"])==p["sha256"]for p in runtime["payload"]),"Installed build mismatch")
    record={"schema_version":1,"revision":"NM1-final-clean-rebuild","run_complete":False,"status":"IN PROGRESS",
        "owner":"Roller-300","native_output_budget_bytes":26*1024*1024,"study_output_budget_bytes":32*1024*1024,
        "release_condition":"Retain native candidate and proofs while referenced; preserve rejected byte-exact evidence in registered archive.",
        "created_at_utc":datetime.now(timezone.utc).isoformat(),"inputs":{"R2_native_source":bind(SOURCE),"R2_source_proof":bind(source_proof),
            "canonical":bind(CANONICAL),"authoring_tool":bind(Path(__file__)),"native_client":bind(ROOT/"tools/native_cad_client.py"),
            "hex_helper":bind(ROOT/"tools/inspect_wheel_nut_envelopes.py"),"budget_reallocation":bind(OUT/"budget-reallocation.json")},
        "native_build":{"executable":str(DEFAULT_EXECUTABLE),"executable_sha256":sha(DEFAULT_EXECUTABLE),"runtime_manifest_sha256":sha(manifest),"all_payload_hashes_match":True},
        "parts":dict(baseline["parts"]),"candidate_frame_body_id":96,"historical_replaced_body_ids":[61],
        "historical_body_policy":"Old stator61 retained in native history and hidden by default/newviews; selected physical module uses only parts map. Old15source view objects remain unchanged.",
        "one_left_wheel_module_and_both_frame_mount_interfaces":True,"physical_fit_qualified":False,"strength_qualified":False,
        "FEA_performed":False,"silent_behavior_qualified":False,"journal_cantilever_eliminated":False,
        "design":{"upper_legs_X_mm":[[-21,-12],[12,21]],"upper_legs_Y_mm":[30,61],"upper_legs_Z_mm":[58.8,123],
            "root_OD_ID_mm":[44,8],"root_Y_mm":[30,61],"journal_OD_ID_mm":[24.8,12],"journal_Y_mm":[60.8,144.1],
            "inner_stop_OD_ID_mm":[27.5,12],"inner_stop_Y_mm":[61,69],"head_seat_Y_mm":59,
            "floor_bar_X_mm":[[-26,-12],[12,26]],"floor_bar_Y_mm":[30,98],"floor_blank_Z_mm":[47.9,59],
            "lower_web_X_mm":[[-26,-18],[18,26]],"lower_web_YZ_points_mm":[[30,58.8],[98,58.8],[30,98]],
            "mount_axes_per_side_XY_mm":[[-19,57.5],[19,57.5],[-19,92.5],[19,92.5]],"frame_pad_D_mm":14,"frame_pad_Z_mm":[43.5,50],
            "upper_washer_channel_Y_width_mm":12.3,"upper_washer_channel_Z_mm":[54.5,55.8],
            "nyloc_channel_Y_width_mm":7.4,"nyloc_channel_Z_mm":[55.3,60.9],"local_roof_Z_mm":66,
            "M4_bore_D_mm":4.4,"M4_bore_Z_mm":[39,70],"hardware":"M4x25, twoDIN9021 OD12/t1 washers perbolt, DIN985M4 nylon-insert nut; dimensions and screw tolerance require receiving fit.",
            "upper_washer_outer_row_overhang_mm":.5,"full_washer_support_qualified":False,
            "off_screw_nut_keeper":False,"installed_screw_retains_nut":True},
        "native_sections":[],"native_component_pairs":[],"native_hardware_void_pairs":[],"exports":{}}
    def save():
        raw=(json.dumps(record,indent=2)+"\n").encode();require(len(raw)<2*1024*1024,"Record size cap");REPORT.write_bytes(raw)
    save()
    with NativeCadClient(timeout_seconds=180)as c:
        try:
            print("Load immutable R2; build one fresh support blank",flush=True)
            loaded=c.call("cad_load_project_model",{"model_json":text});require(not loaded["scene"]["errors"],"Source replay errors")
            a=Inspector(c);a.ids={b["id"]for b in a.bodies()}
            spindle=a.ring("NM1 CLEAN fixed deep root",44,8,30,61)
            record["parts"]["fixed-spindle"]=spindle;save()
            a.combine(spindle,a.ring("NM1 CLEAN fixed journal",24.8,12,60.8,144.1))
            a.combine(spindle,a.ring("NM1 CLEAN inboard inner-race stop",27.5,12,61,69))
            for side in [-1,1]:
                x0=-21 if side<0 else 12;f0=-26 if side<0 else 12
                a.combine(spindle,a.box(f"NM1 CLEAN upperleg {side}",[x0,30,58.8],[9,31,64.2]))
                a.combine(spindle,a.box(f"NM1 CLEAN floorbar {side}",[f0,30,47.9],[14,68,11.1]))
                a.combine(spindle,triangle(a,f"NM1 CLEAN lowerweb {side}",-26 if side<0 else 18,-18 if side<0 else 26))
                for row in [57.5,92.5]:a.combine(spindle,a.box(f"NM1 CLEAN localnutroof {side} {row}",[f0,row-5.5,54],[14,11,12]))
            print("Fresh blank built; finalize flat frame pads before support match",flush=True)
            frame=96;a.bore(frame,"NM1 right retired aperture",46,-105.1,-96.5)
            for sy in [-1,1]:
                for x in [-19,19]:
                    for row in [57.5,92.5]:
                        y=sy*row
                        a.combine(frame,cylinder_z(a,f"NM1 frameD14pad {x} {y}",14,43.5,50,x,y))
            for sy in [-1,1]:
                for x in [-19,19]:
                    for row in [57.5,92.5]:
                        y=sy*row
                        a.combine(frame,cylinder_z(a,f"NM1 flattenpadtop {x} {y}",14,50,70,x,y),"cut")
                        a.combine(frame,cylinder_z(a,f"NM1 frameM4through {x} {y}",4.4,39,70,x,y),"cut")
            # All support cuts follow its completed primitive union.
            for x in [21,-30]:a.combine(spindle,a.box(f"NM1 upperflats {x}",[x,29.9,98],[9,31.2,50]),"cut")
            for i in range(3):
                theta=(i+.5)*2*math.pi/3;x,z=9.25*math.cos(theta),123-9.25*math.sin(theta)
                a.bore(spindle,f"NM1 originalD3.4tie {i+1}",3.4,29.9,144.2,x,z)
                a.bore(spindle,f"NM1 originalheadseat59 {i+1}",6.2,29.9,59,x,z)
            a.combine(spindle,frame,"cut",keep=True)
            for x in [-19,19]:
                for row in [57.5,92.5]:
                    a.combine(spindle,cylinder_z(a,f"NM1 supportM4through {x} {row}",4.4,39,70,x,row),"cut")
                    a.combine(spindle,a.box(f"NM1 upperwasherentry {x} {row}",[12.85 if x>0 else -26.1,row-6.15,54.5],[13.25,12.3,1.3]),"cut")
                    a.combine(spindle,a.box(f"NM1 nylocentry {x} {row}",[14.6 if x>0 else -26.1,row-3.7,55.3],[11.5,7.4,5.6]),"cut")
            record["native_body_metrics"]=a.bodies();save()
            print("Inspect fresh actual upper and floor sections",flush=True)
            for plane,offset in [("xy",100),("xy",110),("xz",40),("yz",19),("xy",52)]:
                args={"body_id":spindle,"plane":plane,"offset_mm":offset,"include_cutaway":False,"deflection_mm":.01}
                record["native_sections"].append({"arguments":args,"result":c.call("solid_section_review",args)});save()
            q=record["native_sections"][0]["result"]
            require(q["bounds_mm"][2]-q["bounds_mm"][0]<43 and q["bounds_mm"][3]<62,"Fresh native upper section is not the physical leg section")
            # Check the clean support mesh before any receiving-cell work.
            _,raw=find_base64(c.call("solid_export_stl",{"body_ids":[spindle],"scope":"definition","linear_deflection":.03,"angular_deflection":.15}))
            binary,serialization=compact_native_stl(raw);mesh=mesh_review(binary)
            record["fresh_support_mesh_gate"]=mesh;save()
            require(mesh["connected_components"]==1 and mesh["boundary_edge_count"]==0 and mesh["nonmanifold_edge_count"]==0,"Fresh support mesh is not one closed connected solid")
            print("Fresh support section and mesh gates passed",flush=True)
            repair_M3(a,record);save()
            ids=set(record["parts"].values())|{frame};by={r["body_id"]:r for r in occurrences(c,ids)}
            for changed in [spindle,frame,1,71]:
                for name,other in [*record["parts"].items(),("candidate-frame",frame)]:
                    if other==changed:continue
                    allowed=(changed==spindle and name in["bearing-reference-1","bearing-reference-2","fixed-end-cap","candidate-frame"])or(changed==frame and other==spindle)or(changed==1 and name in["bearing-reference-1","bearing-reference-2","bearing-retainer"])or(changed==71 and other==spindle)
                    row=good_pair(c,by,changed,other,contact=allowed)
                    record["native_component_pairs"].append({"changed_body_id":changed,"other_name":name,"other_body_id":other,"native_query":row});save()
                print(f"Final part {changed} native focused pairs clear",flush=True)
            visibility=original["visibility"]
            c.call("project_set_visibility",{"hidden_body_ids":sorted(set(visibility.get("hidden_body_ids",[]))|{61}),
                "hidden_datum_plane_ids":visibility.get("hidden_datum_plane_ids",[]),"hidden_sketch_names":visibility.get("hidden_sketch_names",[])})
            c.call("cad_set_document_name",{"name":"Roller-300 NM1 clean deep saddle mount - physical fit and strength HOLD"})
            for name,visible in[("16 NM1 clean support and flat chassis pads",[spindle,frame]),("17 NM1 final wheel mounting candidate",list(ids))]:
                c.call("upsert_named_view",{"name":name,"visible_body_ids":visible,"camera":{"position":[260,380,250],"target":[0,90,115],"up":[0,0,1]}})
            clean=c.call("cad_project_model",{})["value"]
            witnesses=[]
            for x in[-19,19]:
                for row in[57.5,92.5]:
                    b=hex_z(a,f"NM1 WITNESS maximumM4nut {x} {row}",7,55.4,60.6,x,row)
                    witnesses.append({"role":"AF7 maximum nut envelope through washer tolerance","body_id":b,"target_body_id":spindle})
                    b=cylinder_z(a,f"NM1 WITNESS washerD12 {x} {row}",12,54.5,55.6,x,row)
                    # A filled OD12 disc is conservative for actual annular washer.
                    witnesses.append({"role":"OD12 upperwasher maxthickness envelope","body_id":b,"target_body_id":spindle})
                    b=cylinder_z(a,f"NM1 WITNESS throughD4.4 {x} {row}",4.4,39,70,x,row)
                    for target in[spindle,frame]:witnesses.append({"role":"D4.4 throughpassage","body_id":b,"target_body_id":target})
            for i in range(3):
                t=(i+.5)*2*math.pi/3;b=a.ring(f"NM1 WITNESS originaltieheaddriver {i+1}",6.2,0,29.9,59,(9.25*math.cos(t),123-9.25*math.sin(t)))
                witnesses.append({"role":"original tie head seat/driver space","body_id":b,"target_body_id":spindle})
            by={r["body_id"]:r for r in occurrences(c,{spindle,frame}|{w["body_id"]for w in witnesses})}
            for w in witnesses:
                record["native_hardware_void_pairs"].append({"witness":w,"native_query":good_pair(c,by,w["target_body_id"],w["body_id"],contact=True)});save()
            save_native(c,WITNESS);record["native_hardware_witness_project"]=bind(WITNESS)
            loaded=c.call("cad_load_project_model",{"model_json":clean});require(not loaded["scene"]["errors"],"Clean final replay error")
            final=save_native(c,DEST)
            for key in GEOMETRY:require(final[key][:len(original[key])]==original[key],"Native source table changed:"+key)
            require(final["views"][:len(original["views"])]==original["views"],"Source view object changed")
            record.update(native_project=bind(DEST),native_error_count=0,native_feature_count=len(final["document"]["history"]["features"]),
                source_view_objects_preserved=True,native_operation_suffix=final["body_features"][len(original["body_features"]):])
            save()
            stream=io.BytesIO()
            with zipfile.ZipFile(stream,"w",zipfile.ZIP_DEFLATED)as z:
                for name,body in[("fixed-spindle",spindle),("candidate-frame",frame),("wheel-core",1),("fixed-end-cap",71)]:
                    _,raw=find_base64(c.call("solid_export_stl",{"body_ids":[body],"scope":"definition","linear_deflection":.03,"angular_deflection":.15}))
                    binary,proof=compact_native_stl(raw);mesh=mesh_review(binary)
                    require(mesh["connected_components"]==1 and mesh["boundary_edge_count"]==0 and mesh["nonmanifold_edge_count"]==0,"Final part mesh failed:"+name)
                    path=NATIVE/("NM1-final-"+name+".stl");write(path,binary);z.writestr(name+"-native.stl",raw)
                    rec={**bind(path),"body_id":body,"mesh_review":mesh,"native_ASCII_member":name+"-native.stl","native_ASCII_sha256":hashlib.sha256(raw).hexdigest(),"serialization_geometry_proof":proof}
                    if name in["fixed-spindle","candidate-frame"]:
                        _,step=find_base64(c.call("solid_export_step",{"body_ids":[body]}));z.writestr(name+".step",step)
                        rec.update(STEP_member=name+".step",STEP_sha256=hashlib.sha256(step).hexdigest(),STEP_bytes=len(step))
                    record["exports"][name]=rec;save();print("Final native closed export: "+name,flush=True)
            path=NATIVE/"NM1-final-native-exports.zip";write(path,stream.getvalue());record["native_export_archive"]=bind(path)
        except Exception as error:
            record["status"]="REJECTED CLEAN NATIVE REBUILD: "+str(error)
            try:
                if not FAIL.exists():save_native(c,FAIL)
                record["rejected_native_project"]=bind(FAIL)
                model=json.loads(c.call("cad_project_model",{})["value"])
                record["native_feature_errors"]=[f for f in model["document"]["history"]["features"]if f["status"]["state"]!="ok"]
            except Exception as recovery_error:record["recovery_error"]=str(recovery_error)
            save();print(json.dumps({"rejected":True,"error":str(error),"native_errors":record.get("native_feature_errors",[])}),flush=True)
            return
    require(sha(SOURCE)==SOURCE_SHA and sha(CANONICAL)==CANONICAL_SHA,"Source changed")
    record.update(run_complete=True,status="NATIVE NM1 FINAL GEOMETRIC CANDIDATE COMPLETE; independent chassis/entry/replay and physical strength gates are separate",source_saved_file_unchanged=True,canonical_saved_file_unchanged=True)
    save();print(json.dumps({"native_project":record["native_project"],"spindle_body_id":record["parts"]["fixed-spindle"]}),flush=True)


if __name__=="__main__":main()
