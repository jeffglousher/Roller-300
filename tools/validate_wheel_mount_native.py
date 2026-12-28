"""Read-only consistency gate for NM1 native Common and subtraction evidence.

This checks retained artifacts and their native history, not a new CAD replay,
an allowable load, a stress analysis or a physical fit/strength test.
"""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parents[1]
STUDY=ROOT/"design/wheel-mount-review-2026-10-18"
TABLES=("sketches","extrudes","revolves","sweeps","lofts","ribs","fillets","chamfers","holes","datum_planes","body_features")
DONOR_SHA="42e201c00810e80b10591972a0899b14702d8f99b01cbb3a3e8f94acd3e2218a"
FINAL_SHA="9d8365d85b70d7030a7da85fae603c1d7e9c99178b50b5ee0602002419e78c10"
WITNESS_SHA="8d6e203a240661716e5b54abbffbe2dcfc0bbf75b9d5b0c32bb45218754d09b1"
PARTS={"wheel-core":1,"tread":41,"retaining-ring":48,"fixed-spindle":137,"inner-spacer":70,
       "fixed-end-cap":71,"bearing-retainer":75,"bearing-reference-1":85,"bearing-reference-2":86}
CUTS=(([23.2,29.9,83.8],[3.9,68.2,64.2]),([-27.1,29.9,83.8],[3.9,68.2,64.2]),
      ([19.7,29.9,98.8],[7.4,14.3,10.4]),([-27.1,29.9,98.8],[7.4,14.3,10.4]))


class ProofError(RuntimeError): pass


def need(value,message):
    if not value:raise ProofError(message)


def close(actual,expected,tol=1e-6):
    return len(actual)==len(expected)and all(type(a)in(int,float)and math.isfinite(a)and abs(a-b)<=tol for a,b in zip(actual,expected))


def bound(binding):
    path=(ROOT/binding["path"]).resolve()
    need(path.is_relative_to(ROOT.resolve()),"Artifact escapes workspace")
    raw=path.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==binding["sha256"],"Bound artifact hash differs: "+binding["path"])
    if "bytes"in binding:need(len(raw)==binding["bytes"],"Bound artifact byte count differs")
    return raw


def read_model(binding):
    bound(binding)
    with zipfile.ZipFile(ROOT/binding["path"])as z:
        need(z.testzip()is None,"Native archive CRC failure")
        return json.loads(z.read("model.json"))


def load_bundle():
    common=json.loads((STUDY/"native-NM1-hardware-common.json").read_text())
    final=json.loads((STUDY/"native-NM1-final2.json").read_text())
    for record in [common,final]:
        for binding in record["inputs"].values():bound(binding)
    need(final["inputs"]["hardware_common_proof"]["sha256"]==hashlib.sha256((STUDY/"native-NM1-hardware-common.json").read_bytes()).hexdigest(),"Common transfer not pinned")
    return {"common":common,"final":final,"donor_model":read_model(common["inputs"]["candidate"]),
        "witness_model":read_model(common["native_witness_project"]),"final_model":read_model(final["native_project"])}


def prefix(source,target,views):
    for key in TABLES:need(target[key][:len(source[key])]==source[key],"Changed native source table: "+key)
    history=source["document"]["history"]["features"]
    need(target["document"]["history"]["features"][:len(history)]==history,"Changed source history/suppression")
    need(target["views"][:len(source["views"])]==source["views"],"Changed source view object")
    if views:need(target["views"]==source["views"],"Unexpected witness view")
    for key in ["definitions","occurrences"]:
        wanted=source["assembly"]["component_structure"][key]
        actual={x["id"]:x for x in target["assembly"]["component_structure"][key]}
        need(all(actual.get(x["id"])==x for x in wanted),"Changed source component identity/pose")


def identity_copy(operation,source,scratch):
    need(operation["type"]=="move_copy"and operation["body_ids"]==[source]and operation["result_body_ids"]==[scratch]
        and operation["copy"]is True,"Wrong native identity-copy source/result")
    need(close([operation["translation"][k]for k in "xyz"],[0,0,0])and close(operation["rotation"],[0,0,0,1])
        and close([operation["pivot"][k]for k in "xyz"],[0,0,123]),"Witness/module copy pose changed")


def common_operation(operation,scratch,tool):
    need(operation["type"]=="combine"and operation["target_body_id"]==scratch and operation["tool_body_ids"]==[tool]
        and operation["operation"]=="intersect"and operation["keep_tools"]is True,"Native Common operation/source differs")


def common_row(row,operations,source,tool):
    scratch=row["scratch_copy_body_id"]
    need(row["operation"]=="intersect"and row["keep_tools"]is True and row["tool_body_ids"]==[tool],"Common row operation/target differs")
    need(len(row["copy_feature_ids"])==len(row["common_feature_ids"])==1,"Unbound native Common history")
    copy=operations[row["copy_feature_ids"][0]];op=operations[row["common_feature_ids"][0]]
    identity_copy(copy,source,scratch);common_operation(op,scratch,tool)
    need(copy["feature_id"]<op["feature_id"],"Common precedes its native copy")
    need(row["native_query_errors"]==[],"Native Common query/replay errors")


