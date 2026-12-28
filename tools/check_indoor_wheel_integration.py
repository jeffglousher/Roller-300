"""Check the separate NIW3 wheel modules against unchanged S31 in native CAD.

The owned headless helper imports native STEP exports; no geometry is merged
into raw model JSON. The saved S31 file and shared desktop are never modified.
Only this study's bounded JSON report is written. Static fit is distinct from
physical fit, complete drive service, wheel rotation and acoustic qualification.
"""
from __future__ import annotations

import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode = True
from native_cad_client import NativeCadClient
from check_battery_corridors import EXCLUSIONS, occurrences, query


ROOT = Path(__file__).resolve().parents[1]
STUDY = Path("design/indoor-wheel-2026-10-17")
MARGIN = 0.01
BUDGET = 1024 * 1024
PROJECT_BUDGET = 12 * 1024 * 1024
STUDY_BUDGET = 128 * 1024 * 1024
NEUTRAL = {"translation": [0, 0, 0], "rotation": [0, 0, 0, 1]}
REPLACED_SUFFIXES = (
    "wheel shaft", "mouth608", "wheel collar", "wheel metal hub", "wheel",
    "tyre allowance", "wheel3mm shim", "central608", "mouth retainer",
    "center retainer", "rigid output pulley", "output shaft metal hub",
    "output6mm spacer", "output2mm spacer",
)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def write_evidence(path, record):
    data = (json.dumps(record, indent=2, ensure_ascii=False)+"\n").encode("utf-8")
    require(len(data) <= BUDGET, "Integration report exceeds explicit 1MiB budget")
    path.write_bytes(data)
    return len(data)


def metrics(client):
    result = client.call("cad_compare_solids", {})
    require(result["error_count"] == 0, "Native body replay contains errors")
    return result["bodies"]


def added_bodies(client, before):
    after = metrics(client)
    added = [body for body in after if body["id"] not in before]
    require(added, "Native operation added no bodies")
    return added


def import_step(client, path):
    before = {body["id"] for body in metrics(client)}
    client.call("solid_import_step", {
        "file_name": path.name,
        "data_base64": base64.b64encode(path.read_bytes()).decode("ascii"),
    })
    return added_bodies(client, before)


def native_cylinder(client, name, diameter, low, high, *, axis, x=0, y=0, z=123):
    """A scratch native tool, consumed by the following frame operation."""
    before = {body["id"] for body in metrics(client)}
    plane = "xy" if axis == "z" else "xz"
    anchor = {"x": x, "y": y if axis == "z" else z}
    client.call("sketch_begin", {"name": name, "plane": {"type": "origin_plane", "plane": plane}})
    client.call("sketch_add_circle_locked", {
        "mode": "center_diameter", "anchor": anchor,
        "edge_hint": {"x": x+diameter/2, "y": anchor["y"]}, "diameter_mm": diameter,
    })
    client.call("sketch_finish", {})
    client.call("solid_extrude", {
        "sketch_name": name, "profile_indices": [0], "operation": "new_body",
        "extent": {"type": "symmetric", "distance": high-low},
        "taper_angle_deg": 0, "flip": False, "target_body_ids": [],
    })
    added = added_bodies(client, before)
    require(len(added) == 1, "Expected one native cylinder tool")
    identifier = added[0]["id"]
    delta = {"x": 0, "y": 0, "z": 0}
    delta[axis] = (low+high)/2
    client.call("solid_move_copy", {
        "body_ids": [identifier], "translation": delta,
        "pivot": {"x": 0, "y": 0, "z": 123}, "copy": False,
    })
    return identifier


def extend_frame_right(client, frame):
    operations = []

    def apply(name, diameter, low, high, axis, operation, **position):
        body = native_cylinder(client, name, diameter, low, high, axis=axis, **position)
        client.call("solid_combine", {
            "target_body_id": frame, "tool_body_ids": [body],
            "operation": operation, "keep_tools": False,
        })
        operations.append({"name": name, "diameter_mm": diameter, "axis": axis,
                           "axis_interval_mm": [low, high], "operation": operation, **position})

    apply("Integration right retired 608 aperture", 46, -105.1, -96.5, "y", "cut")
    for x in (-19, 19):
        apply(f"Integration right flat M4 seat X{x}", 10, 43.5, 50, "z", "join", x=x, y=-57.5)
        apply(f"Integration right M4 passage X{x}", 4.4, 39, 63, "z", "cut", x=x, y=-57.5)
    return operations


