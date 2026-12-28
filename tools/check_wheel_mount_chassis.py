"""Screen the exact NM1 fixed spindle against the retained S31 chassis.

One owned installed native CAD helper replays immutable S31, imports the bound
native STEP and makes one native 180-degree copy. No desktop or saved model is
changed. Compact actual history receipts replace a redundant full S31 witness.
This is geometry evidence, never a strength or physical-service qualification.
"""
from __future__ import annotations

import argparse
import base64
import copy
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode = True
from native_cad_client import NativeCadClient, DEFAULT_EXECUTABLE
from check_battery_corridors import EXCLUSIONS, occurrences, query
from check_indoor_wheel_integration import REPLACED_SUFFIXES, coverage, set_pose


ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "design/wheel-mount-review-2026-10-18"
DONOR = ROOT / "design/indoor-wheel-2026-10-17/chassis-integration.json"
DONOR_SHA = "bd1a06adfb8e18dd9f56753f87b5cf430cd7cfd573e71e576f19505e1e7250b0"
SOURCE_SHA = "36d1d909325a91d280ef30f454e5e84f53d507e59b0661adcdc77852c77a1f36"
R2_SHA = "c20011493f53593442baf6e1f1297625723314ef2d7b7c03fa76b984d3af2319"
GEOMETRY = ("sketches", "extrudes", "revolves", "sweeps", "lofts", "ribs",
            "fillets", "chamfers", "holes", "datum_planes", "body_features")
ROSTER = [5, 10, 11, 12, 22, 27, 28, 29, 301, 309, 367, 368, 377, 378,
          381, 382, 437, 440, 445, 446, 447, 448, 449, 450, 451, 452, 453,
          454, 455, 456, 461, 505, 540, 541, 558, 575, 663, 664, 689]
MARGIN = 0.01
TRAVEL = [-2, 2]
REPORT_BUDGET = 1024 * 1024
STUDY_BUDGET = 32 * 1024 * 1024


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def bind(path):
    path = Path(path)
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path),
            "bytes": path.stat().st_size}


def read_project(path):
    with zipfile.ZipFile(path) as archive:
        require(archive.testzip() is None, "Native project CRC failure")
        text = archive.read("model.json").decode("utf-8")
    return json.loads(text), text


def write_record(path, record):
    payload = (json.dumps(record, indent=2, ensure_ascii=True)+"\n").encode()
    require(len(payload) <= REPORT_BUDGET, "Chassis report exceeds 1MiB")
    current = sum(p.stat().st_size for p in STUDY.rglob("*") if p.is_file() and p != path)
    require(current+len(payload) <= STUDY_BUDGET, "32MiB shared study ceiling")
    path.write_bytes(payload)


def metrics(client):
    result = client.call("cad_compare_solids", {})
    require(result["error_count"] == 0, "Native replay/body error")
    return result["bodies"]


def finite_number(value):
    return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value)


def checked_query(client, first, second, boxes, x_offset=0):
    result = query(client, first, second)
    pair = result["pair"]
    require(result["exact"] is True, "Expected exact native query")
    distance, overlap = pair["minimum_clearance_mm"], pair["overlap_volume_mm3"]
    require(finite_number(distance) and distance >= 0 and finite_number(overlap) and overlap >= 0,
            "Nonfinite/negative native distance or overlap")
    points = [pair["closest_point_a"], pair["closest_point_b"]]
    require(all(len(p) == 3 and all(finite_number(n) for n in p) for p in points),
            "Malformed native closest point")
    require(abs(math.dist(*points)-distance) <= 0.0001, "Closest-point distance mismatch")
    for suffix, point in zip(("a", "b"), points):
        body = pair["body_"+suffix]
        bounds = boxes[body]
        offset = x_offset if body == second["body_id"] else 0
        for axis in range(3):
            shift = offset if axis == 0 else 0
            require(bounds["bbox_min"][axis]+shift-0.2 <= point[axis] <= bounds["bbox_max"][axis]+shift+0.2,
                    "Native closest point outside translated actual scene bounds")
    result["no_penetration_and_margin_pass"] = bool(pair["interfering"] is False and overlap == 0 and distance >= MARGIN)
    result["spatial_witness_check"] = {"point_distance_tolerance_mm": 0.0001,
        "scene_bbox_allowance_mm": 0.2, "obstacle_translation_X_mm": x_offset,
        "points_inside_actual_translated_bounds": True}
    return result


