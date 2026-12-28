"""Containment-safe native Common proof for21 fixed wheel-nut envelopes.

Reuse three complete cell1 sweeps by exact native60degree copies. Preserve
the source and bounded geometry/history receipts; never save a witness project.
"""
import argparse
import base64
import hashlib
import json
import math
from pathlib import Path
import zipfile
import zlib

from verify_wheel_nut_entry import (ROOT, TABLES, radial_sweep, hex_prism,
    NativeCadClient, PrototypeAuthor, sha)
from validate_frame_adjustment import geometry_record


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def read_controls(path, expected):
    data = json.loads(path.read_text())
    if data.get("run_complete") is not True:
        raise ValueError("Wait for completed immutable Common control receipt")
    p = data["positive_control"]
    if data["inputs"]["candidate"]["sha256"] != expected or data.get("positive_control_passed") is not True:
        raise ValueError("Common contained-positive control not passed/source-bound")
    if p["native_topology_counts"] != {"faces": 6, "edges": 12} or p["native_query_errors"]:
        raise ValueError("Actual contained-positive Common failed")
    if p["operation"] != "intersect" or p["keep_tools"] is not True or not p["bbox_verified"]:
        raise ValueError("Wrong positive control operation/placement")
    if p["expected_bbox_mm"] != [[-24, 55.5, 51], [-23, 56.5, 52]]:
        raise ValueError("Unexpected material positive control")
    for key, exp in zip(("bbox_min", "bbox_max"), p["expected_bbox_mm"]):
        if any(abs(v-w) > .002 for v,w in zip(p["nonempty_common_native_metrics"][key], exp)):
            raise ValueError("Contained cube was not preserved by native Common")
    negatives = [r for r in data["hardware_voids"] if r["native_topology_counts"] == {"faces": 0, "edges": 0}
                 and r["raw_native_topology"]["faces"] == [] and r["raw_native_topology"]["edges"] == []
                 and r["native_query_errors"] == [] and r["bbox_verified"]]
    if not negatives:
        raise ValueError("No actual empty Common control yet")
    result = {"upstream_report_path": path.relative_to(ROOT).as_posix(),
        "upstream_completed_report_sha256": sha(path),
        "upstream_candidate": data["inputs"]["candidate"], "upstream_checker": data["inputs"]["checker"],
        "contained_positive_control": p, "empty_negative_control": negatives[0],
        "note": "The completed upstream report and these exact control objects are bound; this proof uses the contained-positive and literal-empty negative oracle controls."}
    result["retained_control_objects_sha256"] = digest(result)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--controls", type=Path, required=True)
    parser.add_argument("--record", type=Path, required=True)
    args = parser.parse_args()
    source, output = args.source.resolve(), args.record.resolve()
    if output.exists() or not output.is_relative_to(ROOT/"design/wheel-mount-review-2026-10-18") or sha(source) != args.sha256:
        raise ValueError("Existing output, wrong scope or source changed")
    controls = read_controls(args.controls.resolve(), args.sha256)
    with zipfile.ZipFile(source) as z:
        text = z.read("model.json").decode()
    original = json.loads(text)
    history = original["document"]["history"]["features"]
    if original["document"]["history"]["rollback_index"] != len(history):
        raise ValueError("Rolled-back source")
    component = original["assembly"]["component_structure"]
    targets = {}
    for body in (1, 71):
        defs = [d for d in component["definitions"] if body in d["body_ids"]]
        if len(defs) != 1:
            raise ValueError("Target definition is not unique")
        occs = [o for o in component["occurrences"] if o["component_id"] == defs[0]["id"]]
        if len(occs) != 1 or occs[0].get("parent_occurrence_id") is not None:
            raise ValueError("Target occurrence is not unique/unnested")
        for pose in (defs[0]["local_coordinate_system"], occs[0]["local_pose"]):
            if pose != {"translation": [0,0,0], "rotation": [0,0,0,1]}:
                raise ValueError("Native Common requires target identity worldpose")
        targets[str(body)] = {"definition": defs[0], "occurrence": occs[0]}
    record = {"schema": "roller300.continuous-nut-common.v1", "owner": "Roller-300", "run_complete": False,
        "source": source.relative_to(ROOT).as_posix(), "source_sha256": args.sha256,
        "helper": Path(__file__).relative_to(ROOT).as_posix(), "helper_sha256": sha(Path(__file__)),
        "shared_helpers": [{"path": "tools/"+n, "sha256": sha(ROOT/"tools"/n)} for n in
            ("verify_wheel_nut_entry.py", "inspect_wheel_nut_envelopes.py", "native_cad_client.py", "validate_frame_adjustment.py")],
        "Common_controls": controls, "source_target_component_poses": targets,
        "source_geometry_table_lengths": {k: len(original[k]) for k in TABLES},
        "source_geometry_table_canonical_digests": {k: digest(original[k]) for k in TABLES},
        "source_history_count": len(history), "source_history_canonical_digest": digest(history),
        "transfer_contract": "A later candidate may reuse this target-only proof only with exact source geometry/history prefixes, unchanged1/71definition/occurrence poses and exclusively appended stator137/new-tool cuts. No transfer by name or boundingbox alone.",
        "method": "Whole continuous AF5.5xheight2.4 envelopes; literal empty native Common faces AND edges. Boundary-query volume is not used as the emptiness oracle.",
        "template_method": "Three cell1 path envelopes copied natively by60degree increments aboutY/(0,0,123); regularhex60degree symmetry preserves global orientation. One seated cap nut copied by120degrees. All21 actual boundingextrema checked independently.",
        "path": {"A": "centerR110, nut advancesY100..102.4 to137.1..139.5; prismY100..139.5",
                 "B": "centerR110→115 atY137.1..139.5; exact hex-plus-line-segment Minkowski hull",
                 "C": "centerR115, nut advancesY137.1..139.5 to141.1..143.5; prismY137.1..143.5"},
        "record_budget_bytes": 512*1024, "scratch_project_saved": False, "source_saved": False,
        "GUI_touched": False, "physical_fit_qualified": False, "strength_qualified": False, "release": "HOLD", "rows": []}
    def save():
        raw = (json.dumps(record, indent=2)+"\n").encode()
        if len(raw) > record["record_budget_bytes"]:
            raise ValueError("Compact Common ledger exceeds512KiB")
        current = sum(p.stat().st_size for p in output.parent.rglob("*") if p.is_file() and p != output)
        if current+len(raw) > 32*1024*1024:
            raise ValueError("32MiB aggregate budget exceeded")
        output.write_bytes(raw)
    save()
    with NativeCadClient(timeout_seconds=180) as c:
        record["owned_native_process_id"] = c._process.pid
        record["native_executable_sha256"] = sha(Path(c._process.args[0]))
        loaded = c.call("cad_load_project_model", {"model_json": text})
        if loaded["scene"]["errors"]:
            raise ValueError("Source replay failed")
        a = PrototypeAuthor(c)
        a.ids = {b["id"] for b in a.bodies()}
        source_ids = set(a.ids)
        bases = {"A": hex_prism(a, "COMMON pathA template", 5.5, 100, 139.5, 110, 123),
                 "B": radial_sweep(a, "COMMON pathB template", 0),
                 "C": hex_prism(a, "COMMON pathC template", 5.5, 137.1, 143.5, 115, 123)}
        def common(witness, target, role, index, leg, radii, angle, y_range):
            boxes = {b["id"]: b for b in a.bodies()}
            xs = [r*math.cos(angle)+5.5/math.sqrt(3)*math.cos(j*math.pi/3) for r in radii for j in range(6)]
            zs = [123-r*math.sin(angle)+5.5/math.sqrt(3)*math.sin(j*math.pi/3) for r in radii for j in range(6)]
            expected = [[min(xs), y_range[0], min(zs)], [max(xs), y_range[1], max(zs)]]
            for key, values in zip(("bbox_min", "bbox_max"), expected):
                if any(abs(v-w) > .002 for v,w in zip(boxes[witness][key], values)):
                    raise ValueError("Native copied envelope differs from independent path hull")
            c.call("solid_move_copy", {"body_ids": [witness], "translation": {"x":0,"y":0,"z":0},
                   "rotation": [0,0,0,1], "pivot": {"x":0,"y":0,"z":123}, "copy": True})
            scratch = a.added()
            result = c.call("solid_combine", {"target_body_id": scratch, "tool_body_ids": [target],
                            "operation": "intersect", "keep_tools": True})
            geom = geometry_record(result, scratch)
            if geom is None or result["scene"]["errors"]:
                raise ValueError("Missing/failed actual Common topology")
            counts = {"faces": len(geom["faces"]), "edges": len(geom["edges"])}
            row = {"role": role, "cell": index+1, "leg": leg, "witness_body_id": witness,
                "target_body_id": target, "expected_bbox_mm": expected, "actual_native_metrics": boxes[witness],
                "scratch_identity_copy_body_id": scratch, "operation": "intersect", "keep_tools": True,
                "native_topology_counts": counts, "raw_native_topology": {"body_id": scratch,
                    "faces": geom["faces"], "edges": geom["edges"]}, "native_errors": result["scene"]["errors"],
                "literal_empty_Common": geom["faces"] == [] and geom["edges"] == []}
            record["rows"].append(row)
            save()
            print(json.dumps({"role": role, "cell": index+1, "leg": leg, "counts": counts}), flush=True)
            if not row["literal_empty_Common"]:
                raise ValueError("Nonempty actual nut/path Common; retained finding")
        for i in range(6):
            angle = i*math.pi/3
            if i == 0:
                witnesses = bases
            else:
                before = {b["id"] for b in a.bodies()}
                c.call("solid_move_copy", {"body_ids": list(bases.values()), "translation": {"x":0,"y":0,"z":0},
                       "rotation": [0,math.sin(angle/2),0,math.cos(angle/2)], "pivot": {"x":0,"y":0,"z":123}, "copy": True})
                now = {b["id"]: b for b in a.bodies()}
                copied = [b for n,b in now.items() if n not in before]
                if len(copied) != 3:
                    raise ValueError("Expected three actual native sweep copies")
                witnesses = {}
                for leg, height in (("A",39.5),("B",2.4),("C",6.4)):
                    match = [b for b in copied if abs(b["bbox_max"][1]-b["bbox_min"][1]-height)<.002]
                    if len(match) != 1:
                        raise ValueError("Copied sweep identification ambiguous")
                    witnesses[leg] = match[0]["id"]
                a.ids = set(now)
            for leg in ("A","B","C"):
                radii = (110,115) if leg=="B" else ((110,110) if leg=="A" else (115,115))
                y_range = (100,139.5) if leg=="A" else ((137.1,139.5) if leg=="B" else (137.1,143.5))
                common(witnesses[leg], 1, "flange-entry", i, leg, radii, angle, y_range)
        theta = math.pi/3
        capbase = hex_prism(a, "COMMON cap71 template", 5.5, 145.3, 147.7, 9.25*math.cos(theta), 123-9.25*math.sin(theta))
        for i in range(3):
            if i == 0:
                witness = capbase
            else:
                angle = i*2*math.pi/3
                c.call("solid_move_copy", {"body_ids":[capbase],"translation":{"x":0,"y":0,"z":0},
                       "rotation":[0,math.sin(angle/2),0,math.cos(angle/2)],"pivot":{"x":0,"y":0,"z":123},"copy":True})
                witness = a.added()
            common(witness,71,"fixed-cap-seated-nut",i,"loaded",(9.25,9.25),theta+i*2*math.pi/3,(145.3,147.7))
        model = json.loads(c.call("cad_project_model", {})["value"])
        record["source_geometry_prefix_preserved"] = all(model[k][:len(original[k])]==original[k] for k in TABLES)
        record["source_history_prefix_preserved"] = model["document"]["history"]["features"][:len(history)]==history
        geometry_suffix = {k:model[k][len(original[k]):] for k in TABLES if len(model[k])>len(original[k])}
        history_suffix = model["document"]["history"]["features"][len(history):]
        additions = model["body_features"][len(original["body_features"]):]
        for row in record["rows"]:
            scratch = row["scratch_identity_copy_body_id"]
            commons = [f for f in additions if f.get("target_body_id")==scratch and f.get("operation")=="intersect"]
            copies = [f for f in additions if f.get("type")=="move_copy" and f.get("copy") is True and f.get("result_body_ids")==[scratch]]
            if (len(commons)!=1 or len(copies)!=1 or commons[0]["tool_body_ids"]!=[row["target_body_id"]]
                or commons[0]["keep_tools"] is not True or copies[0]["body_ids"]!=[row["witness_body_id"]]
                or copies[0]["rotation"]!=[0,0,0,1] or copies[0]["translation"]!={"x":0,"y":0,"z":0}):
                raise ValueError("Actual native Common/copy history does not match query receipt")
            row["actual_native_Common_feature"] = commons[0]
            row["actual_native_identity_copy_feature"] = copies[0]
        ledger = json.dumps({"geometry_suffix":geometry_suffix,"history_suffix":history_suffix},sort_keys=True,separators=(",",":")).encode()
        packed = zlib.compress(ledger,9)
        if zlib.decompress(packed)!=ledger:
            raise ValueError("Native replay ledger lossless verification failed")
        record["native_replay_ledger"] = {"encoding":"zlib-base64","uncompressed_bytes":len(ledger),
            "uncompressed_sha256":hashlib.sha256(ledger).hexdigest(),"compressed_bytes":len(packed),
            "data_base64":base64.b64encode(packed).decode(),"decompression_byte_identity_verified":True,
            "purpose":"Exact native temporary geometry/history suffix; reconstruct with frozen source. No full scratch project saved."}
        record["temporary_geometry_table_counts"] = {k:len(v) for k,v in geometry_suffix.items()}
        record["temporary_history_feature_count"] = len(history_suffix)
        record["source_bodies_not_mutated"] = all(f.get("target_body_id") not in source_ids and not source_ids.intersection(f.get("body_ids",[])) for f in additions)
        final_component = model["assembly"]["component_structure"]
        record["source_components_unchanged"] = all({r["id"]:r for r in final_component[k]}.get(row["id"])==row for k in ("definitions","occurrences") for row in component[k])
        record["source_named_views_unchanged"] = model["views"]==original["views"]
        record["native_error_count"] = c.call("cad_compare_solids",{})["error_count"]
    record["source_bytes_unchanged"] = sha(source)==args.sha256
    record["shared_helpers_unchanged"] = all(sha(ROOT/b["path"])==b["sha256"] for b in record["shared_helpers"])
    checks = ("source_geometry_prefix_preserved","source_history_prefix_preserved","source_bodies_not_mutated","source_components_unchanged","source_named_views_unchanged","source_bytes_unchanged","shared_helpers_unchanged")
    if not all(record[k] for k in checks) or record["native_error_count"]:
        raise ValueError("Source preservation/native-error gate failed")
    record["all_21_literal_empty_Common"] = len(record["rows"])==21 and all(r["literal_empty_Common"] for r in record["rows"])
    record["run_complete"] = True
    save()
    print(json.dumps({"complete":True,"all_21_empty":record["all_21_literal_empty_Common"],"bytes":output.stat().st_size}),flush=True)


if __name__ == "__main__":
    main()