def clean_pair(row, *, frame=False):
    pair = row["pair"]
    distance = pair["minimum_clearance_mm"]
    require(isinstance(distance, (int, float)) and math.isfinite(distance) and distance >= 0,
            "Native exact distance is invalid")
    clear = pair["interfering"] is False and pair["overlap_volume_mm3"] == 0
    row["no_penetration"] = clear
    row["intentional_frame_seat_contact"] = bool(frame and clear and distance == 0)
    row["nominal_contact_policy_pass"] = bool(clear and (distance >= MARGIN or frame and distance == 0))
    return row


def coverage(samples, interval):
    """Distance is 1-Lipschitz under the declared one-axis rigid translation."""
    low, high = interval
    spans = []
    for sample in samples:
        pair = sample["native_pair"]
        if pair["interfering"] or pair["overlap_volume_mm3"] != 0:
            continue
        radius = pair["minimum_clearance_mm"]-MARGIN
        if radius < 0:
            continue
        x = sample["X_mm"]
        start, end = max(low, x-radius), min(high, x+radius)
        if start <= end:
            spans.append({"interval_X_mm": [start, end], "witness_X_mm": x,
                          "witness_native_distance_mm": pair["minimum_clearance_mm"],
                          "guaranteed_minimum_clearance_mm": MARGIN})
    cursor = low
    useful = []
    for span in sorted(spans, key=lambda item: (item["interval_X_mm"][0], -item["interval_X_mm"][1])):
        a, b = span["interval_X_mm"]
        if a > cursor:
            break
        if b >= cursor:
            useful.append(span)
            cursor = max(cursor, b)
        if cursor >= high:
            return {"qualified": True, "domain_X_mm": interval, "covering_witnesses": useful}
    return {"qualified": False, "domain_X_mm": interval,
            "covered_prefix_ends_X_mm": cursor, "candidate_witness_intervals": spans}


def set_pose(client, occurrence, x):
    pose = {**NEUTRAL, "translation": [x, 0, 0]}
    result = client.call("assembly_set_occurrence_pose", {
        "occurrence_id": occurrence, "local_pose": pose,
    })
    actual = next(item for item in result["component_structure"]["occurrences"] if item["id"] == occurrence)
    require(actual["local_pose"] == pose, "Native input trial pose differs")


