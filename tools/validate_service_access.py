"""Inspect source-bound panel/guard/cassette service in an isolated native helper.

The saved canonical project and desktop state are never changed or saved. Exact pair queries
retain every active occurrence except each path's explicitly removed parts.
Midpoint distance bounds certify translation intervals when positive; contact,
limited query budget and flexible/real hardware remain qualified separately.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode = True
from native_cad_client import NativeCadClient
from validate_cradle_service import joined


SOURCE_SHA = "2e15fcb972cdf90dc135bb7d0405ebadcc3e8537787cdd72a1507b3c0b9d9747"
REFIT = Path("design/interior-refit-2026-10-10")
NEUTRAL = {"translation": [0, 0, 0], "rotation": [0, 0, 0, 1]}
PATHS = (
    {"id": "P10_front_panel", "moving": 279, "removed": (265,),
     "segments": ({"id": "forward", "axis": 0, "length": 100, "base": [0, 0, 0],
                    "scouts": [0, 25, 100], "waypoints": [1, 5]},)},
    {"id": "P09_left_guard", "moving": 275, "removed": (265, 279),
     "segments": ({"id": "forward", "axis": 0, "length": 36, "base": [0, 0, 0],
                    "scouts": [0, 9, 36], "waypoints": [1, 18]},
                   {"id": "lift", "axis": 2, "length": 100, "base": [36, 0, 0],
                    "scouts": [1, 50, 100], "waypoints": [0, 5, 25]})},
    {"id": "P09_right_guard", "moving": 277, "removed": (265, 279),
     "segments": ({"id": "forward", "axis": 0, "length": 36, "base": [0, 0, 0],
                    "scouts": [0, 9, 36], "waypoints": [1, 18]},
                   {"id": "lift", "axis": 2, "length": 100, "base": [36, 0, 0],
                    "scouts": [1, 50, 100], "waypoints": [0, 5, 25]})},
    {"id": "P08_cassette", "moving": (269, 272, 273, 281), "removed": (265,),
     "segments": ({"id": "lift", "axis": 2, "length": 80, "base": [0, 0, 0],
                    "scouts": [0, 40, 80], "waypoints": [1, 5, 20, 60]},)},
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def checked(client, operation, arguments=None):
    result = client.call(operation, arguments or {})
    require(isinstance(result, dict) and result.get("ok") is not False
            and result.get("success") is not False
            and result.get("status") not in {"failed", "error", "pending", "busy"},
            f"Native {operation} did not complete")
    return result


def separation(pair):
    distance = pair.get("minimum_clearance_mm")
    volume = pair.get("overlap_volume_mm3")
    require(type(distance) in (int, float) and math.isfinite(distance) and distance >= 0
            and type(volume) in (int, float) and math.isfinite(volume) and volume >= 0
            and type(pair.get("interfering")) is bool, "Invalid native exact separation record")
    return distance, pair["interfering"] or volume > 0


def translation(segment, position):
    offset = list(segment["base"])
    offset[segment["axis"]] += position
    return offset


def moving_ids(spec):
    identifiers = (spec["moving"],) if type(spec["moving"]) is int else tuple(spec["moving"])
    require(identifiers and len(set(identifiers)) == len(identifiers)
            and all(type(identifier) is int for identifier in identifiers), "Invalid moving group")
    return identifiers


def sample_separation(record):
    pairs = record["pairs"] if "pairs" in record else [record["pair"]]
    values = [separation(pair) for pair in pairs]
    return min(distance for distance, _ in values), any(collision for _, collision in values)


def available_ranges(records, length):
    unresolved = joined([record["interval_mm"] for record in records if not record["certified"]])
    certified, cursor = [], 0
    for low, high in unresolved:
        if cursor < low:
            certified.append([cursor, low])
        cursor = max(cursor, high)
    if cursor < length:
        certified.append([cursor, length])
    return certified, unresolved


def inspect_path(client, spec, fixed_records, margin, minimum_width, interval_budget):
    moving, fixed = moving_ids(spec), [record["occurrence_id"] for record in fixed_records]
    require(set(moving).isdisjoint(fixed) and len(set(fixed)) == len(fixed), "Moving/fixed scope overlaps or duplicates")
    samples, intervals, waypoint_records, collisions = {}, [], [], []
    current_offset, interval_queries = None, 0

    def pose(offset):
        nonlocal current_offset
        if current_offset == offset:
            return
        local_pose = {"translation": offset, "rotation": [0, 0, 0, 1]}
        for identifier in moving:
            changed = checked(client, "assembly_set_occurrence_pose", {"occurrence_id": identifier, "local_pose": local_pose})
            actual = next(record for record in changed["component_structure"]["occurrences"] if record["id"] == identifier)
            require(actual["local_pose"] == local_pose, "Native occurrence pose differs from the requested trial")
        current_offset = offset

    def sample(segment, position, obstacle, for_interval=False):
        nonlocal interval_queries
        offset = translation(segment, position)
        key = (*offset, obstacle)
        if key in samples:
            return samples[key]
        if for_interval:
            if interval_queries + len(moving) > interval_budget:
                return None
            interval_queries += len(moving)
        pose(offset)
        relevant = []
        for identifier in moving:
            # Only external pairs are requested. Rechecking the six deliberate
            # cassette/reference intersections cannot improve this proof.
            reply = checked(client, "assembly_interference_check", {
                "occurrence_ids": [identifier, obstacle], "clearance_threshold_mm": 1000})
            require(reply.get("exact") is True, "Native interference query did not use exact geometry")
            pair_records = [pair for pair in reply.get("pairs", [])
                            if {pair.get("occurrence_a"), pair.get("occurrence_b")} == {identifier, obstacle}]
            require(len(pair_records) == 1, "Native exact query omitted/duplicated a requested pair")
            relevant.extend(pair_records)
        pair_records = [{key: pair[key] for key in (
            "occurrence_a", "occurrence_b", "body_a", "body_b", "interfering",
            "minimum_clearance_mm", "overlap_volume_mm3") if key in pair} for pair in relevant]
        record = {"translation_mm": offset, "stationary_occurrence_id": obstacle,
                  "exact": True}
        record.update({"pair": pair_records[0]} if len(moving) == 1 else {"pairs": pair_records})
        samples[key] = record
        for pair in pair_records:
            if separation(pair)[1]:
                collisions.append({"translation_mm": offset, "stationary_occurrence_id": obstacle,
                                   "exact": True, "pair": pair})
        return record

    def waypoint(segment, position):
        records = [sample(segment, position, obstacle) for obstacle in fixed]
        distances = [sample_separation(record)[0] for record in records]
        clear = not any(sample_separation(record)[1] for record in records)
        waypoint_records.append({"segment": segment["id"], "position_mm": position,
                                 "translation_mm": translation(segment, position),
                                 "all_retained_stationary_occurrences_checked": True,
                                 "exact_pair_count": len(records) * len(moving), "no_volumetric_interference": clear,
                                 "minimum_clearance_mm": min(distances)})
        print(f"{spec['id']} {segment['id']} {position:g} mm: {len(records) * len(moving)} exact pairs, overlap-free={clear}", flush=True)
        return clear

    def visit(segment, low, high, obstacle):
        midpoint = (low + high) / 2
        record = sample(segment, midpoint, obstacle, for_interval=True)
        distance, collision = sample_separation(record) if record is not None else (None, False)
        bound = distance - margin - (high - low) / 2 if distance is not None else None
        reason = ("query_budget_exhausted" if record is None else "native_interference" if collision
                  else "positive_translation_bound" if bound > 0 else "insufficient_bound")
        if reason == "insufficient_bound" and high - low > minimum_width:
            visit(segment, low, midpoint, obstacle)
            visit(segment, midpoint, high, obstacle)
            return
        intervals.append({"segment": segment["id"], "interval_mm": [low, high],
                          "midpoint_mm": midpoint, "stationary_occurrence_id": obstacle,
                          "certified": reason == "positive_translation_bound", "reason": reason,
                          "positive_clearance_lower_bound_mm": bound})

    error = None
    scout_passed = True
    try:
        # Invalid hypotheses stop before costly refinement and remaining scouts.
        for segment in spec["segments"]:
            for position in segment["scouts"]:
                if not waypoint(segment, position):
                    scout_passed = False
                    break
            if not scout_passed:
                break
        if scout_passed:
            for segment in spec["segments"]:
                for position in segment["waypoints"]:
                    if not waypoint(segment, position):
                        scout_passed = False
                        break
                if not scout_passed:
                    break
        if scout_passed:
            for obstacle in fixed:
                for segment in spec["segments"]:
                    visit(segment, 0, segment["length"], obstacle)
                if collisions:
                    break
                print(f"{spec['id']} bounded intervals: stationary {obstacle}, {len(samples) * len(moving)} exact queries", flush=True)
    except BaseException as exception:
        error = exception
        raise
    finally:
        if not client._closed and client._process.poll() is None:
            try:
                pose([0, 0, 0])
            except Exception as restore_error:
                if error is None:
                    raise
                error.add_note(f"Isolated trial pose restoration failed: {restore_error}")
    segment_results = []
    for segment in spec["segments"]:
        scoped = [record for record in intervals if record["segment"] == segment["id"]]
        checked_obstacles = {record["stationary_occurrence_id"] for record in scoped}
        if checked_obstacles != set(fixed):
            certified, unresolved = [], [[0, segment["length"]]]
        else:
            certified, unresolved = available_ranges(scoped, segment["length"])
        segment_results.append({"id": segment["id"], "axis": "XYZ"[segment["axis"]],
                                "base_translation_mm": segment["base"], "interval_mm": [0, segment["length"]],
                                "certified_ranges_mm": certified, "unresolved_ranges_mm": unresolved,
                                "all_retained_stationary_occurrences_considered": checked_obstacles == set(fixed)})
    result = {"id": spec["id"], "moving_occurrence_ids": list(moving), "removed_occurrence_ids": list(spec["removed"]),
            "stationary_geometry": fixed_records, "stationary_occurrence_ids": fixed,
            "cassette_and_board_occurrences_retained": [identifier for identifier in (269, 272, 273, 281) if identifier in fixed],
            "cassette_and_board_occurrences_moving": [identifier for identifier in (269, 272, 273, 281) if identifier in moving],
            "scout_and_waypoint_scan_passed": scout_passed,
            "all_requested_waypoints_completed": scout_passed,
            "no_native_volumetric_interference_at_completed_waypoints": all(record["no_volumetric_interference"] for record in waypoint_records),
            "collisions": collisions, "waypoints": waypoint_records, "segments": segment_results,
            "intervals": intervals, "samples": list(samples.values()), "native_exact_query_count": len(samples) * len(moving),
            "cached_translation_obstacle_sample_count": len(samples),
            "native_exact_moving_stationary_pair_count": len(samples) * len(moving),
            "interval_query_count": interval_queries, "interval_query_budget": interval_budget,
            "numeric_margin_mm": margin, "minimum_refinement_interval_mm": minimum_width,
            "initial_seat_release_qualified": False, "native_trial_pose_restored": True,
            "internal_co_moving_pairs_excluded": len(moving) > 1, "co_moving_relative_transforms_unchanged": True,
            "real_fasteners_tools_latches_plugs_harness_or_handling_qualified": False}
    if len(moving) == 1:
        result["moving_occurrence_id"] = moving[0]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, default=REFIT / "service-access-validation.json")
    parser.add_argument("--timeout-seconds", type=float, default=120)
    parser.add_argument("--revision", default="S28", help="Reviewed saved-model revision binding")
    parser.add_argument("--expected-sha256", default=SOURCE_SHA, help="Reviewed canonical source hash")
    parser.add_argument("--expected-features", type=int, default=2589)
    parser.add_argument("--paths", nargs="+", choices=[spec["id"] for spec in PATHS],
                        help="Only inspect the named paths")
    parser.add_argument("--noninstalled-occurrence-ids", nargs="+", type=int, default=[179],
                        help="Explicit profile alternatives that are not installed, separate from removed service parts")
    parser.add_argument("--waypoints-only", action="store_true", help="Do not spend queries on continuous interval refinement")
    parser.add_argument("--interval-query-budget", type=int, default=400, help="Additional exact queries per path after required waypoints")
    args = parser.parse_args()
    require(args.interval_query_budget >= 0, "Interval query budget must be nonnegative")
    root = args.root.resolve()
    source = root / "Roller-300.nbcad"
    original = source.read_bytes()
    require(hashlib.sha256(original).hexdigest() == args.expected_sha256, "Canonical source changed; rebind after review")
    with zipfile.ZipFile(source) as archive:
        require(archive.testzip() is None, "Native container CRC failed")
        manifest = json.loads(archive.read("manifest.json"))
        raw = archive.read(manifest["model"]).decode("utf-8")
    model = json.loads(raw)
    structure = model["assembly"]["component_structure"]
    occurrences = structure["occurrences"]
    by_id = {occurrence["id"]: occurrence for occurrence in occurrences}
    require(set(args.noninstalled_occurrence_ids).issubset(by_id), "A noninstalled occurrence ID does not exist")
    all_moving = {identifier for spec in PATHS for identifier in moving_ids(spec)}
    require(not set(args.noninstalled_occurrence_ids).intersection({86, 269, 272, 273, 281, *all_moving}),
            "Required full-chassis frame, cassette/board or moving geometry cannot be excluded")
    require(all(by_id[identifier]["local_pose"] == NEUTRAL for identifier in all_moving), "Moving saved poses are not neutral")
    selected_paths = [spec for spec in PATHS if args.paths is None or spec["id"] in args.paths]
    interval_budget = 0 if args.waypoints_only else args.interval_query_budget
    results = []
    output = (root / args.output).resolve()
    require(output.is_relative_to((root / REFIT).resolve()), "Output must remain in the owned current refit directory")

    def checkpoint(complete):
        require(source.read_bytes() == original, "Canonical source changed during isolated inspection")
        result = {"schema_version": 1, "revision": args.revision, "source": "Roller-300.nbcad", "source_sha256": args.expected_sha256,
                  "checked_at_utc": datetime.now(timezone.utc).isoformat(), "native_executable": str(executable),
                  "native_executable_sha256": executable_sha, "features": args.expected_features, "feature_errors": 0,
                  "native_named_views": len(model["views"]), "native_active_body_count": metrics["body_count"],
                  "native_active_body_ids": sorted(active_bodies), "paths": results,
                  "noninstalled_occurrence_ids": args.noninstalled_occurrence_ids,
                  "requested_paths": [spec["id"] for spec in selected_paths], "inspection_complete": complete,
                  "method": "All-retained exact waypoint pairs and bounded adaptive native midpoint separation minus numeric margin/translation radius",
                  "canonical_saved_file_unchanged": True, "shared_desktop_modified": False,
                  "all_completed_trial_poses_restored": True, "complete_service_or_harness_qualified": False, "physical_fit": False,
                  "scope": "Rigid nominal service routes with every active occurrence retained except explicit service removals/noninstalled profile alternatives. Cassette references translate together; their intentional internal reference intersections are excluded. Positive separation intervals are bounded; seating contacts, actual board stacks, fastener release, tools, plugs and flexible harness remain unqualified."}
        temporary = output.with_suffix(output.suffix + ".tmp")
        temporary.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        temporary.replace(output)
        return result

    print(f"Loading unchanged saved {args.revision} into isolated native helper; shared desktop untouched.", flush=True)
    with NativeCadClient(timeout_seconds=args.timeout_seconds) as client:
        executable = Path(client._process.args[0])
        executable_sha = hashlib.sha256(executable.read_bytes()).hexdigest()
        loaded = checked(client, "cad_load_project_model", {"model_json": raw})
        features = loaded["document"]["features"]
        require(len(features) == args.expected_features and all(feature["status"]["state"] == "ok" for feature in features), "Native replay feature check failed")
        del loaded
        metrics = checked(client, "cad_compare_solids")
        require(metrics["error_count"] == 0, "Native scene has body errors")
        active_bodies = {body["id"] for body in metrics["bodies"]}
        definitions = {definition["id"]: definition for definition in structure["definitions"]}
        for spec in selected_paths:
            moving = moving_ids(spec)
            fixed = [{"occurrence_id": occurrence["id"], "name": occurrence["name"],
                      "body_ids": definitions[occurrence["component_id"]]["body_ids"]}
                     for occurrence in occurrences
                     if occurrence["id"] not in {*moving, *spec["removed"], *args.noninstalled_occurrence_ids}
                     and active_bodies.intersection(definitions[occurrence["component_id"]]["body_ids"])]
            require({269, 272, 273, 281}.issubset({record["occurrence_id"] for record in fixed} | set(moving)), "Cassette/board scope is incomplete")
            print(f"Starting {spec['id']} with {len(fixed)} retained stationary occurrences.", flush=True)
            results.append(inspect_path(client, spec, fixed, .01, .15625, interval_budget))
            checkpoint(False)
    result = checkpoint(True)
    print(json.dumps({"output": str(output), "source_sha256": args.expected_sha256,
        "paths": [{"id": path["id"], "scout_and_waypoint_scan_passed": path["scout_and_waypoint_scan_passed"],
                   "native_exact_query_count": path["native_exact_query_count"], "collision_count": len(path["collisions"]),
                   "segments": path["segments"]} for path in results]}, separators=(",", ":")))


if __name__ == "__main__":
    main()
