"""Qualify a source-bound rigid cradle lift in an isolated installed CAD helper.

Loads the saved native project without editing its payload or saving the trial
document. Uses exact native separation at interval midpoints and a conservative
translation bound. Initial seating contact may remain unresolved. No desktop,
printed fit, flexible harness or complete-chassis path is qualified.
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

SOURCE_SHA = "2e15fcb972cdf90dc135bb7d0405ebadcc3e8537787cdd72a1507b3c0b9d9747"
MOVING = (283, 285)
FIXED = (86, 275, 277, 279)


def joined(intervals):
    result = []
    for low, high in sorted(intervals):
        if result and low <= result[-1][1]:
            result[-1][1] = max(high, result[-1][1])
        else:
            result.append([low, high])
    return result


def complement(intervals, low=0, high=140):
    result = []
    cursor = low
    for start, end in joined(intervals):
        if cursor < start:
            result.append([cursor, start])
        cursor = max(cursor, end)
    if cursor < high:
        result.append([cursor, high])
    return result


def qualify_interval(low, high, pairs, margin, fixed=FIXED):
    """Positive distance minus uncertainty must exceed maximum translation."""
    expected = {frozenset((moving, obstacle)) for moving in MOVING for obstacle in fixed}
    found = {}
    for pair in pairs:
        key = frozenset((pair.get("occurrence_a"), pair.get("occurrence_b")))
        if key in expected:
            if key in found:
                raise ValueError("Duplicate native pair")
            found[key] = pair
    if set(found) != expected:
        return False, "missing_pair", None
    distances = []
    for pair in found.values():
        distance = pair.get("minimum_clearance_mm")
        volume = pair.get("overlap_volume_mm3")
        if (type(distance) not in (int, float) or not math.isfinite(distance) or distance < 0
                or type(volume) not in (int, float) or not math.isfinite(volume) or volume < 0):
            return False, "invalid_distance_or_volume", None
        if pair.get("interfering") is not False or volume != 0:
            return False, "native_interference", None
        distances.append(distance)
    bound = min(distances) - margin - (high - low) / 2
    return bound > 0, "positive_translation_bound" if bound > 0 else "insufficient_bound", bound


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, required=True, help="Current compiled JSON result")
    parser.add_argument("--timeout-seconds", type=float, default=120)
    parser.add_argument("--revision", default="S28", help="Reviewed saved-model revision binding")
    parser.add_argument("--expected-sha256", default=SOURCE_SHA, help="Reviewed canonical source hash")
    parser.add_argument("--expected-features", type=int, default=2589)
    parser.add_argument("--all-retained", action=argparse.BooleanOptionalAction, default=True,
                        help="Check every retained active occurrence; --no-all-retained explicitly limits the scope to four obstacles")
    parser.add_argument("--removed-occurrence-ids", nargs="+", type=int,
                        default=[265],
                        help="Actual service removals; use 265 alone to keep the cassette and boards installed")
    args = parser.parse_args()
    source = args.root / "Roller-300.nbcad"
    original = source.read_bytes()
    if hashlib.sha256(original).hexdigest() != args.expected_sha256:
        raise ValueError("Canonical model changed; review and rebind this check first")
    with zipfile.ZipFile(source) as archive:
        raw = archive.read("model.json").decode("utf-8")
    model = json.loads(raw)
    occurrences = model["assembly"]["component_structure"]["occurrences"]
    removed = set(args.removed_occurrence_ids)
    if removed.intersection(MOVING) or not removed.issubset({o["id"] for o in occurrences}):
        raise ValueError("Removed scope includes a moving or nonexistent occurrence")
    poses = {o["id"]: o["local_pose"] for o in occurrences if o["id"] in MOVING}
    if len(poses) != 2 or any(p != {"translation": [0, 0, 0], "rotation": [0, 0, 0, 1]} for p in poses.values()):
        raise ValueError("Moving definitions must retain neutral saved poses")
    numeric_margin = .01
    min_width = .15625
    intervals = []
    samples = {}
    print(f"Loading saved {args.revision} into isolated native CAD helper; desktop untouched.", flush=True)
    with NativeCadClient(timeout_seconds=args.timeout_seconds) as client:
        executable = Path(client._process.args[0])
        with executable.open("rb") as binary:
            executable_sha = hashlib.file_digest(binary, "sha256").hexdigest()
        loaded = client.call("cad_load_project_model", {"model_json": raw})
        features = loaded["document"]["features"]
        if len(features) != args.expected_features or any(f["status"]["state"] != "ok" for f in features):
            raise ValueError("Fresh native replay has unexpected feature status")
        del loaded
        metrics = client.call("cad_compare_solids")
        if metrics["error_count"] != 0:
            raise ValueError("Native scene reports errors")
        structure = model["assembly"]["component_structure"]
        active_bodies = {b["id"] for b in metrics["bodies"]}
        definitions = {d["id"]: d for d in structure["definitions"]}
        fixed = tuple(o["id"] for o in occurrences
                      if o["id"] not in {*MOVING, *removed}
                      and active_bodies.intersection(definitions[o["component_id"]]["body_ids"])) if args.all_retained else FIXED
        # Test changed cassette/board geometry first; all other scope is retained.
        fixed = tuple(sorted(fixed, key=lambda identifier: (identifier not in (269, 272, 273, 281), identifier)))
        stationary_records = [{"occurrence_id": o["id"], "name": o["name"],
                               "body_ids": definitions[o["component_id"]]["body_ids"]}
                              for o in occurrences if o["id"] in fixed]
        relative_check = client.call("assembly_interference_check", {
            "occurrence_ids": list(MOVING), "clearance_threshold_mm": 1000})
        relative_pairs = relative_check.get("pairs", [])
        if (relative_check.get("exact") is not True or len(relative_pairs) != 1
                or relative_pairs[0].get("interfering") is not False
                or relative_pairs[0].get("overlap_volume_mm3") != 0):
            raise ValueError("Co-moving cradle and pack have unexpected overlap")
        print("Fresh replay passed; exact interval checks started.", flush=True)
        current_offset = None

        def set_pose(identifier, pose):
            reply = client.call("assembly_set_occurrence_pose", {"occurrence_id": identifier, "local_pose": pose})
            actual = next(o for o in reply["component_structure"]["occurrences"] if o["id"] == identifier)
            if actual["local_pose"] != pose:
                raise ValueError("Native pose setter did not apply the requested pose")

        def sample(offset, identifier):
            nonlocal current_offset
            key = (offset, identifier)
            if key in samples:
                return samples[key]
            if current_offset != offset:
                for moving in MOVING:
                    set_pose(moving, {"translation": [0, 0, offset], "rotation": [0, 0, 0, 1]})
                current_offset = offset
            check = client.call("assembly_interference_check", {
                "occurrence_ids": [identifier, *MOVING], "clearance_threshold_mm": 1000})
            if check.get("exact") is not True:
                raise ValueError("Native check did not return exact geometry")
            pairs = [p for p in check["pairs"]
                     if p.get("occurrence_a") == identifier or p.get("occurrence_b") == identifier]
            samples[key] = pairs
            return pairs

        def visit(low, high, identifier):
            midpoint = (low + high) / 2
            pairs = sample(midpoint, identifier)
            passed, reason, bound = qualify_interval(low, high, pairs, numeric_margin, (identifier,))
            if not passed and reason == "insufficient_bound" and high - low > min_width:
                visit(low, midpoint, identifier)
                visit(midpoint, high, identifier)
                return
            intervals.append({"range_z_mm": [low, high], "midpoint_z_mm": midpoint,
                "stationary_occurrence_id": identifier,
                "certified": passed, "reason": reason, "positive_clearance_lower_bound_mm": bound})

        failed = None
        try:
            for identifier in fixed:
                visit(0, 140, identifier)
                unresolved_here = joined([interval["range_z_mm"] for interval in intervals
                                          if interval["stationary_occurrence_id"] == identifier
                                          and not interval["certified"]])
                print(f"Checked stationary occurrence {identifier} ({len(samples)} exact queries); unresolved Z {unresolved_here}", flush=True)
        except BaseException as error:
            failed = error
            raise
        finally:
            if not client._closed and client._process.poll() is None:
                try:
                    for identifier, pose in poses.items():
                        set_pose(identifier, pose)
                except Exception as restore_error:
                    if failed is None:
                        raise
                    failed.add_note(f"Isolated trial pose restoration also failed: {restore_error}")
        unresolved = joined([i["range_z_mm"] for i in intervals if not i["certified"]])
        result = {"revision": args.revision, "source": "Roller-300.nbcad", "source_sha256": args.expected_sha256,
            "checked_at_utc": datetime.now(timezone.utc).isoformat(),
            "native_executable": str(executable), "native_executable_sha256": executable_sha,
            "features": args.expected_features, "feature_errors": 0, "native_named_views": len(model["views"]),
            "native_active_body_count": metrics["body_count"],
            "native_active_body_ids": sorted(active_bodies),
            "method": "Exact native midpoint separation minus translation radius and numeric margin",
            "moving_occurrence_ids": list(MOVING), "stationary_occurrence_ids": list(fixed),
            "stationary_geometry": stationary_records, "all_retained_active_occurrences_checked": args.all_retained,
            "removed_occurrence_ids": sorted(removed), "co_moving_installed_check": relative_pairs,
            "co_moving_relative_transform_unchanged": True,
            "service_preconditions": f"Removed occurrence IDs: {','.join(map(str, sorted(removed)))}; nominal bare cradle and unselected battery allocation only",
            "cassette_and_board_occurrences_retained": all(identifier in fixed for identifier in (269, 272, 273, 281)),
            "numeric_margin_mm": numeric_margin, "minimum_refinement_interval_mm": min_width,
            "intervals": intervals, "certified_ranges_z_mm": complement(unresolved),
            "unresolved_ranges_z_mm": unresolved,
            "coverage_basis": "Intersection of the complete per-obstacle certified ranges; no native pair is omitted",
            "samples": [{"z_mm": key[0], "stationary_occurrence_id": key[1], "exact": True,
                         "pairs": pairs} for key, pairs in sorted(samples.items())],
            "initial_contact_release_qualified": False, "complete_chassis_or_harness_qualified": False,
            "native_trial_poses_restored": True, "canonical_saved_file_unchanged": source.read_bytes() == original,
            "physical_fit": False}
    if not result["canonical_saved_file_unchanged"]:
        raise ValueError("Canonical project changed during isolated inspection")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"certified_ranges_z_mm": result["certified_ranges_z_mm"],
        "unresolved_ranges_z_mm": result["unresolved_ranges_z_mm"], "native_midpoints": len(samples)}))


if __name__ == "__main__":
    main()
