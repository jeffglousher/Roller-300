"""Inspect current rigid drive routes in an isolated installed CAD helper.

The desktop and canonical file remain unchanged. Exact external pairs exclude
deliberate overlaps within a co-moving input module. A collision scout may omit
far pairs and can reject a route, but cannot qualify a complete clear route.

Native scene box filtering uses a 0.1 mm pad only to reduce scout cost. A
future co-moving component optimization must handle the existing custom
servo/bearing/pulley occurrences as well as promoted bodies; absorbing only
promoted roots would leave duplicate instances of those custom components.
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
from validate_service_access import checked, require, separation


NEUTRAL = {"translation": [0, 0, 0], "rotation": [0, 0, 0, 1]}
CASSETTE = {269, 272, 273, 281}
UNSELECTED_CONNECTOR_REFERENCES = {286: 825, 287: 826, 288: 827, 289: 828, 290: 829}


def inspect_input(client, side, bodies, by_body, stationary, offsets, scout, native_bounds=None):
    moving = [by_body[body] for body in bodies]
    require(len(set(moving)) == len(bodies), "Input bodies do not map to distinct occurrences")
    require(set(moving).isdisjoint(record["occurrence_id"] for record in stationary),
            "Moving/fixed scopes overlap")
    records, collisions, complete, native_calls = [], [], True, 0
    skipped_bounds_total = 0
    error = None
    try:
        for offset in offsets:
            pose = {"translation": offset, "rotation": [0, 0, 0, 1]}
            for identifier in moving:
                actual = checked(client, "assembly_set_occurrence_pose", {
                    "occurrence_id": identifier, "local_pose": pose})
                occurrence = next(item for item in actual["component_structure"]["occurrences"]
                                  if item["id"] == identifier)
                require(occurrence["local_pose"] == pose, "Native input pose mismatch")
            pairs, stopped, skipped_bounds = [], False, 0
            for body, identifier in zip(bodies, moving):
                for obstacle in stationary:
                    if scout and native_bounds is not None:
                        moving_box = native_bounds[body]
                        fixed_boxes = [native_bounds[fixed_body] for fixed_body in obstacle["body_ids"]
                                       if fixed_body in native_bounds]
                        # A padded native scene box is only a cheap collision
                        # scout filter. It never certifies a route or exact
                        # separation, and no meshes/BReps are computed here.
                        if fixed_boxes and all(any(
                            moving_box["bbox_max"][axis] + offset[axis] + 0.1 < fixed_box["bbox_min"][axis]
                            or fixed_box["bbox_max"][axis] + 0.1 < moving_box["bbox_min"][axis] + offset[axis]
                            for axis in range(3)) for fixed_box in fixed_boxes):
                            skipped_bounds += 1
                            skipped_bounds_total += 1
                            continue
                    fixed_id = obstacle["occurrence_id"]
                    reply = checked(client, "assembly_interference_check", {
                        "occurrence_ids": [identifier, fixed_id],
                        "clearance_threshold_mm": 0 if scout else 1000})
                    native_calls += 1
                    require(reply.get("exact") is True, "Native query was not exact")
                    relevant = [pair for pair in reply.get("pairs", [])
                                if {pair.get("occurrence_a"), pair.get("occurrence_b")}
                                == {identifier, fixed_id}]
                    require(len(relevant) <= 1 if scout else len(relevant) == 1,
                            "Native external pair omitted or duplicated")
                    for pair in relevant:
                        separation(pair)
                        pairs.append(pair)
                        if separation(pair)[1]:
                            collisions.append({"translation_mm": offset, "pair": pair})
                            stopped = True
                    if stopped:
                        break
                if stopped:
                    break
            expected_count = len(moving) * len(stationary)
            covered = len(pairs) == expected_count
            records.append({"translation_mm": offset, "pairs": pairs,
                            "native_scene_box_scout_skipped_pairs": skipped_bounds,
                            "expected_external_pair_count": expected_count,
                            "all_external_pairs_present": covered,
                            "no_native_volumetric_interference": not stopped})
            print(f"{side} input {offset}: {len(pairs)}/{expected_count} exact pairs, "
                  f"collision={stopped}", flush=True)
            if stopped:
                complete = False
                break
    except BaseException as exception:
        error = exception
        raise
    finally:
        if not client._closed and client._process.poll() is None:
            try:
                for identifier in moving:
                    actual = checked(client, "assembly_set_occurrence_pose", {
                        "occurrence_id": identifier, "local_pose": NEUTRAL})
                    occurrence = next(item for item in actual["component_structure"]["occurrences"]
                                      if item["id"] == identifier)
                    require(occurrence["local_pose"] == NEUTRAL, "Trial restoration mismatch")
            except Exception as restore_error:
                if error is None:
                    raise
                error.add_note(f"Isolated trial restoration also failed: {restore_error}")
    return {"side": side, "moving_body_ids": bodies, "moving_occurrence_ids": moving,
            "stationary_geometry": stationary, "samples": records, "collisions": collisions,
            "native_exact_query_count": native_calls,
            "native_scene_box_scout_skipped_pairs": skipped_bounds_total,
            "native_scene_box_scout_padding_mm": 0.1 if native_bounds is not None else None,
            "complete_requested_waypoints": complete,
            "all_requested_external_waypoint_pairs_present": complete and not scout,
            "collision_scout_only": scout, "poses_restored": True,
            "continuous_path_qualified": False,
            "closed_belt_real_clamps_tools_wiring_or_handling_qualified": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--expected-features", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True,
                        help="Owned evidence destination; never the canonical CAD file")
    parser.add_argument("--side", choices=["left", "right", "both"], default="both")
    parser.add_argument("--forward-mm", type=float, default=0,
                        help="Try forward +X movement before the +Z lift")
    parser.add_argument("--heights-mm", type=float, nargs="+", default=[0, 1, 5, 10, 20, 40, 80, 140])
    parser.add_argument("--focus-cassette-and-frame", action="store_true",
                        help="Scope only frame/P08/board pairs; never qualify full chassis")
    parser.add_argument("--collision-scout-only", action="store_true",
                        help="Reject actual overlaps quickly; omitted far pairs remain unqualified")
    parser.add_argument("--native-box-scout-filter", action="store_true",
                        help="Only with collision scout: skip native scene boxes separated by 0.1 mm")
    parser.add_argument("--timeout-seconds", type=float, default=300)
    args = parser.parse_args()
    require(math.isfinite(args.forward_mm) and args.forward_mm >= 0
            and all(math.isfinite(height) and height >= 0 for height in args.heights_mm),
            "Trial translations must be finite and nonnegative")
    require(args.expected_features > 0, "Expected native feature count must be positive")
    require(not args.native_box_scout_filter or args.collision_scout_only,
            "Native box filtering is allowed only for an unqualified collision scout")
    root = args.root.resolve()
    source = root / "Roller-300.nbcad"
    original = source.read_bytes()
    require(hashlib.sha256(original).hexdigest() == args.expected_sha256, "Canonical binding changed")
    require(args.output.resolve() != source.resolve(), "Evidence cannot replace canonical CAD")
    with zipfile.ZipFile(source) as archive:
        require(archive.testzip() is None, "Native archive CRC failed")
        raw = archive.read("model.json").decode("utf-8")
    model = json.loads(raw)
    parameters = json.loads((root / "parameters.json").read_text(encoding="utf-8"))
    structure = model["assembly"]["component_structure"]
    definitions = {definition["id"]: definition for definition in structure["definitions"]}
    by_body = {body: occurrence["id"] for occurrence in structure["occurrences"]
               for body in definitions[occurrence["component_id"]]["body_ids"]}
    by_id = {occurrence["id"]: occurrence for occurrence in structure["occurrences"]}
    unselected = set()
    for occurrence_id, body_id in UNSELECTED_CONNECTOR_REFERENCES.items():
        occurrence = by_id.get(occurrence_id)
        if occurrence is None:
            continue
        require(occurrence["name"].startswith("HOLD ")
                and "unselected/unmounted" in occurrence["name"]
                and definitions[occurrence["component_id"]]["body_ids"] == [body_id],
                "Unselected reference identity changed; review service exclusions")
        unselected.add(occurrence_id)
    results = []
    print(f"Loading {args.revision} into isolated installed-native helper.", flush=True)
    with NativeCadClient(timeout_seconds=args.timeout_seconds) as client:
        executable = Path(client._process.args[0])
        executable_sha = hashlib.sha256(executable.read_bytes()).hexdigest()
        loaded = checked(client, "cad_load_project_model", {"model_json": raw})
        features = loaded["document"]["features"]
        require(len(features) == args.expected_features
                and all(feature["status"]["state"] == "ok" for feature in features),
                "Native replay feature check failed")
        del loaded
        metrics = checked(client, "cad_compare_solids")
        require(metrics["error_count"] == 0, "Native scene contains body errors")
        active = {record["id"] for record in metrics["bodies"]}
        sides = ["left", "right"] if args.side == "both" else [args.side]
        for side in sides:
            suffix = "L" if side == "left" else "R"
            bodies = parameters["assembly_parts"][f"input moving bodies {suffix}"]
            require(set(bodies).issubset(active), "An input body is inactive")
            moving = {by_body[body] for body in bodies}
            require(all(by_id[identifier]["local_pose"] == NEUTRAL for identifier in moving),
                    "Moving saved poses are not neutral")
            removed = {265, 279, 275 if side == "left" else 277,
                       by_body[11 if side == "left" else 28]}
            fixed = [{"occurrence_id": occurrence["id"], "name": occurrence["name"],
                      "body_ids": definitions[occurrence["component_id"]]["body_ids"]}
                     for occurrence in structure["occurrences"]
                     if occurrence["id"] not in moving | removed | {179} | unselected
                     and active.intersection(definitions[occurrence["component_id"]]["body_ids"])
                     and (not args.focus_cassette_and_frame
                          or occurrence["id"] in CASSETTE | {86})]
            require(CASSETTE.issubset(record["occurrence_id"] for record in fixed),
                    "Cassette/board references must remain installed")
            forward = sorted({0, args.forward_mm / 3, 2 * args.forward_mm / 3, args.forward_mm})
            offsets = [[position, 0, 0] for position in forward]
            offsets += [[args.forward_mm, 0, height] for height in args.heights_mm
                        if [args.forward_mm, 0, height] not in offsets]
            record = inspect_input(client, side, bodies, by_body, fixed, offsets,
                                   args.collision_scout_only,
                                   {body["id"]: body for body in metrics["bodies"]}
                                   if args.native_box_scout_filter else None)
            record.update({"removed_occurrence_ids": sorted(removed),
                           "noninstalled_occurrence_ids": [179],
                           "unselected_unmounted_reference_occurrence_ids": sorted(unselected),
                           "stationary_occurrence_count": len(fixed),
                           "Pi_USB_reservations_unplugged_before_right_input": side == "right",
                           "all_retained_active_occurrences_considered": not args.focus_cassette_and_frame})
            results.append(record)
    require(source.read_bytes() == original, "Canonical changed during isolated inspection")
    output = {"schema_version": 1, "revision": args.revision, "source": "Roller-300.nbcad",
              "source_sha256": args.expected_sha256, "features": args.expected_features,
              "feature_errors": 0, "native_named_views": len(model["views"]),
              "checked_at_utc": datetime.now(timezone.utc).isoformat(),
              "native_executable": str(executable), "native_executable_sha256": executable_sha,
              "method": ("Native exact near-pair collision scout with padded native scene box filtering; "
                         "omitted far pairs and inter-waypoint travel unqualified"
                         if args.native_box_scout_filter else
                         "Native exact external pairs, co-moving input module; sampled routes only"),
              "collision_scout_only": args.collision_scout_only,
              "canonical_saved_file_unchanged": True, "shared_desktop_modified": False,
              "complete_drive_service_qualified": False, "physical_fit": False,
              "scope": "Rigid bodies only. Closed belt is released/noninstalled before movement. "
                       "Clamps, real tools, complete servo/cable, wiring and physical handling remain open.",
              "paths": results}
    args.output.resolve().parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.output),
                      "paths": [{"side": path["side"], "collisions": len(path["collisions"]),
                                 "native_queries": path["native_exact_query_count"]}
                                for path in results]}), flush=True)


if __name__ == "__main__":
    main()
