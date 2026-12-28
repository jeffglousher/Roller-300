"""Native Common controls and containment-safe NM1 hardware-void checks.

The frozen candidate is never edited. Every witness is copied before native
Common, whose actual empty face/edge arrays are retained; pair volume is only
a boundary screen. The saved scratch project preserves all native history.
"""
from datetime import datetime,timezone
import json
import math
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode=True
from rebuild_wheel_mount import (ROOT,OUT,NATIVE,SOURCE,SOURCE_SHA,CANONICAL,
    CANONICAL_SHA,NativeCadClient,Inspector,sha,bind,require,save_native,hex_z,
    cylinder_z,occurrences,GEOMETRY)
from check_battery_corridors import query
from validate_frame_adjustment import geometry_record

SOURCE_FINAL=NATIVE/"Roller-300-NM1-wheel-mount-final.limo"
EXPECTED="42e201c00810e80b10591972a0899b14702d8f99b01cbb3a3e8f94acd3e2218a"
REPORT=OUT/"native-NM1-hardware-common.json"
WITNESS=NATIVE/"NM1-hardware-common-witness.limo"


def main():
    require(not REPORT.exists()and not WITNESS.exists(),"Common inspection already attempted")
    require(sha(SOURCE_FINAL)==EXPECTED and sha(SOURCE)==SOURCE_SHA and sha(CANONICAL)==CANONICAL_SHA,"Input pin changed")
    with zipfile.ZipFile(SOURCE_FINAL)as z:text=z.read("model.json").decode()
    original=json.loads(text)
    record={"schema_version":1,"run_complete":False,"status":"IN PROGRESS","owner":"Roller-300",
        "method":"Native identity-copy and unconditional solid_combine intersect; zero faces AND zero edges, not assembly pair overlap volume, certify empty Common.",
        "created_at_utc":datetime.now(timezone.utc).isoformat(),
        "inputs":{"candidate":bind(SOURCE_FINAL),"checker":bind(Path(__file__)),
            "native_client":bind(ROOT/"tools/native_cad_client.py"),"geometry_reader":bind(ROOT/"tools/validate_frame_adjustment.py"),
            "witness_helper":bind(ROOT/"tools/rebuild_wheel_mount.py")},
        "native_output_budget_bytes":26*1024*1024,"study_output_budget_bytes":32*1024*1024,
        "physical_fit_qualified":False,"strength_qualified":False,"positive_control":None,"hardware_voids":[]}
    def save():
        raw=(json.dumps(record,indent=2)+"\n").encode();require(len(raw)<1024*1024,"Common receipt bound")
        require(sum(p.stat().st_size for p in OUT.rglob("*")if p.is_file()and p!=REPORT)+len(raw)<=32*1024*1024,"Study cap")
        REPORT.write_bytes(raw)
    save()
    with NativeCadClient(timeout_seconds=180)as c:
        try:
            print("Load frozen candidate for native Common controls",flush=True)
            loaded=c.call("cad_load_project_model",{"model_json":text});require(not loaded["scene"]["errors"],"Source replay error")
            a=Inspector(c);a.ids={b["id"]for b in a.bodies()}
            def common(witness,target,expected_bounds,role):
                boxes={b["id"]:b for b in a.bodies()};actual=boxes[witness]
                out={"role":role,"witness_body_id":witness,"target_body_id":target,
                    "expected_bbox_mm":expected_bounds,"actual_native_bbox_mm":[actual["bbox_min"],actual["bbox_max"]],"bbox_verified":False}
                for i in range(3):
                    require(abs(actual["bbox_min"][i]-expected_bounds[0][i])<.002 and abs(actual["bbox_max"][i]-expected_bounds[1][i])<.002,"Actual native witness misplaced:"+role)
                out["bbox_verified"]=True
                by={r["body_id"]:r for r in occurrences(c,{witness,target})}
                out["boundary_only_native_query"]=query(c,by[witness],by[target])
                old={f["id"]for f in c.call("cad_document",{})["features"]}
                c.call("solid_move_copy",{"body_ids":[witness],"translation":{"x":0,"y":0,"z":0},"rotation":[0,0,0,1],"pivot":{"x":0,"y":0,"z":123},"copy":True})
                scratch=a.added();out["scratch_copy_body_id"]=scratch
                out["copy_feature_ids"]=[f["id"]for f in c.call("cad_document",{})["features"]if f["id"]not in old]
                old={f["id"]for f in c.call("cad_document",{})["features"]}
                result=c.call("solid_combine",{"target_body_id":scratch,"tool_body_ids":[target],"operation":"intersect","keep_tools":True})
                geom=geometry_record(result,scratch);require(geom is not None,"Actual Common topology missing")
                counts={"faces":len(geom["faces"]),"edges":len(geom["edges"])}
                out.update(operation="intersect",keep_tools=True,tool_body_ids=[target],
                    common_feature_ids=[f["id"]for f in c.call("cad_document",{})["features"]if f["id"]not in old],
                    native_topology_counts=counts,
                    raw_native_topology={"body_id":scratch,"faces":geom["faces"]if counts["faces"]==0 else "NONEMPTY","edges":geom["edges"]if counts["edges"]==0 else "NONEMPTY"},
                    native_query_errors=result["scene"]["errors"])
                require(not out["native_query_errors"],"Native Common feature errors")
                a.ids={b["id"]for b in a.bodies()}
                if counts["faces"]or counts["edges"]:
                    out["nonempty_common_native_metrics"]=next(b for b in a.bodies()if b["id"]==scratch)
                return out
            # The cube is strictly inside a known material floor band, away
            # from the D4.4 bolt bore and all channel planes.
            cube=a.box("NM1 COMMON positive inside floor",[-24,55.5,51],[1,1,1])
            control=common(cube,137,[[-24,55.5,51],[-23,56.5,52]],"Positive fully-contained floor cube")
            record["positive_control"]=control;save()
            require(control["native_topology_counts"]=={"faces":6,"edges":12},"Common failed contained positivecontrol")
            for k in ["bbox_min","bbox_max"]:
                require(all(abs(control["nonempty_common_native_metrics"][k][i]-([-24,55.5,51]if k=="bbox_min"else[-23,56.5,52])[i])<.002 for i in range(3)),"Common positivecontrol bounds differ")
            record["positive_control_passed"]=True;save();print("CONTAINED POSITIVE COMMON CONTROL PASSED",flush=True)
            specs=[]
            # Upperwasher first is the negative control at an intentional face.
            for x in [-19,19]:
                for row in [57.5,92.5]:
                    b=cylinder_z(a,f"NM1 COMMON upperwasher {x} {row}",12,54.5,55.6,x,row)
                    specs.append((b,137,[[x-6,row-6,54.5],[x+6,row+6,55.6]],"OD12 upperwasher maxthickness"))
                    b=hex_z(a,f"NM1 COMMON AF7nut {x} {row}",7,55.4,60.6,x,row);rx=7/math.sqrt(3)
                    specs.append((b,137,[[x-rx,row-3.5,55.4],[x+rx,row+3.5,60.6]],"MaximumAF7 M4nyloc acrosswasher tolerance"))
                    b=cylinder_z(a,f"NM1 COMMON bolt passage {x} {row}",4.4,39,70,x,row)
                    for target in [137,96]:specs.append((b,target,[[x-2.2,row-2.2,39],[x+2.2,row+2.2,70]],"D4.4 throughpassage"))
            for sy in [-1,1]:
                for x in [-19,19]:
                    for row in [57.5,92.5]:
                        y=sy*row;b=cylinder_z(a,f"NM1 COMMON bottomwasher {x} {y}",12,42.4,43.5,x,y)
                        specs.append((b,96,[[x-6,y-6,42.4],[x+6,y+6,43.5]],"OD12 underframewasher maxthickness"))
            for i in range(3):
                t=(i+.5)*2*math.pi/3;x,z=9.25*math.cos(t),123-9.25*math.sin(t)
                b=a.ring(f"NM1 COMMON tie driver{i+1}",6.2,0,29.9,59,(x,z))
                specs.append((b,137,[[x-3.1,29.9,z-3.1],[x+3.1,59,z+3.1]],"OriginalM3 tiehead and driver space"))
            for i,(body,target,bounds,role)in enumerate(specs):
                out=common(body,target,bounds,role);record["hardware_voids"].append(out);save()
                require(out["native_topology_counts"]=={"faces":0,"edges":0},"Nonempty native hardware Common:"+role)
                out["empty_common_verified"]=True;save();print("Hardware Common empty "+str(i+1)+"/27",flush=True)
            record["hardware_voids_common_passed"]=True
        except Exception as error:
            record["status"]="INCOMPLETE/FAILED Common verification: "+str(error)
            record["error"]=str(error);save()
        finally:
            try:
                witness=save_native(c,WITNESS)
                for key in GEOMETRY:require(witness[key][:len(original[key])]==original[key],"Candidate source prefix changed:"+key)
                require(witness["views"]==original["views"],"Candidate view changed")
                record["native_witness_project"]=bind(WITNESS)
                record["source_geometry_prefix_preserved"]=True
                record["native_operation_suffix"]=witness["body_features"][len(original["body_features"]):]
            except Exception as error:record["witness_save_error"]=str(error)
            save()
    record.update(run_complete=True,candidate_saved_file_unchanged=sha(SOURCE_FINAL)==EXPECTED,
        owned_helper_closed=True,physical_fit_qualified=False,strength_qualified=False)
    if record.get("hardware_voids_common_passed")and record.get("native_witness_project"):
        record["status"]="COMPLETE: contained positivecontrol and27literal-empty native hardwareCommon results; physical fit and strength remainHOLD"
    save();print(json.dumps({"status":record["status"],"rows":len(record["hardware_voids"]),"record":str(REPORT.relative_to(ROOT))}),flush=True)


if __name__=="__main__":main()