def frame_additions(model, original, frame_id=96):
    """Derive the eight added pads from actual native circles/extrudes/moves.

    The rest of the frame suffix must be subtraction. Do not infer geometry
    from authored names or a report's boolean declaration.
    """
    for key in GEOMETRY:
        require(model[key][:len(original[key])] == original[key], "Donor prefix changed: "+key)
    history = model["document"]["history"]
    donor_history = original["document"]["history"]["features"]
    require(history["features"][:len(donor_history)] == donor_history,
            "Donor feature history/suppression flags changed")
    require(history["rollback_index"] == len(history["features"]),
            "Candidate rollback excludes appended frame operations")
    require(all(f["suppressed"] is False and f["status"]["state"] == "ok"
                for f in history["features"][len(donor_history):]),
            "Inactive/errored suffix geometry cannot support frame derivation")
    by_feature = {f["id"]: f for f in history["features"]}
    require(len(by_feature) == len(history["features"]), "Duplicate native history IDs")
    assembly = model["assembly"]["component_structure"]
    donor_assembly = original["assembly"]["component_structure"]
    frame_defs = [d for d in assembly["definitions"] if frame_id in d["body_ids"]]
    require(len(frame_defs) == 1 and frame_defs[0]["body_ids"] == [frame_id],
            "Ambiguous frame component definition")
    frame_occ = [o for o in assembly["occurrences"] if o["component_id"] == frame_defs[0]["id"]]
    donor_frame_defs = [d for d in donor_assembly["definitions"] if frame_id in d["body_ids"]]
    require(len(donor_frame_defs) == 1 and frame_defs == donor_frame_defs,
            "Donor frame definition changed")
    donor_frame_occ = [o for o in donor_assembly["occurrences"]
                       if o["component_id"] == donor_frame_defs[0]["id"]]
    require(frame_occ == donor_frame_occ, "Donor frame occurrence state changed")
    identity = {"translation": [0, 0, 0], "rotation": [0, 0, 0, 1]}
    require(len(frame_occ) == 1 and frame_occ[0].get("parent_occurrence_id") is None
            and frame_defs[0]["local_coordinate_system"] == identity
            and frame_occ[0]["local_pose"] == identity,
            "Frame pad bounds require a unique untransformed world occurrence")
    for key in GEOMETRY:
        if key not in ("sketches", "extrudes", "body_features"):
            require(model[key] == original[key], "Unreviewed native operation table: "+key)
    suffix = model["body_features"][len(original["body_features"]):]
    extrudes = {body: ext for ext in model["extrudes"] for body in ext.get("new_body_ids", [])}
    sketches = {s["name"]: s for s in model["sketches"]}
    wanted = {(x, y) for x in (-19, 19) for y in (-92.5, -57.5, 57.5, 92.5)}
    found, pads, cuts = set(), [], []
    for f in suffix:
        if f.get("type") == "move_copy" and frame_id in f.get("body_ids", []):
            raise RuntimeError("Frame moved/copied after source")
        if f.get("target_body_id") != frame_id:
            continue
        require(by_feature.get(f["feature_id"], {}).get("kind") == f["type"],
                "Frame operation is not bound to active native history")
        require(f["type"] == "combine" and f["operation"] in ("cut", "join"), "Unreviewed frame mutation")
        if f["operation"] == "cut":
            cuts.append(f)
            continue
        require(len(f["tool_body_ids"]) == 1 and f["keep_tools"] is False, "Unexpected frame join scope")
        tool = f["tool_body_ids"][0]
        ext = extrudes[tool]
        require(ext["operation"] == "new_body" and ext["profile_indices"] == [0]
                and ext["extent"] == {"type": "symmetric", "distance": 6.5}
                and ext["taper_angle_deg"] == 0 and ext["flip"] is False,
                "Frame pad extrusion differs")
        sketch = sketches[ext["sketch_name"]]
        require(by_feature.get(ext["feature_id"], {}).get("kind") == "extrude"
                and by_feature.get(sketch["feature_id"], {}).get("kind") == "sketch",
                "Frame pad sketch/extrusion is not bound to active native history")
        require(sketch["plane"] == {"type": "origin_plane", "plane": "xy"}, "Frame pad plane differs")
        curves = [e for _, e in sketch["snapshot"]["entities"] if e["type"] != "point"]
        require(len(curves) == 1 and curves[0]["type"] == "circle" and curves[0]["radius"] == 7,
                "Frame pad is not the exact D14 circle")
        center = (curves[0]["center"]["x"], curves[0]["center"]["y"])
        require(center in wanted and center not in found, "Wrong/duplicate frame pad center")
        mutations = [v for v in suffix if ext["feature_id"] < v["feature_id"] < f["feature_id"]
                     and (tool in v.get("body_ids", []) or v.get("target_body_id") == tool)]
        require(len(mutations) == 1, "Frame pad has unexpected pre-join mutations")
        move = mutations[0]
        require(by_feature.get(move["feature_id"], {}).get("kind") == "move_copy",
                "Frame pad move is not bound to active native history")
        require(move["type"] == "move_copy" and move["copy"] is False and move["body_ids"] == [tool]
                and move["translation"] == {"x": 0, "y": 0, "z": 46.75}
                and move["rotation"] == [0, 0, 0, 1], "Frame pad placement differs")
        found.add(center)
        pads.append({"center_XY_mm": list(center), "diameter_mm": 14, "Z_interval_mm": [43.5, 50],
                     "circle": curves[0], "extrude": ext, "move": move, "join": f})
    require(found == wanted and len(cuts) >= 9,
            "Expected eight pads and the baseline subtractive frame operations")
    require(not any(frame_id in ext.get("target_body_ids", []) for ext in model["extrudes"][len(original["extrudes"]):]),
            "Unexpected directly targeted frame extrusion")
    return {"frame_body_id": frame_id, "actual_additive_pad_count": len(pads), "pads": pads,
            "subtractive_operations": cuts, "new_material_maximum_Z_mm": 50,
            "source_geometry_prefix_preserved_exactly": True,
            "source_history_prefix_and_frame_assembly_preserved_exactly": True,
            "all_suffix_history_active_and_rollback_at_end": True,
            "actual_frame_definition": frame_defs[0], "actual_frame_occurrence": frame_occ[0]}