def literal_empty(row):
    need(row["native_topology_counts"]=={"faces":0,"edges":0},"Nonzero native Common topology")
    need(row["raw_native_topology"]=={"body_id":row["scratch_copy_body_id"],"faces":[],"edges":[]},
        "Literal empty Common missing; pair overlap volume is not a containment certificate")


def box(model,body,origin,size):
    extrudes=[e for e in model["extrudes"]if body in e["new_body_ids"]]
    need(len(extrudes)==1,"Relief must have one native box extrusion")
    e=extrudes[0]
    need(e["operation"]=="new_body"and e["extent"]["type"]=="distance"and abs(e["extent"]["distance"]-size[2])<1e-6
        and e["profile_indices"]==[0]and e["flip"]is False and e["taper_angle_deg"]==0,"Relief extrusion changed")
    s=next(s for s in model["sketches"]if s["name"]==e["sketch_name"])
    need(s["plane"]=={"type":"origin_plane","plane":"xy"},"Relief plane changed")
    points=[p["position"]for _,p in s["snapshot"]["entities"]if p["type"]=="point"]
    wanted=[[0,0],[size[0],0],[size[0],size[1]],[0,size[1]]]
    need(len(points)==4 and all(any(close([p["x"],p["y"]],q)for p in points)for q in wanted),"Actual native relief rectangle changed")
    moves=[f for f in model["body_features"]if f["type"]=="move_copy"and f["body_ids"]==[body]and f["copy"]is False]
    need(len(moves)==1 and moves[0]["copy"]is False and close([moves[0]["translation"][k]for k in "xyz"],origin)
        and close(moves[0]["rotation"],[0,0,0,1]),"Actual native relief placement changed")


def hardware_specs():
    specs=[]
    for x in [-19,19]:
        for y in [57.5,92.5]:
            specs.append(("OD12 upperwasher maxthickness",137,[[x-6,y-6,54.5],[x+6,y+6,55.6]]))
            r=7/math.sqrt(3)
            specs.append(("MaximumAF7 M4nyloc acrosswasher tolerance",137,[[x-r,y-3.5,55.4],[x+r,y+3.5,60.6]]))
            for target in [137,96]:specs.append(("D4.4 throughpassage",target,[[x-2.2,y-2.2,39],[x+2.2,y+2.2,70]]))
    for sy in [-1,1]:
        for x in [-19,19]:
            for row in [57.5,92.5]:
                y=sy*row;specs.append(("OD12 underframewasher maxthickness",96,[[x-6,y-6,42.4],[x+6,y+6,43.5]]))
    for i in range(3):
        angle=(i+.5)*2*math.pi/3;x,z=9.25*math.cos(angle),123-9.25*math.sin(angle)
        specs.append(("OriginalM3 tiehead and driver space",137,[[x-3.1,29.9,z-3.1],[x+3.1,59,z+3.1]]))
    return specs


