"""Append four measured chassis-clearance relief cuts to immutable NM1.

Unchanged native source prefixes and strictly subtractive edits transfer the
27 containment-safe hardware certificates. Thirty unique modified-module
relationships are checked by unconditional native Common in the same helper.
"""
from datetime import datetime,timezone
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode=True
from rebuild_wheel_mount import (ROOT,OUT,NATIVE,SOURCE,SOURCE_SHA,CANONICAL,
    CANONICAL_SHA,NativeCadClient,Inspector,sha,bind,require,write,save_native,
    mesh_review,compact_native_stl,find_base64,GEOMETRY)
from refine_wheel_mount_tangency import export_stl
from validate_frame_adjustment import geometry_record

DONOR=NATIVE/"Roller-300-NM1-wheel-mount-final.limo"
DONOR_SHA="42e201c00810e80b10591972a0899b14702d8f99b01cbb3a3e8f94acd3e2218a"
DEST=NATIVE/"Roller-300-NM1-wheel-mount-final2.limo"
REPORT=OUT/"native-NM1-final2.json"
ARCHIVE=NATIVE/"NM1-final2-spindle-exports.zip"
HANDOFF=OUT/"native-NM1-final2-export-handoff.json"
CUTS=[
    {"role":"positive outerweb carrier travel relief","origin_mm":[23.2,29.9,83.8],"size_mm":[3.9,68.2,64.2]},
    {"role":"negative outerweb carrier travel relief","origin_mm":[-27.1,29.9,83.8],"size_mm":[3.9,68.2,64.2]},
    {"role":"positive upperleg battery cradle corner relief","origin_mm":[19.7,29.9,98.8],"size_mm":[7.4,14.3,10.4]},
    {"role":"negative upperleg battery cradle corner relief","origin_mm":[-27.1,29.9,98.8],"size_mm":[7.4,14.3,10.4]},
]