def self_test_frame_derivation(candidate_path):
    """Reject real-evidence mutations without loading CAD or changing a model."""
    model, _ = read_project(candidate_path)
    donor, _ = read_project(ROOT/"design/indoor-wheel-2026-10-18/native/NIW4-organic-light-R2-prototype.limo")
    receipt = frame_additions(model, donor)
    tests = ["wrong_radius", "missing_pad_join", "wrong_pad_move", "frame_move",
             "donor_suppression", "frame_pose", "early_rollback",
             "suffix_suppression", "unbound_pad_history"]
    for name in tests:
        bad = copy.deepcopy(model)
        pad = receipt["pads"][0]
        if name == "wrong_radius":
            sketch = next(s for s in bad["sketches"] if s["name"] == pad["extrude"]["sketch_name"])
            next(e for _, e in sketch["snapshot"]["entities"] if e["type"] == "circle")["radius"] = 6
        elif name in ("missing_pad_join", "wrong_pad_move"):
            role = "join" if name == "missing_pad_join" else "move"
            feature = next(f for f in bad["body_features"] if f["feature_id"] == pad[role]["feature_id"])
            if role == "join":
                feature["operation"] = "cut"
            else:
                feature["translation"]["z"] = 60
        elif name == "frame_move":
            bad["body_features"].append({"type":"move_copy", "feature_id":9999, "body_ids":[96]})
        elif name == "donor_suppression":
            next(f for f in bad["document"]["history"]["features"] if f["id"] == 408)["suppressed"] = True
        elif name == "frame_pose":
            structure = bad["assembly"]["component_structure"]
            component = next(d["id"] for d in structure["definitions"] if 96 in d["body_ids"])
            next(o for o in structure["occurrences"] if o["component_id"] == component)["local_pose"]["translation"][2] = 100
        elif name == "early_rollback":
            bad["document"]["history"]["rollback_index"] -= 1
        elif name == "suffix_suppression":
            bad["document"]["history"]["features"][-1]["suppressed"] = True
        else:
            history = bad["document"]["history"]
            history["features"] = [f for f in history["features"] if f["id"] != pad["extrude"]["feature_id"]]
            history["rollback_index"] -= 1
        try:
            frame_additions(bad, donor)
        except RuntimeError:
            continue
        raise RuntimeError("Frame derivation false-green: "+name)
    return {"candidate":bind(candidate_path), "checker":bind(Path(__file__)),
            "actual_frame_pad_count":len(receipt["pads"]),
            "actual_frame_cut_count":len(receipt["subtractive_operations"]),
            "tamper_rejections":tests, "native_CAD_or_live_chassis_checks_run":False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test-frame", type=Path,
                        help="Run nine in-memory frame-proof mutations only; no native CAD process")
    parser.add_argument("--mount-proof", type=Path, default=STUDY/"native-NM1-mount.json")
    parser.add_argument("--expected-proof-sha256")
    parser.add_argument("--expected-step-sha256")
    parser.add_argument("--output", type=Path, default=STUDY/"native-NM1-chassis.json")
    args = parser.parse_args()
    if args.self_test_frame:
        print(json.dumps(self_test_frame_derivation(args.self_test_frame.resolve())), flush=True)
        return
    require(args.expected_proof_sha256 and args.expected_step_sha256,
            "Live screen requires --expected-proof-sha256 and --expected-step-sha256")
    proof_path, output = args.mount_proof.resolve(), args.output.resolve()
    require(output.parent == STUDY and output.suffix == ".json" and not output.exists(), "Unsafe/existing evidence destination")
    require(sha(proof_path) == args.expected_proof_sha256, "Mount proof changed")
    proof = json.loads(proof_path.read_text(encoding="utf-8"))
    require(proof.get("run_complete") is True
            and not proof.get("status", "").startswith("REJECTED")
            and proof.get("native_error_count") == 0
            and "native_project" in proof and "native_export_archive" in proof,
            "No accepted native mount source: rejected/incomplete geometry cannot enter the live screen")
    source = ROOT/"Roller-300.nbcad"
    require(sha(source) == SOURCE_SHA and sha(DONOR) == DONOR_SHA, "Canonical/frozen39 donor changed")
    params_path = ROOT/"parameters.json"
    params = json.loads(params_path.read_text(encoding="utf-8"))
    donor = json.loads(DONOR.read_text(encoding="utf-8"))
    require(sha(params_path) == donor["inputs"]["parameters"]["sha256"], "Source parameters differ")
    original, source_text = read_project(source)
    mount_path = ROOT/proof["native_project"]["path"]
    require(sha(mount_path) == proof["native_project"]["sha256"], "NM1 saved native source changed")
    mount, _ = read_project(mount_path)
    r2_path = ROOT/"design/indoor-wheel-2026-10-18/native/NIW4-organic-light-R2-prototype.limo"
    require(sha(r2_path) == R2_SHA, "Mount donor is not final NIW4 light R2")
    r2, _ = read_project(r2_path)
    frame = frame_additions(mount, r2)
    require(len(frame["subtractive_operations"]) == 17,
            "Final NM1 requires the baseline nine cuts plus eight washer-pad flattening cuts")
    archive_path = ROOT/proof["native_export_archive"]["path"]
    require(sha(archive_path) == proof["native_export_archive"]["sha256"], "Native export ZIP changed")
    exported = proof["exports"]["fixed-spindle"]
    require(exported["body_id"] == proof["parts"]["fixed-spindle"],
            "Exported spindle body differs from selected final source part")
    with zipfile.ZipFile(archive_path) as archive:
        require(archive.testzip() is None, "Export ZIP CRC failure")
        step = archive.read(exported["STEP_member"])
    step_sha = hashlib.sha256(step).hexdigest()
    require(step_sha == exported["STEP_sha256"] == args.expected_step_sha256, "Native spindle STEP changed")
    require(sorted(r["body_id"] for r in donor["retained_source_occurrences"]) == ROSTER, "Frozen retained39 roster changed")
    parts = params["assembly_parts"]
    replaced = {parts[f"{side} {suffix}"] for side in ("L", "R") for suffix in REPLACED_SUFFIXES}
    exclusions = set(EXCLUSIONS) | replaced | {parts["stationary frame"]}
    moving = set(parts["input moving bodies L"]+parts["input moving bodies R"])
    require(len(moving) == 28 and not moving.intersection(exclusions), "Input scope changed")
    record = {"schema_version": 1, "revision": "NM1", "run_complete": False,
        "status": "IN PROGRESS; no completed clearance claim", "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "owner": "Roller-300 /root/wheel_belt_review", "output_budget_bytes": REPORT_BUDGET,
        "study_budget_bytes": STUDY_BUDGET, "release_condition": "Preserve while referenced; no automatic deletion",
        "method": "Replay immutable S31 in an owned installed headless CAD process, import exact native NM1 spindle STEP, native180Z copy, query both whole spindles against every retained39 source occurrence. No box culling.",
        "inputs": {"canonical": bind(source), "parameters": bind(params_path), "frozen39_donor": bind(DONOR),
            "mount_proof": bind(proof_path), "native_mount_source": bind(mount_path), "native_export_ZIP": bind(archive_path),
            "R2_native_donor": bind(r2_path), "authoring_program": bind(Path(__file__)),
            "native_client": bind(ROOT/"tools/native_cad_client.py"), "query_helper": bind(ROOT/"tools/check_battery_corridors.py"),
            "travel_helpers": bind(ROOT/"tools/check_indoor_wheel_integration.py")},
        "native_STEP_member": {"member": exported["STEP_member"], "sha256": step_sha, "bytes": len(step),
                               "source_body_id": exported["body_id"]},
        "expected_retained_body_ids": ROSTER, "retained_input_body_ids": sorted(moving),
        "exclusions": {str(k): donor["replaced_or_uninstalled_bodies"][str(k)] for k in sorted(exclusions)},
        "canonical_parameter_travel_X_mm": parts["input adjustment travel mm"], "screened_travel_X_mm": TRAVEL,
        "travel_method": "Exact point-distance lower bound is1-Lipschitz under a declared rigid X translation. Native samples certify intervals radius(distance-0.01); sampled clear endpoints alone never certify continuous travel.",
        "clearance_margin_mm": MARGIN, "nominal_pairs": [], "input_travel_pairs": [],
        "frame_new_material_screen": frame, "shared_GUI_touched": False,
        "strength_qualified": False, "physical_fit_qualified": False, "physical_release": "HOLD",
        "not_qualified": ["Printed/received fits, strength, creep, loaded alignment and clamps", "Whole-wheel rotation and flexible belt routing", "Installed cable/equipment/hand/tool/service paths", "Drive and child-use qualification"],
        "witness_policy": "No redundant full S31 archive: retain canonical/sourceSTEP hashes, raw import/copy history receipts and all actual pair/spatial evidence; reproduce from retained sources. Preserve the existing native partition within the32MiB study ceiling."}
    def checkpoint():
        write_record(output, record)
    checkpoint()
    try:
        with NativeCadClient(timeout_seconds=240) as client:
            print("Load pinned S31 in owned native helper", flush=True)
            record["native_executable"] = {"path": str(DEFAULT_EXECUTABLE), "sha256": sha(DEFAULT_EXECUTABLE)}
            loaded = client.call("cad_load_project_model", {"model_json": source_text})
            require(not loaded["scene"]["errors"] and len(loaded["document"]["features"]) == 2818
                    and all(f["status"]["state"] == "ok" for f in loaded["document"]["features"]), "S31 replay failed")
            boxes = {b["id"]: b for b in metrics(client)}
            require(len(boxes) == 75 and len(original["views"]) == 40, "S31 active/view count changed")
            baseline = occurrences(client, set(boxes))
            retained = [r for r in baseline if r["body_id"] not in exclusions]
            require(sorted(r["body_id"] for r in retained) == ROSTER and retained == donor["retained_source_occurrences"],
                    "Independent live retained39 roster/pose match failed")
            record.update(source_feature_count=2818, source_active_body_count=75, source_named_view_count=40,
                          source_native_errors=0, retained_source_occurrences=retained,
                          fresh_retained_scene_bounds=[boxes[i] for i in ROSTER])
            gaps = [{"body_id": i, "fresh_scene_min_Z_mm": boxes[i]["bbox_min"][2],
                     "new_pad_max_Z_mm": 50, "scene_allowance_mm": 0.2,
                     "conservative_axial_gap_mm": boxes[i]["bbox_min"][2]-50-0.2} for i in ROSTER]
            require(min(g["conservative_axial_gap_mm"] for g in gaps) >= MARGIN, "New frame pad axial screen failed")
            frame.update(fresh39_axial_gap_rows=gaps, minimum_conservative_gap_mm=min(g["conservative_axial_gap_mm"] for g in gaps),
                         scope="Only newly added eight D14 pads; actual source frame changes otherwise subtract material. Scene bounds use explicit0.2mm allowance. This is not a claim that all preexisting frame/part contacts are separated.")
            before = set(boxes)
            client.call("solid_import_step", {"file_name": exported["STEP_member"],
                        "data_base64": base64.b64encode(step).decode("ascii")})
            imported = [b for b in metrics(client) if b["id"] not in before]
            require(len(imported) == 1, "Expected one whole-spindle native STEP solid")
            left = imported[0]["id"]
            before.add(left)
            client.call("solid_move_copy", {"body_ids": [left], "translation": {"x": 0, "y": 0, "z": 0},
                        "rotation": [0, 0, 1, 0], "pivot": {"x": 0, "y": 0, "z": 123}, "copy": True})
            new_metrics = metrics(client)
            copied = [b for b in new_metrics if b["id"] not in before]
            require(len(copied) == 1, "Expected one mirrored native spindle")
            right = copied[0]["id"]
            boxes.update({b["id"]: b for b in new_metrics})
            for axis in range(3):
                expected = ([boxes[left]["bbox_min"][axis], boxes[left]["bbox_max"][axis]] if axis == 2
                            else [-boxes[left]["bbox_max"][axis], -boxes[left]["bbox_min"][axis]])
                require(all(abs(v-w) <= 0.2 for v,w in zip(expected,[boxes[right]["bbox_min"][axis],boxes[right]["bbox_max"][axis]])),
                        "Mirrored spindle scene bounds differ")
            modules = {r["body_id"]: r for r in occurrences(client, {left, right})}
            record["actual_imports"] = {"left_spindle": modules[left], "right_spindle": modules[right],
                "left_scene_bounds": boxes[left], "right_scene_bounds": boxes[right],
                "copy_transform": {"rotation": [0, 0, 1, 0], "pivot": [0, 0, 123], "translation": [0, 0, 0]}}
            record["opposite_fixed_spindle_pair"] = checked_query(
                client, modules[left], modules[right], boxes)
            require(record["opposite_fixed_spindle_pair"]["no_penetration_and_margin_pass"],
                    "Opposite fixed spindles interfere")
            for side, identifier in (("left", left), ("right", right)):
                for obstacle in retained:
                    row = checked_query(client, modules[identifier], obstacle, boxes)
                    record["nominal_pairs"].append({"side": side, "spindle_body_id": identifier,
                        "obstacle_body_id": obstacle["body_id"], "native_query": row})
                    if obstacle["body_id"] in moving:
                        samples = [{"X_mm": 0, "native_pair": row["pair"]}]
                        cert = coverage(samples, TRAVEL)
                        if not cert["qualified"]:
                            try:
                                for x in TRAVEL:
                                    set_pose(client, obstacle["occurrence_id"], x)
                                    result = checked_query(client, modules[identifier], obstacle, boxes, x)
                                    samples.append({"X_mm": x, "native_pair": result["pair"],
                                                    "spatial_witness_check": result["spatial_witness_check"]})
                            finally:
                                if not client._closed and client._process.poll() is None:
                                    set_pose(client, obstacle["occurrence_id"], 0)
                            cert = coverage(samples, TRAVEL)
                        # An explicit bad sample cannot be hidden by other overlapping witnesses.
                        clean_samples = all(s["native_pair"]["interfering"] is False
                            and s["native_pair"]["overlap_volume_mm3"] == 0
                            and s["native_pair"]["minimum_clearance_mm"] >= MARGIN for s in samples)
                        if not clean_samples:
                            cert["qualified"] = False
                        record["input_travel_pairs"].append({"side": side, "spindle_body_id": identifier,
                            "input_body_id": obstacle["body_id"], "input_occurrence_id": obstacle["occurrence_id"],
                            "samples": samples, "continuous_translation_certificate": cert,
                            "all_explicit_samples_clear": clean_samples, "poses_restored": True})
                    checkpoint()
                print("Native whole-spindle retained39 screen finished: "+side, flush=True)
            require(occurrences(client, set(original_id["body_id"] for original_id in baseline)) == baseline,
                    "Source occurrence poses were not exactly restored")
            payload = client.call("cad_project_model", {})["value"]
            final = json.loads(payload)
            for key in GEOMETRY:
                require(final[key][:len(original[key])] == original[key], "Original S31 native table mutated: "+key)
            require(final["views"] == original["views"], "S31 saved views changed")
            require(final["document"]["history"]["features"][:2818] == original["document"]["history"]["features"],
                    "S31 original feature history changed")
            suffix = final["body_features"][len(original["body_features"]):]
            require(len(suffix) == 2 and suffix[0]["type"] == "import_step" and suffix[1]["type"] == "move_copy",
                    "Unexpected native geometry beyond STEP import and mirror")
            raw_import = dict(suffix[0])
            data_keys = [k for k,v in raw_import.items() if isinstance(v,str) and len(v)>1024]
            require(len(data_keys) == 1, "Expected one raw STEP payload")
            raw_step = base64.b64decode(raw_import.pop(data_keys[0]), validate=True)
            require(raw_step == step and raw_import["body_id"] == left,
                    "Saved native import payload/body differs from bound STEP")
            copy = suffix[1]
            require(copy["body_ids"] == [left] and copy["result_body_ids"] == [right] and copy["copy"] is True
                    and copy["translation"] == {"x":0,"y":0,"z":0} and copy["rotation"] == [0,0,1,0]
                    and copy["pivot"] == {"x":0,"y":0,"z":123}, "Actual native copy history differs")
            require(all(f["status"]["state"] == "ok" for f in final["document"]["history"]["features"]), "Final native feature error")
            record["raw_native_history_receipt"] = {"import": raw_import, "import_payload_field": data_keys[0],
                "imported_STEP_sha256": hashlib.sha256(raw_step).hexdigest(), "imported_STEP_bytes": len(raw_step),
                "copy": copy, "original_geometry_tables_prefix_exact": True, "original_views_exact": True,
                "original_feature_history_prefix_exact": True, "new_feature_history": final["document"]["history"]["features"][2818:],
                "final_returned_native_payload_sha256": hashlib.sha256(payload.encode("utf-8")).hexdigest(),
                "final_error_count": 0, "saved_redundant_native_project": False}
            record["native_final_body_count"] = len(metrics(client))
            require(record["native_final_body_count"] == 77,
                    "Expected original75 plus exactly two imported/copied spindles")
        nominal = record["nominal_pairs"]
        travel = record["input_travel_pairs"]
        require(len(nominal) == 78 and len(travel) == 56, "Incomplete retained39/input28 coverage")
        record.update(run_complete=True,
            status="NATIVE NM1 CHASSIS SCREEN COMPLETE; physical/strength HOLD",
            nominal_exact_pair_count=len(nominal), nominal_clear_pairs=sum(r["native_query"]["no_penetration_and_margin_pass"] for r in nominal),
            nominal_blockers=[{"side":r["side"],"obstacle_body_id":r["obstacle_body_id"]} for r in nominal if not r["native_query"]["no_penetration_and_margin_pass"]],
            input_travel_pair_count=len(travel), continuously_qualified_travel_pairs=sum(r["continuous_translation_certificate"]["qualified"] for r in travel),
            input_travel_extra_native_sample_count=sum(len(r["samples"])-1 for r in travel),
            all_input_pairs_certified_from_nominal_only=all(len(r["samples"]) == 1
                and r["continuous_translation_certificate"]["qualified"] for r in travel),
            minimum_nominal_only_input_travel_lower_bound_mm=min(
                r["samples"][0]["native_pair"]["minimum_clearance_mm"]-2 for r in travel),
            native_exact_query_count=len(nominal)+1+sum(len(r["samples"])-1 for r in travel),
            minimum_nominal_clearance_mm=min(r["native_query"]["pair"]["minimum_clearance_mm"] for r in nominal),
            canonical_saved_file_unchanged=sha(source)==SOURCE_SHA,
            source_files_unchanged=all(sha(ROOT/v["path"])==v["sha256"] for v in record["inputs"].values()))
        require(record["canonical_saved_file_unchanged"] and record["source_files_unchanged"], "Bound source changed during check")
        require(sha(DEFAULT_EXECUTABLE) == record["native_executable"]["sha256"],
                "Installed native executable changed during check")
        if record["nominal_clear_pairs"] != 78 or record["continuously_qualified_travel_pairs"] != 56:
            record["status"] = "NATIVE NM1 CHASSIS FINDINGS; retained blockers/travel HOLD"
        checkpoint()
        print(json.dumps({k:record[k] for k in ("status","nominal_exact_pair_count","nominal_clear_pairs",
              "continuously_qualified_travel_pairs","minimum_nominal_clearance_mm")}), flush=True)
    except BaseException as error:
        record.update(status="FAILED/INCOMPLETE NATIVE SCREEN; no clearance certificate", run_complete=False,
                      failure={"type":type(error).__name__, "message":str(error)})
        checkpoint()
        raise


if __name__ == "__main__":
    main()