def _validate_bundle(bundle):
    c,f=bundle["common"],bundle["final"]
    base,witness,final=bundle["donor_model"],bundle["witness_model"],bundle["final_model"]
    need(c["inputs"]["candidate"]["sha256"]==f["inputs"]["native_donor"]["sha256"]==DONOR_SHA,"Wrong monotonic source")
    need(f["native_project"]["sha256"]==FINAL_SHA,"Wrong accepted final2 source")
    need(c["native_witness_project"]["sha256"]==WITNESS_SHA,"Wrong native Common witness source")
    need(c["run_complete"]is True and f["run_complete"]is True,"Incomplete native certificate")
    for record in [c,f]:
        need(record["physical_fit_qualified"]is False and record["strength_qualified"]is False,"Native fit proof promoted to physical/strength rating")
    need(f["FEA_performed"]is False,"Unexpected strength-analysis claim")
    need(f["parts"]==PARTS,"Physical-part roster changed")
    prefix(base,witness,True);prefix(base,final,False)
    need(len(base["views"])==17 and len(final["views"])==19,"Native view count changed")
    need(len(final["document"]["history"]["features"])==956,"Native final2 feature count changed")
    operations={x["feature_id"]:x for x in witness["body_features"]}
    p=c["positive_control"]
    need(c["positive_control_passed"]is True,"Missing contained positive control")
    need(p["target_body_id"]==137,"Wrong positive control material")
    common_row(p,operations,p["witness_body_id"],137)
    need(p["native_topology_counts"]=={"faces":6,"edges":12}and p["raw_native_topology"]=={"body_id":p["scratch_copy_body_id"],"faces":"NONEMPTY","edges":"NONEMPTY"},"Contained positive control is not nonempty native Common")
    need(p["expected_bbox_mm"]==[[-24,55.5,51],[-23,56.5,52]],"Positive material control placement changed")
    box(witness,p["witness_body_id"],[-24,55.5,51],[1,1,1])
    for actual,expected in zip(p["actual_native_bbox_mm"],p["expected_bbox_mm"]):need(close(actual,expected,.002),"Positive control actual bbox differs")
    m=p["nonempty_common_native_metrics"]
    need(close(m["bbox_min"],[-24,55.5,51],.002)and close(m["bbox_max"],[-23,56.5,52],.002)and m["triangle_count"]==12,"Contained Common material disappeared")
    hardware=c["hardware_voids"]
    need(len(hardware)==27 and c["hardware_voids_common_passed"]is True,"Incomplete hardware Common coverage")
    roles=Counter(r["role"]for r in hardware)
    need(roles==Counter({"OD12 upperwasher maxthickness":4,"MaximumAF7 M4nyloc acrosswasher tolerance":4,
        "D4.4 throughpassage":8,"OD12 underframewasher maxthickness":8,"OriginalM3 tiehead and driver space":3}),"Hardware role coverage changed")
    seen=set();specs=hardware_specs()
    for row in hardware:
        key=(row["witness_body_id"],row["target_body_id"]);need(key not in seen,"Duplicate hardware certificate");seen.add(key)
        need(row["target_body_id"]in[137,96],"Wrong printed hardware target")
        common_row(row,operations,*key);literal_empty(row)
        matches=[i for i,(role,target,bounds)in enumerate(specs)if role==row["role"]and target==row["target_body_id"]
            and all(close(a,b)for a,b in zip(row["expected_bbox_mm"],bounds))]
        need(len(matches)==1,"Hardware envelope axes/dimensions/target differ from approved scope")
        specs.pop(matches[0])
        need(row["empty_common_verified"]is True and row["bbox_verified"]is True,"Unverified hardware witness")
        for actual,expected in zip(row["actual_native_bbox_mm"],row["expected_bbox_mm"]):need(close(actual,expected,.002),"Misplaced hardware witness")
    cuts=f["native_cuts"];need(len(cuts)==4,"Expected four local relief cuts")
    suffix=final["body_features"][len(base["body_features"]):]
    need(suffix==f["native_operation_suffix"]and len(suffix)==8,"Final2 source edits differ from actual saved history")
    tool_ids=[]
    for row,(origin,size)in zip(cuts,CUTS):
        tool=row["tool_body_id"];tool_ids.append(tool)
        need(row["target_body_id"]==137 and row["operation"]=="cut"and row["keep_tools"]is False,"Non-subtractive relief")
        need(close(row["origin_mm"],origin)and close(row["size_mm"],size),"Approved relief bounds changed")
        box(final,tool,origin,size)
        op=next(x for x in suffix if x["feature_id"]==row["cut_feature_ids"][0])
        need(op["type"]=="combine"and op["target_body_id"]==137 and op["tool_body_ids"]==[tool]
            and op["operation"]=="cut"and op["keep_tools"]is False,"Actual native relief is not the claimed subtraction")
    need(len(set(tool_ids))==4,"Relief tool reused")
    transfer=f["monotonic_hardware_transfer"]
    need(transfer["all27_empty_Common_results_transfer"]is True and transfer["subtracted_body_id"]==137
        and transfer["unchanged_frame_body_id"]==96,"Hardware transfer scope differs")
    rows=f["module_common_pairs"]
    ids=set(PARTS.values())|{96}
    wanted={tuple(sorted((a,b)))for a in[137,96,1,71]for b in ids if a!=b}
    need(len(rows)==30 and {tuple(r["source_body_ids"])for r in rows}==wanted,"Modified-module Common coverage differs")
    ops=f["module_common_native_operation_suffix"];need(len(ops)==60,"Unbound module scratch operations")
    by={x["feature_id"]:x for x in ops};used=set();scratches=set()
    for row in rows:
        first,second=row["source_body_ids"]
        common_row(row,by,first,second);literal_empty(row)
        need(row["scratch_copy_body_id"]not in scratches,"Module scratch copy reused");scratches.add(row["scratch_copy_body_id"])
        used.update(row["copy_feature_ids"]+row["common_feature_ids"])
    need(used==set(by)and len(by)==60,"Unaccounted module geometry operation")
    need(f["module_common_source_prefix_preserved"]is True,"Module source prefix unverified")
    return {"artifact_consistency":"PASS","hardware_Common_count":27,"module_Common_count":30,
        "positive_containment_control":"nonempty native Common","physical_fit_qualified":False,"strength_qualified":False,
        "strength_gate":"HOLD: notch stress concentrations, journal cantilever, printed material, creep and impact are unqualified."}


def validate_bundle(bundle):
    try:return _validate_bundle(bundle)
    except (KeyError,IndexError,TypeError,ValueError,StopIteration)as error:
        raise ProofError("Malformed native certificate: "+str(error))from error


def main():print(json.dumps(validate_bundle(load_bundle())))


if __name__=="__main__":main()