def main():
    require(not REPORT.exists()and not DEST.exists()and not ARCHIVE.exists(),"Do not rerun retained final2")
    require(sha(DONOR)==DONOR_SHA and sha(SOURCE)==SOURCE_SHA and sha(CANONICAL)==CANONICAL_SHA,"Input source changed")
    common_path=OUT/"native-NM1-hardware-common.json";hardware=json.loads(common_path.read_text())
    require(hardware.get("hardware_voids_common_passed")and len(hardware["hardware_voids"])==27,"Hardware Common not complete")
    with zipfile.ZipFile(DONOR)as z:text=z.read("model.json").decode()
    source=json.loads(text)
    exports=json.loads((OUT/"native-NM1-export-handoff.json").read_text())
    record={"schema_version":1,"revision":"NM1-final2-measured-chassis-reliefs","run_complete":False,"status":"IN PROGRESS",
        "owner":"Roller-300","native_output_budget_bytes":26*1024*1024,"study_output_budget_bytes":32*1024*1024,
        "created_at_utc":datetime.now(timezone.utc).isoformat(),
        "inputs":{"native_donor":bind(DONOR),"R2_source":bind(SOURCE),"canonical":bind(CANONICAL),
            "hardware_common_proof":bind(common_path),"measured_chassis_findings":bind(OUT/"native-NM1-chassis.json"),
            "authoring_tool":bind(Path(__file__)),"native_client":bind(ROOT/"tools/native_cad_client.py"),
            "native_export_helper":bind(ROOT/"tools/refine_wheel_mount_tangency.py")},
        "parts":exports["parts"],"candidate_frame_body_id":96,"native_cuts":[],"native_sections":[],
        "exports":{},"module_common_pairs":[],"native_error_count":0,
        "physical_fit_qualified":False,"strength_qualified":False,"FEA_performed":False,
        "silent_behavior_qualified":False,"journal_cantilever_eliminated":False,"full_chassis_screen_performed":False,
        "unchanged_part_exports":{"archive":exports["native_export_archive"],"parts":{k:v for k,v in exports["exports"].items()if k!="fixed-spindle"}}}
    def save():
        raw=(json.dumps(record,indent=2)+"\n").encode();require(len(raw)<1024*1024,"Final2 receipt bound")
        require(sum(p.stat().st_size for p in OUT.rglob("*")if p.is_file()and p!=REPORT)+len(raw)<=32*1024*1024,"32MiB study cap")
        REPORT.write_bytes(raw)
    save()
    with NativeCadClient(timeout_seconds=180)as c:
        try:
            print("Load immutable final1; append four measured subtractive reliefs",flush=True)
            loaded=c.call("cad_load_project_model",{"model_json":text});require(not loaded["scene"]["errors"],"Donor replay errors")
            a=Inspector(c);a.ids={b["id"]for b in a.bodies()}
            for i,spec in enumerate(CUTS):
                tool=a.box("NM1 FINAL2 "+spec["role"],spec["origin_mm"],spec["size_mm"])
                before={f["id"]for f in c.call("cad_document",{})["features"]}
                result=c.call("solid_combine",{"target_body_id":137,"tool_body_ids":[tool],"operation":"cut","keep_tools":False})
                require(not result["scene"]["errors"],"Native relief cut error")
                a.ids={b["id"]for b in a.bodies()}
                record["native_cuts"].append({**spec,"tool_body_id":tool,"target_body_id":137,"operation":"cut","keep_tools":False,
                    "cut_feature_ids":[f["id"]for f in c.call("cad_document",{})["features"]if f["id"]not in before]});save()
            for plane,offset in [("xy",100),("xy",105),("xz",40),("yz",19)]:
                args={"body_id":137,"plane":plane,"offset_mm":offset,"include_cutaway":False,"deflection_mm":.01}
                record["native_sections"].append({"arguments":args,"result":c.call("solid_section_review",args)});save()
            new=json.loads(c.call("cad_project_model",{})["value"])
            for key in GEOMETRY:require(new[key][:len(source[key])]==source[key],"Immutable source table changed:"+key)
            require(new["document"]["history"]["features"][:len(source["document"]["history"]["features"])]==source["document"]["history"]["features"],"Source history/suppression changed")
            source_cs=source["assembly"]["component_structure"];new_cs=new["assembly"]["component_structure"]
            for key in ["definitions","occurrences"]:
                by={x["id"]:x for x in new_cs[key]}
                require(all(by.get(x["id"])==x for x in source_cs[key]),"Original component identity/pose changed:"+key)
            suffix=new["body_features"][len(source["body_features"]):]
            tools={r["tool_body_id"]for r in record["native_cuts"]}
            require(all((r["type"]=="move_copy"and set(r["body_ids"])<=tools and not r["copy"])or(r["type"]=="combine"and r["target_body_id"]==137 and set(r["tool_body_ids"])<=tools and r["operation"]=="cut"and not r["keep_tools"])for r in suffix),"Non-subtractive source mutation")
            record["monotonic_hardware_transfer"]={"source_common_proof":bind(common_path),"source_target_body_ids":[137,96],
                "subtracted_body_id":137,"unchanged_frame_body_id":96,"native_source_prefix_preserved":True,
                "all_source_component_definitions_and_occurrence_records_preserved":True,
                "all27_empty_Common_results_transfer":True,"reason":"Final2 stator is a subset of final1 by four native cuts; frame96 is identical. Empty intersections with hardware remain empty under subtraction.",
                "positive_floor_material_preserved":True,"positive_floor_preservation_reason":"All added cuts haveZmin83.8 or98.8, disjoint from positivefloorcubeZ51..52 and washerfloorZ50..54.5.",
                "unchanged_rotor_endcap_body_ids":[1,71],"source_geometry_and_history_prefix_preserved":True}
            for name,visible in [("18 NM1 measured carrier and cradle reliefs",[137,96]),("19 NM1 final2 complete wheel mount",list(set(record["parts"].values())|{96}))]:
                c.call("upsert_named_view",{"name":name,"visible_body_ids":visible,"camera":{"position":[260,380,250],"target":[0,90,115],"up":[0,0,1]}})
            final=save_native(c,DEST);require(final["views"][:len(source["views"])]==source["views"],"Original17viewobjects changed")
            record.update(native_project=bind(DEST),native_feature_count=len(final["document"]["history"]["features"]),
                native_operation_suffix=final["body_features"][len(source["body_features"]):],source_view_objects_preserved=True,source_view_count=17)
            save();print("STABLE FINAL2 NATIVE "+json.dumps(record["native_project"]),flush=True)
            raw=export_stl(c,137,record,save);binary,proof=compact_native_stl(raw);mesh=mesh_review(binary)
            record["final2_spindle_mesh_review"]=mesh;save()
            require(mesh["connected_components"]==1 and mesh["boundary_edge_count"]==0 and mesh["nonmanifold_edge_count"]==0,"Final2 spindle not one closed connected mesh")
            _,step=find_base64(c.call("solid_export_step",{"body_ids":[137]}))
            stream=io.BytesIO()
            with zipfile.ZipFile(stream,"w",zipfile.ZIP_LZMA)as z:
                z.writestr("fixed-spindle.stl",binary);z.writestr("fixed-spindle-native.stl",raw);z.writestr("fixed-spindle.step",step)
            write(ARCHIVE,stream.getvalue())
            record["native_export_archive"]=bind(ARCHIVE)
            record["exports"]["fixed-spindle"]={"body_id":137,"STL_member":"fixed-spindle.stl","STL_sha256":hashlib.sha256(binary).hexdigest(),
                "native_ASCII_member":"fixed-spindle-native.stl","native_ASCII_sha256":hashlib.sha256(raw).hexdigest(),
                "STEP_member":"fixed-spindle.step","STEP_sha256":hashlib.sha256(step).hexdigest(),"STEP_bytes":len(step),
                "serialization_geometry_proof":proof,"mesh_review":mesh}
            handoff={k:record[k]for k in ["native_project","native_export_archive","exports","parts","candidate_frame_body_id","native_error_count"]}
            handoff.update(schema_version=1,run_complete=True,status="Final2 native spindle export handoff complete; moduleCommon/chassis/travel and physical gates are separate",physical_fit_qualified=False,strength_qualified=False)
            HANDOFF.write_text(json.dumps(handoff,indent=2)+"\n");record["native_export_handoff"]=bind(HANDOFF);save()
            print("STABLE FINAL2 EXPORT HANDOFF "+json.dumps(bind(HANDOFF)),flush=True)
            # Four changed parts vs the other six parts cover thirty unique
            # relationships. Native Common also handles fully nested solids.
            ids=set(record["parts"].values())|{96};pairs=set()
            for changed in [137,96,1,71]:
                for other in ids:
                    if changed!=other:pairs.add(tuple(sorted([changed,other])))
            require(len(pairs)==30,"Unexpected modified-module coverage")
            for first,second in sorted(pairs):
                before={f["id"]for f in c.call("cad_document",{})["features"]}
                c.call("solid_move_copy",{"body_ids":[first],"translation":{"x":0,"y":0,"z":0},"rotation":[0,0,0,1],"pivot":{"x":0,"y":0,"z":123},"copy":True})
                scratch=a.added();copy_ids=[f["id"]for f in c.call("cad_document",{})["features"]if f["id"]not in before]
                before={f["id"]for f in c.call("cad_document",{})["features"]}
                result=c.call("solid_combine",{"target_body_id":scratch,"tool_body_ids":[second],"operation":"intersect","keep_tools":True})
                geom=geometry_record(result,scratch);require(geom is not None,"ModuleCommon topology missing")
                counts={"faces":len(geom["faces"]),"edges":len(geom["edges"])}
                row={"source_body_ids":[first,second],"scratch_copy_body_id":scratch,"copy_feature_ids":copy_ids,
                    "operation":"intersect","tool_body_ids":[second],"keep_tools":True,
                    "common_feature_ids":[f["id"]for f in c.call("cad_document",{})["features"]if f["id"]not in before],
                    "raw_native_topology":{"body_id":scratch,"faces":geom["faces"]if counts["faces"]==0 else "NONEMPTY","edges":geom["edges"]if counts["edges"]==0 else "NONEMPTY"},
                    "native_topology_counts":counts,"native_query_errors":result["scene"]["errors"]}
                record["module_common_pairs"].append(row);save()
                require(not row["native_query_errors"]and counts=={"faces":0,"edges":0},"Nonempty native modified-module Common")
                a.ids={b["id"]for b in a.bodies()}
            scratch=json.loads(c.call("cad_project_model",{})["value"])
            for key in GEOMETRY:require(scratch[key][:len(final[key])]==final[key],"Scratchinspection changed final2:"+key)
            require(scratch["views"]==final["views"],"Scratchview changed")
            record["module_common_native_operation_suffix"]=scratch["body_features"][len(final["body_features"]):]
            record["module_common_source_prefix_preserved"]=True
        except Exception as error:
            record.update(run_complete=True,status="REJECTED/INCOMPLETE final2 gate: "+str(error),error=str(error));save();print(json.dumps({"error":str(error)}),flush=True);return
    require(sha(DONOR)==DONOR_SHA and sha(SOURCE)==SOURCE_SHA and sha(CANONICAL)==CANONICAL_SHA,"Immutable source changed")
    record.update(run_complete=True,status="Final2 native cuts/export/30moduleCommons and27monotonic hardwarevoids complete; independent fullchassis travel and physical strength gates remainseparate",
        hardware_voids_qualified_geometrically=True,module_changed_relationships_common_empty=True,
        candidate_saved_file_unchanged=True,canonical_saved_file_unchanged=True,source_saved_file_unchanged=True,owned_helper_closed=True)
    save();print(json.dumps({"record":str(REPORT.relative_to(ROOT)),"native_project":record["native_project"],"module_Common_count":30}),flush=True)


if __name__=="__main__":main()
