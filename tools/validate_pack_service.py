"""Inspect pack-only +Z removal against the retained cradle in installed CAD.

Uses one owned headless helper, never a desktop or a saved trial. Exact samples
can establish interference; positive midpoint distance minus numeric margin and
translation radius can certify an interval. Seating/sliding contact remains
unresolved when that bound is not positive. The independent internal pair is
composed with unchanged source-bound external pack pairs. Complete pack service,
straps, leads, connectors and physical handling remain unqualified.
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
from validate_cradle_service import joined, complement


SOURCE_SHA = "2e15fcb972cdf90dc135bb7d0405ebadcc3e8537787cdd72a1507b3c0b9d9747"
PACK, CRADLE = 285, 283
PACK_BODY, CRADLE_BODY = 689, 664
MARGIN_MM, MINIMUM_INTERVAL_MM = .01, .15625
REFIT = Path("design/interior-refit-2026-10-10")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def native_pair(reply):
    require(reply.get("exact") is True, "Pack/cradle query must use exact native geometry")
    pairs = reply.get("pairs", [])
    require(len(pairs) == 1, "Pack/cradle query must contain exactly one pair")
    pair = pairs[0]
    require({pair.get("occurrence_a"), pair.get("occurrence_b")} == {PACK, CRADLE},
            "Pack/cradle query has unexpected occurrences")
    bodies = {PACK: PACK_BODY, CRADLE: CRADLE_BODY}
    require(all(pair.get(f"body_{side}") == bodies[pair[f"occurrence_{side}"]] for side in ("a", "b")),
            "Pack/cradle query has unexpected bodies")
    require(all(type(pair.get(field)) in (int, float) and math.isfinite(pair[field]) and pair[field] >= 0
                for field in ("minimum_clearance_mm", "overlap_volume_mm3")) and
            type(pair.get("interfering")) is bool, "Pack/cradle distance or volume is invalid")
    return pair


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-sha256", default=SOURCE_SHA)
    parser.add_argument("--expected-features", type=int, default=2589)
    parser.add_argument("--revision", default="S28")
    parser.add_argument("--lift-mm", type=float, default=140)
    parser.add_argument("--timeout-seconds", type=float, default=180)
    args = parser.parse_args()
    require(math.isfinite(args.lift_mm) and args.lift_mm > 0, "Lift range must be finite and positive")
    root = args.root.resolve()
    output = (root / args.output).resolve()
    require(output.is_relative_to((root / REFIT).resolve()), "Output must remain in the owned current refit directory")
    source = root / "Roller-300.nbcad"
    original = source.read_bytes()
    require(hashlib.sha256(original).hexdigest() == args.expected_sha256, "Canonical model changed; rebind first")
    with zipfile.ZipFile(source) as archive:
        require(archive.testzip() is None, "Canonical native container CRC failed")
        raw = archive.read("model.json").decode("utf-8")
    model = json.loads(raw)
    structure = model["assembly"]["component_structure"]
    occurrences = {item["id"]: item for item in structure["occurrences"]}
    definitions = {item["id"]: item for item in structure["definitions"]}
    poses = {oid: occurrences[oid]["local_pose"] for oid in (PACK, CRADLE)}
    neutral = {"translation": [0, 0, 0], "rotation": [0, 0, 0, 1]}
    require(all(pose == neutral for pose in poses.values()), "Pack and cradle must have neutral saved poses")
    require(definitions[occurrences[PACK]["component_id"]]["body_ids"] == [PACK_BODY] and
            definitions[occurrences[CRADLE]["component_id"]]["body_ids"] == [CRADLE_BODY],
            "Pack/cradle definitions changed")
    external_path = root / REFIT / "cradle-service-clearance.json"
    external_bytes = external_path.read_bytes()
    external = json.loads(external_bytes)
    require(external.get("source_sha256") == args.expected_sha256 and external.get("revision") == args.revision and
            external.get("features") == args.expected_features and external.get("feature_errors") == 0 and
            external.get("moving_occurrence_ids") == [CRADLE, PACK] and external.get("removed_occurrence_ids") == [265] and
            external.get("all_retained_active_occurrences_checked") is True and
            external.get("native_trial_poses_restored") is True and external.get("canonical_saved_file_unchanged") is True,
            "External certificate must bind the same source, pack translation and hatch-only service scope")
    samples, intervals = {}, []
    restored = False
    print(f"Loading saved {args.revision}; isolated native pack-only check, desktop untouched.", flush=True)
    with NativeCadClient(timeout_seconds=args.timeout_seconds) as client:
        executable = Path(client._process.args[0])
        executable_sha = hashlib.sha256(executable.read_bytes()).hexdigest()
        loaded = client.call("cad_load_project_model", {"model_json": raw})
        features = loaded["document"]["features"]
        require(len(features) == args.expected_features and all(item["status"]["state"] == "ok" for item in features),
                "Fresh native replay has unexpected feature count/errors")
        del loaded
        metrics = client.call("cad_compare_solids")
        require(metrics.get("error_count") == 0 and
                {PACK_BODY, CRADLE_BODY} <= {body["id"] for body in metrics["bodies"]},
                "Pack/cradle native bodies are unavailable")
        active = {body["id"] for body in metrics["bodies"]}
        require(active == set(external["native_active_body_ids"]), "External certificate native active-body scope differs")
        external_fixed = set(external["stationary_occurrence_ids"])
        expected_external = {oid for oid, occurrence in occurrences.items() if oid not in {CRADLE, PACK, 265} and
            active.intersection(definitions[occurrence["component_id"]]["body_ids"])}
        require(len(expected_external) == 68 and external_fixed == expected_external,
                "External certificate retained occurrence scope differs")

        def set_pack_pose(pose):
            reply = client.call("assembly_set_occurrence_pose", {"occurrence_id": PACK, "local_pose": pose})
            actual = {item["id"]: item["local_pose"] for item in reply["component_structure"]["occurrences"]}
            require(actual[PACK] == pose and actual[CRADLE] == poses[CRADLE],
                    "Native pack pose did not apply or stationary cradle moved")

        def sample(offset):
            if offset not in samples:
                set_pack_pose({"translation": [0, 0, offset], "rotation": [0, 0, 0, 1]})
                pair = native_pair(client.call("assembly_interference_check", {
                    "occurrence_ids": [PACK, CRADLE], "clearance_threshold_mm": 1000}))
                samples[offset] = {"z_mm": offset, "exact": True, "pair": pair}
                if pair["interfering"] or pair["overlap_volume_mm3"] != 0:
                    print(f"INTERFERENCE at pack Z+{offset:g}: {pair['overlap_volume_mm3']:g} mm3", flush=True)
            return samples[offset]["pair"]

        def visit(low, high):
            midpoint = (low + high) / 2
            pair = sample(midpoint)
            bound = pair["minimum_clearance_mm"] - MARGIN_MM - (high - low) / 2
            overlap = pair["interfering"] or pair["overlap_volume_mm3"] != 0
            passed = not overlap and bound > 0
            if not passed and not overlap and high - low > MINIMUM_INTERVAL_MM:
                visit(low, midpoint)
                visit(midpoint, high)
                return
            intervals.append({"range_z_mm": [low, high], "midpoint_z_mm": midpoint,
                              "certified": passed,
                              "reason": "native_interference" if overlap else
                                        "positive_translation_bound" if passed else "insufficient_bound",
                              "positive_clearance_lower_bound_mm": bound})

        failure = None
        try:
            explicit_offsets = sorted({0, args.lift_mm, *[offset for offset in
                (.1, .5, 1, 2, 4, 6, 8, 9, 10, 12, 20) if offset < args.lift_mm]})
            for offset in explicit_offsets:
                pair = sample(offset)
                print(f"Pack Z+{offset:g}: distance {pair['minimum_clearance_mm']:g} mm; overlap {pair['overlap_volume_mm3']:g} mm3", flush=True)
            visit(0, min(20, args.lift_mm))
            if args.lift_mm > 20:
                visit(20, args.lift_mm)
        except BaseException as error:
            failure = error
            raise
        finally:
            if not client._closed and client._process.poll() is None:
                try:
                    set_pack_pose(poses[PACK])
                    restored = True
                except Exception as restore_error:
                    if failure is None:
                        raise
                    failure.add_note(f"Owned-helper pose restoration failed: {restore_error}")
        require(restored, "Native trial pose restoration was not verified")
        certified = joined([item["range_z_mm"] for item in intervals if item["certified"]])
        unresolved = joined([item["range_z_mm"] for item in intervals if not item["certified"]])
        combined = joined([[max(left[0], right[0]), min(left[1], right[1])]
                           for left in certified for right in external["certified_ranges_z_mm"]
                           if max(left[0], right[0]) < min(left[1], right[1])])
        result = {"schema_version": 1, "revision": args.revision, "source": "Roller-300.nbcad",
            "source_sha256": args.expected_sha256, "checked_at_utc": datetime.now(timezone.utc).isoformat(),
            "native_executable": str(executable), "native_executable_sha256": executable_sha,
            "features": args.expected_features, "feature_errors": 0, "native_named_views": len(model["views"]),
            "native_active_body_count": metrics["body_count"], "native_active_body_ids": sorted(active),
            "moving_occurrence_ids": [PACK], "stationary_occurrence_ids": [CRADLE],
            "moving_body_ids": [PACK_BODY], "stationary_body_ids": [CRADLE_BODY],
            "range_z_mm": [0, args.lift_mm], "explicit_sample_offsets_z_mm": explicit_offsets,
            "numeric_margin_mm": MARGIN_MM, "minimum_refinement_interval_mm": MINIMUM_INTERVAL_MM,
            "method": "Exact native samples; positive midpoint separation minus margin and pure-Z translation radius",
            "samples": [samples[offset] for offset in sorted(samples)], "terminal_intervals": intervals,
            "certified_ranges_z_mm": certified, "unresolved_ranges_z_mm": unresolved,
            "sampled_interference_offsets_z_mm": [offset for offset, entry in sorted(samples.items())
                if entry["pair"]["interfering"] or entry["pair"]["overlap_volume_mm3"] != 0],
            "native_trial_poses_restored": restored, "stationary_cradle_pose_unchanged": True,
            "canonical_saved_file_unchanged": source.read_bytes() == original,
            "shared_desktop_modified": False,
            "all_retained_active_occurrences_checked": False, "initial_contact_release_qualified": False,
            "complete_pack_service_path_qualified": False, "physical_fit": False, "powered_test": False,
            "scope": "Internal rigid pack-only lift against the retained cradle, composed with source-bound external pack pairs over their common certified range. The 32x65x25 mm pack is an unselected allocation. Straps, leads, connectors, hands and tools are outside this rigid check.",
            "combined_rigid_pack_certificate": {
                "external_certificate": {"path": (REFIT / "cradle-service-clearance.json").as_posix(),
                    "sha256": hashlib.sha256(external_bytes).hexdigest(), "source_sha256": args.expected_sha256,
                    "moving_pack_occurrence_id": PACK, "stationary_occurrence_ids": sorted(external_fixed),
                    "certified_ranges_z_mm": external["certified_ranges_z_mm"]},
                "moving_occurrence_ids": [PACK], "stationary_occurrence_ids": sorted(external_fixed | {CRADLE}),
                "removed_occurrence_ids": [265], "range_z_mm": [0, args.lift_mm],
                "certified_ranges_z_mm": combined,
                "unresolved_ranges_z_mm": complement(combined, 0, args.lift_mm),
                "pack_world_translation_matches_external_pairs": True,
                "stationary_cradle_checked_independently": True, "initial_contact_release_qualified": False,
                "complete_pack_service_path_qualified": False,
                "composition_basis": "Every external pair involving pack285 has the same pure +Z world translation and the same stationary obstacle as the cradle certificate. This run independently adds pack285 against stationary cradle283; common positive-clearance ranges are intersected."},
            "service_preconditions": "Actual service requires the hatch open, every pack lead disconnected and straps released; these handling actions are not modeled.",
            "limitations": ["Zero distance is contact, not a positive-clearance certificate. Unresolved intervals remain sample-only even when every sampled overlap volume is zero.",
                            "External pack pairs are reused only with identical source, world translation and retained obstacles; the newly stationary cradle interface is independently checked.",
                            "No product-specific battery dimensions, tolerance, leads, restraint or physical fit are qualified."]}
    require(result["canonical_saved_file_unchanged"], "Canonical model changed during inspection")
    require(external_path.read_bytes() == external_bytes, "External certificate changed during inspection")
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(output.suffix + ".tmp")
    temporary.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    temporary.replace(output)
    print(json.dumps({"output": str(output), "exact_samples": len(samples),
                      "certified_ranges_z_mm": certified, "unresolved_ranges_z_mm": unresolved,
                      "combined_certified_ranges_z_mm": combined,
                      "interference_offsets_z_mm": result["sampled_interference_offsets_z_mm"]}), flush=True)


if __name__ == "__main__":
    main()
