"""Check nominal battery body corridors in an owned installed CAD process.

No model is saved. A filled axis-aligned prism contains every position in the
declared straight vertical lift, including the initial supported position.
Alternatives exclude the present cradle only to study a proposed replacement.
They do not qualify a battery, holder, complete wiring, or physical service.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode = True
from native_cad_client import NativeCadClient


PACK_ID = 689
CRADLE_ID = 664
HOOD_ID = 461
PACK_ORIGIN = [-60, -32.5, 102]
PACK_SIZE = [32, 65, 25]
LIFT_MM = 140
OUTPUT_BUDGET_BYTES = 1024 * 1024
EXCLUSIONS = {
    373: "Alternative one-drive fixture, not installed in full chassis",
    374: "Separate bearing coupon, not installed in full chassis",
    825: "Unselected UART planning box",
    826: "Unselected I2C connector planning box",
    827: "Unselected distributor planning box",
    828: "Unselected USB data planning box",
    829: "Unselected USB power planning box",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def occurrences(client, active):
    structure = client.call("assembly_document", {})["component_structure"]
    definitions = {d["id"]: d for d in structure["definitions"]}
    rows = []
    for occ in structure["occurrences"]:
        definition = definitions[occ["component_id"]]
        for body_id in definition["body_ids"]:
            if body_id not in active:
                continue
            # Both source coordinate systems and every retained occurrence must
            # be identity: the reviewed dimensions are world coordinates.
            for pose in (definition["local_coordinate_system"], occ["local_pose"]):
                if pose["translation"] != [0, 0, 0] or pose["rotation"] != [0, 0, 0, 1]:
                    raise RuntimeError(f"Nonidentity pose for body{body_id}")
            if occ.get("parent_occurrence_id") is not None:
                raise RuntimeError("Nested occurrences need composed world poses")
            rows.append({"body_id": body_id, "occurrence_id": occ["id"], "name": occ["name"]})
    if len(rows) != len(active) or len({r["body_id"] for r in rows}) != len(active):
        raise RuntimeError("Each active source body must have one checked occurrence")
    return rows


def box(client, name, origin, size):
    result = client.call("cad_interface", {
        "action": "execute", "group": "solid/primitives", "operation": "solid_box",
        "arguments": {"name": name, "origin": origin, "size": size},
    })
    body_id = result["body_ids"][0]
    return next(row for row in occurrences(client, {body_id}) if row["body_id"] == body_id)


def query(client, first, second):
    result = client.call("assembly_interference_check", {
        "occurrence_ids": [first["occurrence_id"], second["occurrence_id"]],
        # A zero cutoff culls separated pairs before exact distance reporting.
        # All chassis extents fit within this1m query horizon.
        "clearance_threshold_mm": 1000,
    })
    if not result.get("exact") or len(result["pairs"]) != 1:
        print(json.dumps({"unexpected_query": {"first": first, "second": second, "result": result}}), flush=True)
        raise RuntimeError("Expected one exact native pair")
    pair = result["pairs"][0]
    if {pair["body_a"], pair["body_b"]} != {first["body_id"], second["body_id"]}:
        raise RuntimeError("Native pair does not match the requested bodies")
    return {"stationary": second, "exact": True, "pair": pair}


def check(client, moving, stationary, allowed_contact_body_ids):
    rows = []
    for other in stationary:
        row = query(client, moving, other)
        pair = row["pair"]
        # Do not round a small overlap to zero, and do not ignore sheet contact.
        clear = not pair["interfering"] and pair["overlap_volume_mm3"] == 0
        distance = pair["minimum_clearance_mm"]
        permitted_contact = (other["body_id"] in allowed_contact_body_ids and distance == 0)
        row["no_penetration_and_contact_policy_pass"] = bool(clear and (distance >= 0.01 or permitted_contact))
        row["intentional_zero_clearance_support_contact"] = bool(clear and permitted_contact)
        rows.append(row)
    return {
        "pass": all(r["no_penetration_and_contact_policy_pass"] for r in rows),
        "query_count": len(rows), "pairs": rows,
        "blocking_body_ids": [r["stationary"]["body_id"] for r in rows if not r["no_penetration_and_contact_policy_pass"]],
        "minimum_clearance_mm": min(r["pair"]["minimum_clearance_mm"] for r in rows),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--candidates", type=Path, default=Path("design/battery-body-candidates.json"))
    parser.add_argument("--output", type=Path, default=Path("design/battery-corridor-review.json"))
    args = parser.parse_args()
    root = args.root.resolve()
    source = root / "Roller-300.nbcad"
    source_hash = digest(source)
    candidates_path = root / args.candidates
    candidates = json.loads(candidates_path.read_text(encoding="utf-8"))
    with zipfile.ZipFile(source) as archive:
        model_text = archive.read("model.json").decode("utf-8")
    model = json.loads(model_text)
    params = json.loads((root / "parameters.json").read_text(encoding="utf-8"))
    if source_hash != params["native_model"]["source_sha256"]:
        raise RuntimeError("Source differs from the current parameter binding")
    record = {
        "schema_version": 1, "record_kind": "Native battery body and vertical corridor review",
        "checked_at_utc": datetime.now(timezone.utc).isoformat(), "revision": params["revision"],
        "source": "Roller-300.nbcad", "source_sha256": source_hash,
        "candidate_definitions": str(args.candidates).replace("\\", "/"),
        "candidate_definitions_sha256": digest(candidates_path),
        "verification_tool": "tools/check_battery_corridors.py", "verification_tool_sha256": digest(Path(__file__)),
        "output_owner": "Roller-300", "output_budget_bytes": OUTPUT_BUDGET_BYTES,
        "output_release_condition": "Replace with a source-bound current review when source or candidate definitions change; retain current proof while referenced",
        "method": "Filled world-axis box contains the entire straight +Z0..140 translation. Exact native pairs check the continuous swept volume, not discrete waypoint samples.",
        "contact_policy": "Require exact native noninterference and literally zero reported overlap, plus at least0.01mm native separation except intentional cradle support contact. Thin datum sheets are retained and require separation, not merely zero volume.",
        "hood_removed_for_lift": True, "cradle_removal_initial_contact_qualified": False,
        "complete_equipment_or_physical_service_qualified": False, "battery_selected": False,
        "exclusions": {str(k): v for k, v in EXCLUSIONS.items()},
        "not_modeled_or_qualified": ["Actual wrapped/swollen pack", "Lead exits and mated plugs", "Straps and closures", "Wire bends, slack and grip", "Pi header and populated Pixracer", "Power/optical equipment", "Hands, tools and physical release force"],
        "trials": [], "canonical_saved_file_unchanged": False,
    }
    with NativeCadClient(timeout_seconds=180) as client:
        record["native_executable"] = str(client._process.args[0])
        record["native_executable_sha256"] = digest(Path(client._process.args[0]))
        print("Loading unchanged saved source into one owned native CAD helper", flush=True)
        loaded = client.call("cad_load_project_model", {"model_json": model_text})
        features = loaded["document"]["features"]
        if loaded["scene"]["errors"] or any(f["status"].get("state") != "ok" for f in features):
            raise RuntimeError("Source replay contains feature errors")
        if len(features) != params["native_model"]["features"] or len(model["views"]) != params["native_model"]["native_named_views"]:
            raise RuntimeError("Replay or named-view count differs from the saved binding")
        record.update({"source_features": len(features), "source_errors": 0, "source_named_views": len(model["views"])})
        metrics = client.call("cad_compare_solids", {})
        active = {b["id"] for b in metrics["bodies"]}
        if len(active) != params["native_model"]["native_active_body_count"]:
            raise RuntimeError("Active body count differs from the saved binding")
        pack = next(b for b in metrics["bodies"] if b["id"] == PACK_ID)
        if pack["bbox_min"] != PACK_ORIGIN or pack["bbox_max"] != [-28, 32.5, 127]:
            raise RuntimeError("Current pack allocation bounds changed")
        baseline = occurrences(client, active)
        record.update({"source_active_bodies": len(active), "source_pack_bbox": pack,
                       "source_body_bboxes": metrics["bodies"],
                       "source_occurrences": baseline, "inactive_consumed_front_body591": 591 not in active})
        original = next(r for r in baseline if r["body_id"] == PACK_ID)
        trials = [{"id": "CURRENT_850_ALLOCATION", "origin_mm": PACK_ORIGIN, "size_mm": PACK_SIZE,
                   "candidate_body_volume_mL": 52, "cradle_redesign_required": False}]
        for candidate in candidates["candidates"]:
            size = candidate["planning_world_XYZ_mm"]
            trials.append({"id": candidate["id"], "origin_mm": [-44-size[0]/2, -size[1]/2, 102],
                           "size_mm": size, "candidate": candidate,
                           "candidate_body_volume_mL": size[0]*size[1]*size[2]/1000,
                           "cradle_redesign_required": True})
        large = next(c for c in candidates["candidates"] if c["id"] == "GENS_ACE_2200_3S_ADVENTURE_XT60_GT")
        trials.append({"id": "GENS_2200_Y_OFFSET_NEG1P5MM", "origin_mm": [-62, -57.5, 102],
                       "size_mm": large["planning_world_XYZ_mm"], "candidate": large,
                       "candidate_body_volume_mL": 100.8, "cradle_redesign_required": True,
                       "rearrangement": "Shift the candidate body1.5mm toward negativeY relative to the centered trial; test clearance between asymmetric cassette end returns"})
        shifted_body = None
        print(f"Replay passed: {len(features)} features, {len(active)} active bodies; checking{len(trials)} trials", flush=True)
        for trial in trials:
            excluded = set(EXCLUSIONS) | {PACK_ID}
            if trial["cradle_redesign_required"]:
                excluded.add(CRADLE_ID)
            stationary = [r for r in baseline if r["body_id"] not in excluded]
            support = set() if trial["cradle_redesign_required"] else {CRADLE_ID}
            body = original if not trial["cradle_redesign_required"] else box(client, trial["id"]+" body trial", trial["origin_mm"], trial["size_mm"])
            if trial["id"] == "GENS_2200_Y_OFFSET_NEG1P5MM":
                shifted_body = body
            trial["static_with_hood"] = check(client, body, stationary, support)
            if trial["cradle_redesign_required"]:
                trial["present_cradle_pair"] = query(client, body, next(r for r in baseline if r["body_id"] == CRADLE_ID))
            sweep_size = trial["size_mm"][:]
            sweep_size[2] += LIFT_MM
            swept = box(client, trial["id"]+" complete vertical corridor", trial["origin_mm"], sweep_size)
            trial["swept_volume_mm"] = {"origin": trial["origin_mm"], "size": sweep_size, "Z_translation_range": [0, LIFT_MM]}
            trial["continuous_lift_hood_removed"] = check(client, swept, [r for r in stationary if r["body_id"] != HOOD_ID], support)
            planning = [r for r in baseline if r["body_id"] in {825, 826, 827, 828, 829}]
            trial["secondary_unselected_planning_static"] = check(client, body, planning, set())
            trial["secondary_unselected_planning_lift"] = check(client, swept, planning, set())
            trial["retained_source_body_ids"] = [r["body_id"] for r in stationary if r["body_id"] != HOOD_ID]
            record["trials"].append(trial)
            print(json.dumps({"trial": trial["id"], "static_pass": trial["static_with_hood"]["pass"],
                              "lift_pass": trial["continuous_lift_hood_removed"]["pass"],
                              "static_blockers": trial["static_with_hood"]["blocking_body_ids"],
                              "lift_blockers": trial["continuous_lift_hood_removed"]["blocking_body_ids"],
                              "unselected_planning_lift_blockers": trial["secondary_unselected_planning_lift"]["blocking_body_ids"]}), flush=True)
        mux = next(b for b in metrics["bodies"] if b["id"] == 827)
        mux_size = [b-a for a, b in zip(mux["bbox_min"], mux["bbox_max"])]
        if mux_size != [21, 26, 5] or shifted_body is None:
            raise RuntimeError("Distributor planning dimensions or shifted-pack trial changed")
        mux_origin = [25, -13, 171]
        mux_body = box(client, "HOLD front distributor body proposal", mux_origin, mux_size)
        mux_obstacles = [r for r in baseline if r["body_id"] not in set(EXCLUSIONS) | {PACK_ID, CRADLE_ID}] + [shifted_body]
        mux_sweep_size = [21, 26, 85]
        mux_sweep = box(client, "HOLD front distributor complete vertical corridor", mux_origin, mux_sweep_size)
        record["front_distributor_rearrangement"] = {
            "source_planning_body_id": 827, "body_origin_mm": mux_origin, "body_size_mm": mux_size,
            "scope": "Unselected distributor body planning only; source cradle is excluded for redesign and source pack is replaced by the shifted2200 trial body",
            "static_with_hood": check(client, mux_body, mux_obstacles, set()),
            "continuous_lift_hood_removed": check(client, mux_sweep, [r for r in mux_obstacles if r["body_id"] != HOOD_ID], set()),
            "secondary_unselected_planning_static": check(client, mux_body, planning, set()),
            "secondary_unselected_planning_lift": check(client, mux_sweep, planning, set()),
            "swept_volume_mm": {"origin": mux_origin, "size": mux_sweep_size, "Z_translation_range": [0, 80]},
            "complete_connected_interface_or_mount_qualified": False,
        }
        print(json.dumps({"front_distributor_static_pass": record["front_distributor_rearrangement"]["static_with_hood"]["pass"],
                          "front_distributor_lift_pass": record["front_distributor_rearrangement"]["continuous_lift_hood_removed"]["pass"],
                          "front_distributor_lift_blockers": record["front_distributor_rearrangement"]["continuous_lift_hood_removed"]["blocking_body_ids"],
                          "front_distributor_planning_lift_blockers": record["front_distributor_rearrangement"]["secondary_unselected_planning_lift"]["blocking_body_ids"]}), flush=True)
    record["canonical_saved_file_unchanged"] = digest(source) == source_hash
    if (not record["canonical_saved_file_unchanged"] or digest(candidates_path) != record["candidate_definitions_sha256"]
            or digest(Path(__file__)) != record["verification_tool_sha256"]):
        raise RuntimeError("Source, candidates or verification tool changed during review")
    output = (json.dumps(record, indent=2, ensure_ascii=False)+"\n").encode("utf-8")
    if len(output) > OUTPUT_BUDGET_BYTES:
        raise RuntimeError("Review exceeds its explicit1MiB output budget")
    (root / args.output).write_bytes(output)
    print(json.dumps({"output": str(args.output), "bytes": len(output), "canonical_unchanged": True}), flush=True)


if __name__ == "__main__":
    main()
