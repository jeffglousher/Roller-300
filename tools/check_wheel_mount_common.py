"""Independent NM1 chassis screen with unconditional native Common closure.

Preserves the earlier boundary-only checker and all historical receipts. Works in
one owned installed headless CAD helper; no desktop or saved CAD is modified.
Native Common emptiness closes nominal containment before boundary distances are
used to certify a continuous input-translation interval. This is not load testing.
"""
from __future__ import annotations

import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode = True
from check_wheel_mount_chassis import (
    ROOT, STUDY, DONOR, DONOR_SHA, SOURCE_SHA, R2_SHA, ROSTER, GEOMETRY,
    MARGIN, TRAVEL, bind, sha, require, read_project, metrics, checked_query,
    frame_additions,
)
from native_cad_client import NativeCadClient, DEFAULT_EXECUTABLE
from check_battery_corridors import EXCLUSIONS, occurrences
from check_indoor_wheel_integration import REPLACED_SUFFIXES, coverage, set_pose
from validate_frame_adjustment import geometry_record

FROZEN_CHECKER_SHA = "114024b9aed2cbea598451d4cdc25616897f9b9e91f45c9b91e90f5088db47ae"
BUDGET = 1024 * 1024
IDENTITY = {"translation": {"x": 0, "y": 0, "z": 0},
            "rotation": [0, 0, 0, 1], "pivot": {"x": 0, "y": 0, "z": 123},
            "copy": True}