def save_candidate(client, path, source_views, visible_ids, hood_id):
    """Persist only the installed CAD application's own returned model payload."""
    client.call("cad_set_document_name", {"name": "Roller-300 NIW3 full chassis candidate - physical HOLD"})
    names = ["41 NIW3 full chassis candidate - physical HOLD", "42 NIW3 hood open - retained inputs and interiors"]
    for name, camera, visible in [
        (names[0], [400, 450, 320], visible_ids),
        (names[1], [330, 400, 370], [body for body in visible_ids if body != hood_id]),
    ]:
        client.call("upsert_named_view", {"name": name,
                    "camera": {"position": camera, "target": [0, 0, 123], "up": [0, 0, 1]},
                    "visible_body_ids": visible})
    payload = client.call("cad_project_model", {})["value"]
    model = json.loads(payload)
    require(len(model["views"]) == len(source_views)+2, "Expected exactly two added candidate views")
    require(model["views"][:len(source_views)] == source_views,
            "An original S31 named view changed while creating the candidate")
    manifest = {"application": "Limo CAD", "application_version": "0.2.2", "container_version": 1,
                "format": "limo-cad-project", "model": "model.json", "model_schema_version": model["schema_version"],
                "saved_at": datetime.now(timezone.utc).isoformat()}
    # Compress in memory so budgets are checked before writing a generated file.
    import io
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("manifest.json", json.dumps(manifest, indent=2))
        archive.writestr("model.json", payload)
    data = buffer.getvalue()
    require(len(data) <= PROJECT_BUDGET,
            f"Candidate native archive is {len(data)} bytes, exceeding its 12MiB budget")
    current_bytes = sum(p.stat().st_size for p in path.parent.parent.rglob("*") if p.is_file() and p != path)
    require(current_bytes+len(data) <= STUDY_BUDGET, "Candidate would exceed the 128MiB study budget")
    require(not path.exists(), "Refusing to overwrite an existing complete native candidate")
    path.write_bytes(data)
    with zipfile.ZipFile(path) as archive:
        require(archive.testzip() is None, "Saved candidate archive CRC failed")
        require(archive.read("model.json").decode("utf-8") == payload, "Saved native payload differs")
    return {"path": str(path.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(path),
            "bytes": len(data), "model_payload_sha256": hashlib.sha256(payload.encode("utf-8")).hexdigest(),
            "original_named_views_preserved_exactly": True, "original_named_view_count": len(source_views),
            "added_named_view_names": names, "candidate_named_view_count": len(model["views"]),
            "obsolete_outputs_and_old_frame_retained_in_history": True,
            "candidate_new_views_visible_body_ids": visible_ids,
            "project_budget_bytes": PROJECT_BUDGET, "study_budget_bytes": STUDY_BUDGET,
            "saved_native_payload_only": True, "physical_or_production_release": False}


def travel_pair(client, module, obstacle, nominal, interval):
    samples = [{"X_mm": 0, "native_pair": nominal["pair"]}]
    certificate = coverage(samples, interval)
    if not certificate["qualified"]:
        # Bounded additional witnesses; a clear waypoint alone never passes a
        # continuous interval. Existing input geometry is restored afterwards.
        try:
            for x in (interval[0], sum(interval)/2, interval[1]):
                if x == 0:
                    continue
                set_pose(client, obstacle["occurrence_id"], x)
                samples.append({"X_mm": x, "native_pair": query(client, module, obstacle)["pair"]})
        finally:
            if not client._closed and client._process.poll() is None:
                set_pose(client, obstacle["occurrence_id"], 0)
        certificate = coverage(samples, interval)
    return {"module_body_id": module["body_id"], "input_body_id": obstacle["body_id"],
            "input_occurrence_id": obstacle["occurrence_id"], "samples": samples,
            "continuous_translation_certificate": certificate, "poses_restored": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--module", type=Path, default=STUDY/"native/NIW3-wheel-module.step")
    parser.add_argument("--frame", type=Path, default=STUDY/"native/niw3/candidate-frame.step")
    parser.add_argument("--expected-module-sha256", required=True)
    parser.add_argument("--expected-frame-sha256", required=True)
    parser.add_argument("--output", type=Path, default=STUDY/"chassis-integration.json")
    parser.add_argument("--timeout-seconds", type=float, default=180)
    args = parser.parse_args()
    root = args.root.resolve()
    source, params_path = root/"Roller-300.nbcad", root/"parameters.json"
    module_path, frame_path = root/args.module, root/args.frame
    output = (root/args.output).resolve()
    require(output.parent == (root/STUDY).resolve() and output.suffix == ".json",
            "Evidence output must stay directly inside the indoor-wheel study")
    inputs = {"source": source, "parameters": params_path, "module_step": module_path,
              "left_candidate_frame_step": frame_path, "verification_tool": Path(__file__),
              "query_helpers": root/"tools/check_battery_corridors.py",
              "native_transport": root/"tools/native_cad_client.py",
              "module_internal_validation": root/STUDY/"native-validation.json"}
    hashes = {name: sha(path) for name, path in inputs.items()}
    require(hashes["module_step"] == args.expected_module_sha256, "Module STEP binding changed")
    require(hashes["left_candidate_frame_step"] == args.expected_frame_sha256, "Frame STEP binding changed")
    internal = json.loads(inputs["module_internal_validation"].read_text(encoding="utf-8"))
    require(internal["revision"] == "NIW3" and internal["overlap_count"] == 0,
            "NIW3 internal/frame check is not a clean current native validation")
    frame_contacts = [r for r in internal["exact_pairs"] if r.get("second_name") == "candidate-frame"
                      and r["pair"]["minimum_clearance_mm"] == 0]
    require(frame_contacts and all(r["first_name"] == "fixed-spindle" for r in frame_contacts),
            "The allowed module/frame contact is not isolated to stationary feet")
    inputs["validated_native_module_project"] = root/internal["project"]
    hashes["validated_native_module_project"] = sha(inputs["validated_native_module_project"])
    require(hashes["validated_native_module_project"] == internal["project_sha256"],
            "The source native module project differs from its internal validation")
    params = json.loads(params_path.read_text(encoding="utf-8"))
    require(hashes["source"] == params["native_model"]["source_sha256"], "S31 source binding differs")
    with zipfile.ZipFile(source) as archive:
        require(archive.testzip() is None, "Source archive CRC failed")
        model_text = archive.read("model.json").decode("utf-8")
    model = json.loads(model_text)
    parts = params["assembly_parts"]
    replaced = {parts[f"{side} {suffix}"]: f"Replaced {side} {suffix}"
                for side in ("L", "R") for suffix in REPLACED_SUFFIXES}
    old_frame = parts["stationary frame"]
    excluded = {**EXCLUSIONS, **replaced, old_frame: "Replaced only by the imported native NIW3 frame candidate"}
    moving_ids = set(parts["input moving bodies L"]+parts["input moving bodies R"])
    require(not moving_ids.intersection(excluded), "An input body was incorrectly excluded")
    interval = parts["input adjustment travel mm"]
    require(interval == [-2, 1], "Review the changed input adjustment interval")
    record = {
        "schema_version": 1, "revision": "NIW3", "record_kind": "Native full-S31 indoor wheel integration screen",
        "run_complete": False, "status": "IN PROGRESS; not a completed integration certificate",
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "inputs": {name: {"path": str(path.relative_to(root)).replace("\\", "/"), "sha256": hashes[name]}
                   for name, path in inputs.items()},
        "owner": "Roller-300 indoor wheel study", "output_budget_bytes": BUDGET,
        "release_condition": "Retain while this candidate or report is referenced; supersede after source changes",
        "method": "Replay saved S31; import complete native module STEP; copy and rotate 180deg about Z through axle; import native candidate frame and natively extend its right interfaces. Query all retained source bodies without box culling.",
        "contact_policy": "Require exact native noninterference, literally zero overlap and >=0.01mm separation. Only module/frame zero-clearance stationary foot-seat contact is permitted; positive volume is never permitted.",
        "replaced_or_uninstalled_bodies": {str(k): v for k, v in sorted(excluded.items())},
        "retained_input_body_ids": sorted(moving_ids),
        "not_qualified": ["Received hardware and printed fits", "Loaded runout, PETG creep and strength",
                          "Wheel rotation and complete belt flexibility/tracking", "Assembly/service tool and hand paths",
                          "Unmodeled actual connectors, wires and equipment", "Grip, floor marking and acoustic behavior"],
        "physical_fit_qualified": False, "silent_behavior_qualified": False,
        "complete_chassis_integration_qualified": False, "shared_desktop_modified": False,
    }
    with NativeCadClient(timeout_seconds=args.timeout_seconds) as client:
        executable = Path(client._process.args[0])
        record["native_executable"] = {"path": str(executable), "sha256": sha(executable)}
        print("Loading unchanged S31 in one owned native helper", flush=True)
        loaded = client.call("cad_load_project_model", {"model_json": model_text})
        features = loaded["document"]["features"]
        require(not loaded["scene"]["errors"] and all(f["status"].get("state") == "ok" for f in features), "Source replay errors")
        require(len(features) == params["native_model"]["features"] and len(model["views"]) == params["native_model"]["native_named_views"], "Source feature/view binding differs")
        source_metrics = metrics(client)
        active = {b["id"] for b in source_metrics}
        require(len(active) == params["native_model"]["native_active_body_count"], "Source active body binding differs")
        require(set(replaced).issubset(active) and old_frame in active and moving_ids.issubset(active), "Expected source hardware is inactive")
        baseline = occurrences(client, active)
        retained = [r for r in baseline if r["body_id"] not in excluded]
        record.update(source_features=len(features), source_named_views=len(model["views"]), source_error_count=0,
                      source_active_body_count=len(active), source_occurrences=baseline, source_body_metrics=source_metrics,
                      retained_source_occurrences=retained, retained_source_body_count=len(retained))
        left_added = import_step(client, module_path)
        left_ids = {b["id"] for b in left_added}
        before = {b["id"] for b in metrics(client)}
        client.call("solid_move_copy", {"body_ids": sorted(left_ids), "translation": {"x": 0, "y": 0, "z": 0},
                    "rotation": [0, 0, 1, 0], "pivot": {"x": 0, "y": 0, "z": 123}, "copy": True})
        right_added = added_bodies(client, before)
        require(len(right_added) == len(left_added), "Mirrored module body count differs")
        right_ids = {b["id"] for b in right_added}
        frame_added = import_step(client, frame_path)
        require(len(frame_added) == 1, "Expected one native frame import")
        frame_id = frame_added[0]["id"]
        record["right_frame_native_operations"] = extend_frame_right(client, frame_id)
        roster = occurrences(client, left_ids | right_ids | {frame_id})
        byid = {r["body_id"]: r for r in roster}
        modules = {"left": [byid[b] for b in sorted(left_ids)], "right": [byid[b] for b in sorted(right_ids)]}
        record["actual_imports"] = {"left_module_added_body_count": len(left_added), "left_module_body_metrics": left_added,
                                   "right_module_copy_body_count": len(right_added), "right_module_body_metrics": right_added,
                                   "candidate_frame_body_id": frame_id, "imported_occurrences": roster,
                                   "compound_internal_pairs_scope": "Internal nine-part pairs are checked in the separate source-bound NIW3 native validation; this report checks each actual imported body against retained S31 obstacles."}
        final_metrics = metrics(client)
        record["candidate_frame_metrics"] = next(b for b in final_metrics if b["id"] == frame_id)
        record["nominal_pairs"], record["input_travel_pairs"] = [], []
        visible_ids = sorted({r["body_id"] for r in retained} | left_ids | right_ids | {frame_id})
        record["native_chassis_candidate"] = save_candidate(
            client, root/STUDY/"native/Roller-300-NIW3-chassis-candidate.limo",
            model["views"], visible_ids, parts["single structural hood"])
        write_evidence(output, record)
        print(json.dumps({"stage": "native candidate saved; exact external pairs starting",
                          "left_import_bodies": len(left_added), "right_copy_bodies": len(right_added),
                          "retained_source_bodies": len(retained),
                          "candidate_archive_bytes": record["native_chassis_candidate"]["bytes"]}), flush=True)
        for side, rows in modules.items():
            for module in rows:
                for obstacle in retained:
                    row = clean_pair(query(client, module, obstacle))
                    row.update(module_side=side, module_body_id=module["body_id"])
                    record["nominal_pairs"].append(row)
                    if not row["nominal_contact_policy_pass"]:
                        print(json.dumps({"nominal_blocker": row}), flush=True)
                    if obstacle["body_id"] in moving_ids:
                        trial = travel_pair(client, module, obstacle, row, interval)
                        trial["module_side"] = side
                        record["input_travel_pairs"].append(trial)
                    if len(record["nominal_pairs"]) % 5 == 0:
                        write_evidence(output, record)
                        print(json.dumps({"side": side, "nominal_pairs_completed": len(record["nominal_pairs"]),
                                          "input_travel_pairs_completed": len(record["input_travel_pairs"])}), flush=True)
                row = clean_pair(query(client, module, byid[frame_id]), frame=True)
                row.update(module_side=side, module_body_id=module["body_id"], candidate_frame_pair=True)
                record["nominal_pairs"].append(row)
            print(json.dumps({"side": side, "nominal_pairs_completed": len(record["nominal_pairs"]),
                              "input_travel_pairs_completed": len(record["input_travel_pairs"])}), flush=True)
        record["opposite_module_pairs"] = [clean_pair(query(client, left, right))
                                            for left in modules["left"] for right in modules["right"]]
        all_pairs = record["nominal_pairs"]+record["opposite_module_pairs"]
        blockers = [r for r in all_pairs if not r["nominal_contact_policy_pass"]]
        unqualified = [r for r in record["input_travel_pairs"] if not r["continuous_translation_certificate"]["qualified"]]
        record.update(nominal_exact_pair_count=len(all_pairs), nominal_blockers=blockers,
                      nominal_no_interference_and_contact_policy_pass=not blockers,
                      input_translation_domain_X_mm=interval, input_translation_numeric_margin_mm=MARGIN,
                      input_translation_method="Native distance is 1-Lipschitz under rigid X translation. Each witness certifies distance>=0.01mm throughout its bounded interval; the union must cover [-2,+1]. Otherwise the pair remains unqualified, even if sampled waypoints are clear.",
                      input_travel_unqualified_pairs=[{"module_side": r["module_side"], "module_body_id": r["module_body_id"], "input_body_id": r["input_body_id"]} for r in unqualified],
                      all_module_vs_input_translation_pairs_continuously_qualified=not unqualified,
                      native_final_error_count=0, native_final_active_body_count=len(metrics(client)))
        document = client.call("cad_document", {})
        require(all(f["status"].get("state") == "ok" for f in document["features"]), "Candidate helper contains failed features")
        final_payload = json.loads(client.call("cad_project_model", {})["value"])
        require(final_payload["views"][:len(model["views"])] == model["views"], "Source views changed after pose trials")
    for name, path in inputs.items():
        require(sha(path) == hashes[name], f"Input changed during review: {name}")
    record["canonical_saved_file_unchanged"] = True
    record.update(run_complete=True, status="COMPLETE NOMINAL SCREEN; physical and acoustic qualification remain HOLD")
    byte_count = write_evidence(output, record)
    print(json.dumps({"output": str(output.relative_to(root)), "bytes": byte_count,
                      "nominal_exact_pairs": record["nominal_exact_pair_count"],
                      "nominal_blockers": len(record["nominal_blockers"]),
                      "unqualified_input_travel_pairs": len(record["input_travel_unqualified_pairs"]),
                      "canonical_unchanged": True}), flush=True)


if __name__ == "__main__":
    main()