def topology_receipt(result, target):
    geometry = geometry_record(result, target)
    require(geometry is not None, "Native Common response lacks target BRep topology")
    require(isinstance(geometry["faces"], list) and isinstance(geometry["edges"], list),
            "Malformed native BRep topology")
    raw = {"body_id": target, "faces": geometry["faces"], "edges": geometry["edges"]}
    empty = not raw["faces"] and not raw["edges"]
    return {"native_topology_counts": {"faces": len(raw["faces"]), "edges": len(raw["edges"])},
            "empty_native_topology": empty,
            "raw_native_topology": raw if empty else None,
            "full_topology_sha256": hashlib.sha256(json.dumps(raw, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
            "nonempty_topology_policy": "Counts and full canonical-JSON topology hash retained; no partial topology represented as complete"}


def qualified(boundary, common):
    return (common["empty_native_topology"] is True
            and common["native_topology_counts"] == {"faces": 0, "edges": 0}
            and common["raw_native_topology"] == {"body_id": common["scratch_body_id"], "faces": [], "edges": []}
            and boundary["no_penetration_and_margin_pass"] is True)


def check_ledger(suffix, ledger):
    require(len(suffix) == 2 * len(ledger), "Unexpected native Common operation count")
    for index, row in enumerate(ledger):
        move, common = suffix[2*index:2*index+2]
        require(move["type"] == "move_copy" and move["body_ids"] == [row["source_body_id"]]
                and move["result_body_ids"] == [row["scratch_body_id"]], "Native copy source/result mismatch")
        require(all(move.get(key) == value for key, value in IDENTITY.items()), "Nonidentity scratch copy")
        require(common["type"] == "combine" and common["operation"] == "intersect"
                and common["target_body_id"] == row["scratch_body_id"]
                and common["tool_body_ids"] == [row["tool_body_id"]]
                and common["keep_tools"] is True, "Native Common scope/tool mismatch")
        row["actual_native_copy"] = move
        row["actual_native_common"] = common


def self_test():
    good_move = {"type": "move_copy", "body_ids": [1], "result_body_ids": [3], **IDENTITY}
    good_common = {"type": "combine", "operation": "intersect", "target_body_id": 3,
                   "tool_body_ids": [2], "keep_tools": True}
    good_row = {"source_body_id": 1, "scratch_body_id": 3, "tool_body_id": 2}
    import copy
    tests = [
        ("wrong_copy_source", lambda s, r: s[0].update(body_ids=[99])),
        ("translated_copy", lambda s, r: s[0].update(translation={"x": 1, "y": 0, "z": 0})),
        ("wrong_tool", lambda s, r: s[1].update(tool_body_ids=[99])),
        ("destructive_common", lambda s, r: s[1].update(keep_tools=False)),
        ("cut_instead_of_common", lambda s, r: s[1].update(operation="cut")),
        ("missing_operation", lambda s, r: s.pop()),
    ]
    for name, mutate in tests:
        suffix, rows = copy.deepcopy([good_move, good_common]), [copy.deepcopy(good_row)]
        mutate(suffix, rows)
        try:
            check_ledger(suffix, rows)
        except RuntimeError:
            continue
        raise AssertionError("Accepted mutation: " + name)
    base = {"scratch_body_id": 3, "empty_native_topology": True,
            "native_topology_counts": {"faces": 0, "edges": 0},
            "raw_native_topology": {"body_id": 3, "faces": [], "edges": []}}
    require(qualified({"no_penetration_and_margin_pass": True}, base), "Positive pure gate failed")
    for field, value in [("empty_native_topology", False),
                         ("native_topology_counts", {"faces": 1, "edges": 0}),
                         ("raw_native_topology", {"body_id": 4, "faces": [], "edges": []})]:
        changed = {**base, field: value}
        require(not qualified({"no_penetration_and_margin_pass": True}, changed), "False-green Common receipt: " + field)
    require(not qualified({"no_penetration_and_margin_pass": False}, base), "Boundary blocker hidden by empty Common")
    print(json.dumps({"pure_mutation_guards_passed": 10, "native_CAD_calls": 0}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mount-proof", type=Path)
    parser.add_argument("--expected-proof-sha256")
    parser.add_argument("--expected-step-sha256")
    parser.add_argument("--output", type=Path, default=STUDY/"native-NM1-chassis-Common-final2.json")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    require(args.mount_proof and args.expected_proof_sha256 and args.expected_step_sha256,
            "Live screen requires exact proof and STEP pins")
    require(sha(ROOT/"tools/check_wheel_mount_chassis.py") == FROZEN_CHECKER_SHA,
            "Historical checker changed; review imported guards")
    output, proof_path = args.output.resolve(), args.mount_proof.resolve()
    require(output.parent == STUDY and output.suffix == ".json" and not output.exists(), "Unsafe/existing output")
    require(sha(proof_path) == args.expected_proof_sha256, "Mount proof changed")
    proof = json.loads(proof_path.read_text(encoding="utf-8"))
    require(proof.get("run_complete") is True and proof.get("native_error_count") == 0
            and not proof.get("status", "").startswith("REJECTED"), "No completed native export handoff")
    source, params_path = ROOT/"Roller-300.nbcad", ROOT/"parameters.json"
    require(sha(source) == SOURCE_SHA and sha(DONOR) == DONOR_SHA, "Canonical/frozen roster changed")
    original, source_text = read_project(source)
    donor = json.loads(DONOR.read_text(encoding="utf-8"))
    require(sha(params_path) == donor["inputs"]["parameters"]["sha256"], "Canonical parameters changed")
    params = json.loads(params_path.read_text(encoding="utf-8"))["assembly_parts"]
    mount_path = ROOT/proof["native_project"]["path"]
    require(sha(mount_path) == proof["native_project"]["sha256"], "Saved candidate changed")
    mount, _ = read_project(mount_path)
    r2_path = ROOT/"design/indoor-wheel-2026-10-18/native/NIW4-organic-light-R2-prototype.limo"
    require(sha(r2_path) == R2_SHA, "R2 donor changed")
    r2, _ = read_project(r2_path)
    frame = frame_additions(mount, r2)
    require(len(frame["subtractive_operations"]) == 17, "Unexpected frame modification scope")
    archive_path = ROOT/proof["native_export_archive"]["path"]
    require(sha(archive_path) == proof["native_export_archive"]["sha256"], "STEP export archive changed")
    exported = proof["exports"]["fixed-spindle"]
    require(exported["body_id"] == proof["parts"]["fixed-spindle"], "Wrong selected spindle export")
    with zipfile.ZipFile(archive_path) as archive:
        require(archive.testzip() is None, "Export ZIP CRC failed")
        step = archive.read(exported["STEP_member"])
    require(hashlib.sha256(step).hexdigest() == exported["STEP_sha256"] == args.expected_step_sha256,
            "Native STEP pin differs")
    replaced = {params[f"{side} {suffix}"] for side in ("L", "R") for suffix in REPLACED_SUFFIXES}
    exclusions = set(EXCLUSIONS) | replaced | {params["stationary frame"]}
    moving = set(params["input moving bodies L"] + params["input moving bodies R"])
    require(len(moving) == 28 and not moving.intersection(exclusions), "Input-travel scope changed")
    require(sorted(row["body_id"] for row in donor["retained_source_occurrences"]) == ROSTER,
            "Frozen retained39 roster changed")
    record = {"schema_version": 1, "revision": "NM1-final2", "run_complete": False,
        "status": "IN PROGRESS; no completed clearance claim", "owner": "Roller-300 /root/wheel_belt_review",
        "created_at_utc": datetime.now(timezone.utc).isoformat(), "output_budget_bytes": BUDGET,
        "method": "Fresh79 nominal boundary queries plus unconditional native Common on identity scratch copies; literal empty native faces and edges exclude contained material. Fresh56 input-travel records use boundary-distance Lipschitz intervals only after nominal Common closure.",
        "inputs": {"canonical": bind(source), "parameters": bind(params_path), "frozen39_donor": bind(DONOR),
            "mount_proof": bind(proof_path), "native_mount_source": bind(mount_path), "native_export_ZIP": bind(archive_path),
            "R2_native_donor": bind(r2_path), "authoring_program": bind(Path(__file__)),
            "frozen_boundary_checker": bind(ROOT/"tools/check_wheel_mount_chassis.py"),
            "native_client": bind(ROOT/"tools/native_cad_client.py"),
            "topology_extractor": bind(ROOT/"tools/validate_frame_adjustment.py"),
            "query_helper": bind(ROOT/"tools/check_battery_corridors.py"),
            "travel_helper": bind(ROOT/"tools/check_indoor_wheel_integration.py")},
        "native_STEP_member": {"member": exported["STEP_member"], "sha256": args.expected_step_sha256,
                               "bytes": len(step), "source_body_id": exported["body_id"]},
        "expected_retained_body_ids": ROSTER, "retained_input_body_ids": sorted(moving),
        "screened_travel_X_mm": TRAVEL, "canonical_parameter_travel_X_mm": params["input adjustment travel mm"],
        "clearance_margin_mm": MARGIN, "frame_new_material_screen": frame,
        "nominal_pairs": [], "input_travel_pairs": [], "native_common_ledger": [], "oracle_controls": [],
        "shared_GUI_touched": False, "saved_native_witness": False,
        "strength_qualified": False, "physical_fit_qualified": False, "physical_release": "HOLD",
        "not_qualified": ["Printed/received fits, material strength, creep and loaded alignment", "Whole-wheel rotation and flexible belt routing", "Cable/equipment, hand/tool and service paths", "Child-use and powered validation"]}

    def save():
        data = (json.dumps(record, indent=2, ensure_ascii=True)+"\n").encode()
        require(len(data) <= BUDGET, "Common receipt exceeds1MiB")
        current = sum(p.stat().st_size for p in STUDY.rglob("*") if p.is_file() and p != output)
        require(current + len(data) <= 32*1024*1024, "Shared32MiB study ceiling")
        output.write_bytes(data)

    save()
    try:
        with NativeCadClient(timeout_seconds=240) as client:
            record["native_executable"] = {"path": str(DEFAULT_EXECUTABLE), "sha256": sha(DEFAULT_EXECUTABLE)}
            print("Load pinned S31 for fresh boundary + unconditional Common closure", flush=True)
            loaded = client.call("cad_load_project_model", {"model_json": source_text})
            require(not loaded["scene"]["errors"] and len(loaded["document"]["features"]) == 2818,
                    "Canonical replay error")
            boxes = {b["id"]: b for b in metrics(client)}
            require(len(boxes) == 75 and len(original["views"]) == 40, "Canonical body/view count differs")
            baseline = occurrences(client, set(boxes))
            retained = [r for r in baseline if r["body_id"] not in exclusions]
            require(retained == donor["retained_source_occurrences"] and sorted(r["body_id"] for r in retained) == ROSTER,
                    "Independent identity-pose retained roster mismatch")
            record["retained_source_occurrences"] = retained
            record["fresh_retained_scene_bounds"] = [boxes[i] for i in ROSTER]
            gaps = [{"body_id": i, "fresh_scene_min_Z_mm": boxes[i]["bbox_min"][2],
                     "new_pad_max_Z_mm": 50, "scene_allowance_mm": .2,
                     "conservative_axial_gap_mm": boxes[i]["bbox_min"][2]-50-.2} for i in ROSTER]
            require(min(r["conservative_axial_gap_mm"] for r in gaps) >= MARGIN, "Frame-pad axial envelope fails")
            frame.update(fresh39_axial_gap_rows=gaps, minimum_conservative_gap_mm=min(r["conservative_axial_gap_mm"] for r in gaps),
                         scope="New eightD14 pads only; other frame edits subtract material. Explicit0.2mm scene-bound allowance. Preexisting frame contacts are outside this separation claim.")
            prior = set(boxes)
            client.call("solid_import_step", {"file_name": exported["STEP_member"],
                        "data_base64": base64.b64encode(step).decode("ascii")})
            imported = [b for b in metrics(client) if b["id"] not in prior]
            require(len(imported) == 1, "Expected one exact STEP spindle")
            left = imported[0]["id"]
            prior.add(left)
            client.call("solid_move_copy", {"body_ids": [left], **{**IDENTITY, "rotation": [0, 0, 1, 0]}})
            copied = [b for b in metrics(client) if b["id"] not in prior]
            require(len(copied) == 1, "Expected one180Z spindle copy")
            right = copied[0]["id"]
            boxes.update({b["id"]: b for b in metrics(client)})
            modules = {r["body_id"]: r for r in occurrences(client, {left, right})}
            record["actual_imports"] = {"left": modules[left], "right": modules[right],
                "left_scene_bounds": boxes[left], "right_scene_bounds": boxes[right]}
            before_common = json.loads(client.call("cad_project_model", {})["value"])
            bf_import = before_common["body_features"][len(original["body_features"]):]
            require(len(bf_import) == 2 and bf_import[0]["type"] == "import_step" and bf_import[1]["type"] == "move_copy",
                    "Unexpected import/mirror history")
            imp = dict(bf_import[0])
            fields = [k for k,v in imp.items() if isinstance(v,str) and len(v)>1024]
            require(len(fields) == 1 and base64.b64decode(imp.pop(fields[0]), validate=True) == step,
                    "Actual imported native payload differs")
            require(imp["body_id"] == left and bf_import[1]["body_ids"] == [left]
                    and bf_import[1]["result_body_ids"] == [right]
                    and all(bf_import[1].get(k) == v for k,v in {**IDENTITY, "rotation": [0,0,1,0]}.items()),
                    "Actual mirrored source differs")
            record["raw_native_import_receipt"] = {"import": imp, "payload_field": fields[0],
                "payload_sha256": hashlib.sha256(step).hexdigest(), "mirror": bf_import[1]}
            # Every Common works on its own native identity copy. Definition and
            # occurrence identity were checked by occurrences(); tools stay live.
            def common(first, second, label):
                ids = {b["id"] for b in metrics(client)}
                client.call("solid_move_copy", {"body_ids": [first], **IDENTITY})
                added = {b["id"] for b in metrics(client)} - ids
                require(len(added) == 1, "Expected one scratch copy")
                scratch = added.pop()
                result = client.call("solid_combine", {"target_body_id": scratch, "tool_body_ids": [second],
                                     "operation": "intersect", "keep_tools": True})
                row = {"label": label, "source_body_id": first, "scratch_body_id": scratch,
                       "tool_body_id": second, **topology_receipt(result, scratch)}
                compare = client.call("cad_compare_solids", {})
                require(compare["error_count"] == 0, "Native Common/replay error")
                result_metrics = [b for b in compare["bodies"] if b["id"] == scratch]
                require(len(result_metrics) == 1, "Common target missing from native scene metrics")
                row["native_result_metrics"] = result_metrics[0]
                if row["empty_native_topology"]:
                    require(result_metrics[0]["triangle_count"] == 0 and result_metrics[0]["vertex_count"] == 0,
                            "Literal empty BRep has a stale nonempty display mesh")
                record["native_common_ledger"].append(row)
                return row

            pairs = [("opposite", modules[left], modules[right])] + [
                (side, modules[body], obstacle) for side,body in (("left",left),("right",right)) for obstacle in retained]
            for index, (side, module, obstacle) in enumerate(pairs):
                boundary = checked_query(client, module, obstacle, boxes)
                closed = common(module["body_id"], obstacle["body_id"], f"{side}:{obstacle['body_id']}")
                row = {"side": side, "spindle_body_id": module["body_id"], "obstacle_body_id": obstacle["body_id"],
                       "boundary_native_query": boundary, "common_scratch_body_id": closed["scratch_body_id"],
                       "nominal_material_disjoint_and_margin_pass": qualified(boundary, closed)}
                record["nominal_pairs"].append(row)
                if side != "opposite" and obstacle["body_id"] in moving:
                    samples = [{"X_mm": 0, "native_pair": boundary["pair"]}]
                    cert = coverage(samples, TRAVEL)
                    if not cert["qualified"]:
                        try:
                            for x in TRAVEL:
                                set_pose(client, obstacle["occurrence_id"], x)
                                q = checked_query(client, module, obstacle, boxes, x)
                                samples.append({"X_mm": x, "native_pair": q["pair"],
                                                "spatial_witness_check": q["spatial_witness_check"]})
                        finally:
                            set_pose(client, obstacle["occurrence_id"], 0)
                        cert = coverage(samples, TRAVEL)
                    clean = all(s["native_pair"]["interfering"] is False and s["native_pair"]["overlap_volume_mm3"] == 0
                                and s["native_pair"]["minimum_clearance_mm"] >= MARGIN for s in samples)
                    # Empty nominal Common plus continuous positive boundary
                    # separation prevents crossing into containment. Explicit
                    # blocked samples cannot be hidden by other certificates.
                    cert["qualified"] = bool(cert["qualified"] and clean and row["nominal_material_disjoint_and_margin_pass"])
                    record["input_travel_pairs"].append({"side": side, "spindle_body_id": module["body_id"],
                        "input_body_id": obstacle["body_id"], "input_occurrence_id": obstacle["occurrence_id"],
                        "nominal_common_scratch_body_id": closed["scratch_body_id"], "samples": samples,
                        "continuous_translation_certificate": cert, "nominal_containment_closed": closed["empty_native_topology"],
                        "all_explicit_samples_clear": clean, "poses_restored": True})
                save()
                if index % 13 == 0:
                    print(f"Fresh nominal boundary/Common pairs completed: {index+1}/79", flush=True)

            # Same-process contained and disjoint positive/negative controls.
            # Explicit native primitives, far outside chassis, are not model edits.
            def box(name, origin, size):
                result = client.call("cad_interface", {"action": "execute", "group": "solid/primitives", "operation": "solid_box",
                    "arguments": {"name": name, "origin": origin, "size": size}})
                require(len(result["body_ids"]) == 1, "Control box did not create one body")
                return result["body_ids"][0]
            outer = box("NM1 Common positive outer10", [2000,2000,2000], [10,10,10])
            inner = box("NM1 Common positive inner1", [2004,2004,2004], [1,1,1])
            far = box("NM1 Common negative disjoint1", [2020,2004,2004], [1,1,1])
            # Box primitives are outside the2-op ledger prefix; isolate their
            # exact history span separately, then record the2 control Commons.
            controls_before = json.loads(client.call("cad_project_model", {})["value"])
            positive = common(inner, outer, "control:fully-contained")
            negative = common(far, outer, "control:disjoint")
            require(not positive["empty_native_topology"] and positive["native_topology_counts"] == {"faces": 6, "edges": 12},
                    "Fully-contained native Common positive control failed")
            require(negative["empty_native_topology"], "Disjoint native Common negative control failed")
            require(positive["native_result_metrics"]["bbox_min"] == [2004,2004,2004]
                    and positive["native_result_metrics"]["bbox_max"] == [2005,2005,2005],
                    "Contained Common did not retain actual1mm control cube at expected location")
            record["oracle_controls"] = [{"label": "fully-contained", "outer_origin": [2000,2000,2000],
                "outer_size": [10,10,10], "inner_origin": [2004,2004,2004], "inner_size": [1,1,1],
                "native_common_scratch_body_id": positive["scratch_body_id"], "expected_nonempty": True},
                {"label": "disjoint", "outer_origin": [2000,2000,2000], "outer_size": [10,10,10],
                 "inner_origin": [2020,2004,2004], "inner_size": [1,1,1],
                 "native_common_scratch_body_id": negative["scratch_body_id"], "expected_nonempty": False}]
            payload = client.call("cad_project_model", {})["value"]
            final = json.loads(payload)
            for key in GEOMETRY:
                require(final[key][:len(original[key])] == original[key], "Canonical geometry prefix mutated: " + key)
            require(final["views"] == original["views"]
                    and final["document"]["history"]["features"][:2818] == original["document"]["history"]["features"],
                    "Canonical views/history mutated")
            require(all(f["status"]["state"] == "ok" for f in final["document"]["history"]["features"]), "Native feature error")
            require(occurrences(client, {r["body_id"] for r in baseline}) == baseline, "Original occurrence poses changed")
            start = len(before_common["body_features"])
            nominal_suffix = final["body_features"][start:start+158]
            check_ledger(nominal_suffix, record["native_common_ledger"][:79])
            control_start = len(controls_before["body_features"])
            check_ledger(final["body_features"][control_start:], record["native_common_ledger"][79:])
            record["native_control_primitive_receipts"] = {
                "body_features": final["body_features"][start+158:control_start],
                "sketches": final["sketches"][len(original["sketches"]):],
                "extrudes": final["extrudes"][len(original["extrudes"]):],
                "datum_planes": final["datum_planes"][len(original["datum_planes"]):]}
            record["native_history_receipt"] = {"original_geometry_prefix_exact": True, "original_history_prefix_exact": True,
                "original_views_exact": True, "original_occurrences_restored_exactly": True,
                "new_history": final["document"]["history"]["features"][2818:], "final_error_count": 0,
                "returned_model_payload_sha256": hashlib.sha256(payload.encode()).hexdigest(), "saved_witness": False}
        require(len(record["nominal_pairs"]) == 79 and len(record["input_travel_pairs"]) == 56,
                "Incomplete79/56 independent coverage")
        require(all(sha(ROOT/v["path"]) == v["sha256"] for v in record["inputs"].values()), "Bound source changed during run")
        require(sha(DEFAULT_EXECUTABLE) == record["native_executable"]["sha256"], "Installed native executable changed")
        nominal = record["nominal_pairs"]
        record.update(run_complete=True, status="FRESH NATIVE BOUNDARY + COMMON SCREEN COMPLETE; physical/strength HOLD",
            nominal_pair_count=79, nominal_common_empty_pairs=sum(r["empty_native_topology"] for r in record["native_common_ledger"][:79]),
            nominal_material_disjoint_and_margin_pairs=sum(r["nominal_material_disjoint_and_margin_pass"] for r in nominal),
            continuously_qualified_input_travel_pairs=sum(r["continuous_translation_certificate"]["qualified"] for r in record["input_travel_pairs"]),
            native_boundary_query_count=79+sum(len(r["samples"])-1 for r in record["input_travel_pairs"]),
            native_common_query_count=len(record["native_common_ledger"]),
            minimum_nominal_boundary_clearance_mm=min(r["boundary_native_query"]["pair"]["minimum_clearance_mm"] for r in nominal),
            all_bound_source_hashes_unchanged=True)
        if record["nominal_material_disjoint_and_margin_pairs"] != 79 or record["continuously_qualified_input_travel_pairs"] != 56:
            record["status"] = "NATIVE CHASSIS/CONTAINMENT FINDINGS; fit/travel HOLD"
        save()
        print(json.dumps({k:record[k] for k in ("status", "nominal_common_empty_pairs", "nominal_material_disjoint_and_margin_pairs",
              "continuously_qualified_input_travel_pairs", "minimum_nominal_boundary_clearance_mm")}), flush=True)
    except BaseException as error:
        record.update(run_complete=False, status="FAILED/INCOMPLETE; no completed clearance certificate",
                      failure={"type": type(error).__name__, "message": str(error)})
        save()
        raise


if __name__ == "__main__":
    main()
