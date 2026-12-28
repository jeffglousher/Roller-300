"""Validate the declared native union/subset proof for the current cassette only.

This reads exact native witnesses; it neither runs CAD nor promotes waypoint
coverage to continuous complete-chassis or physical service qualification.
"""

import hashlib
import json
import math

from bind_frame_drive_proofs import GEOMETRY_COLLECTIONS, encoded


RECORD_KIND = "Native composed cassette waypoint and changed-material certificate"
MOVING = {269: 505, 272: 540, 273: 541, 281: 663}
GUARDS = {275: 558, 277: 575}
POSITIONS = [0, 40, 80, 1, 5, 20, 60]
PADS = {
    "A04": ([2, 57.3, 150], [13, 62.7, 153]),
    "A05": ([11.5, 57.3, 150], [22.5, 62.7, 153]),
    "A03": ([-29, -73.5, 150], [-23, -62.5, 153]),
}
TOPOLOGY_COUNTS = {"faces", "edges", "mesh_positions", "mesh_indices"}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return hashlib.sha256(encoded(value)).hexdigest()


def same(a, b):
    return math.isclose(a, b, rel_tol=0, abs_tol=1e-10)


def clear(pair):
    distance, volume = pair["minimum_clearance_mm"], pair["overlap_volume_mm3"]
    need(type(distance) in (int, float) and math.isfinite(distance) and distance >= 0
         and type(volume) in (int, float) and math.isfinite(volume) and volume == 0
         and pair.get("interfering") is False, "Invalid or colliding native witness")
    return distance


def identity(pair, expected):
    """Body and occurrence must both refer to the registered queried scene."""
    actual = [(pair["body_" + side], pair["occurrence_" + side]) for side in ("a", "b")]
    need(all(type(value) is int for item in actual for value in item)
         and len(set(actual)) == 2 and set(actual) == set(expected),
         "Native queried body/occurrence identity differs")


def topology_counts(counts, empty=False):
    need(set(counts) == TOPOLOGY_COUNTS
         and all(type(v) is int and v >= 0 for v in counts.values())
         and (not empty or all(v == 0 for v in counts.values())),
         "Native topology counts are incomplete, invalid or nonempty")


def native_custody(custody, model, source_sha):
    need(custody["final_saved_native_source"]["source_sha256"] == source_sha,
         "Custody final source differs")
    h = custody["native_history_custody"]
    n = h["old_feature_count"]
    features = model["document"]["history"]["features"]
    need(h["identical_original_native_feature_prefix"] is True
         and len(features) == h["final_feature_count"]
         and digest(features[:n]) == h["original_native_feature_prefix_sha256"],
         "Original native feature prefix differs")
    operations = []
    for key in GEOMETRY_COLLECTIONS:
        record = h["native_geometry_metadata_prefixes"][key]
        current, old_count = model.get(key, []), record["old_record_count"]
        need(record["original_records_identical"] is True
             and len(current) == record["new_record_count"]
             and digest(current[:old_count]) == record["original_records_sha256"],
             "Original native geometry prefix differs: " + key)
        if key not in ("sketches", "datum_planes"):
            operations.extend({"collection": key, **row} for row in current[old_count:])
    need(operations == h["appended_native_geometry_operations"],
         "Appended native operations differ from custody")
    for operation in operations:
        if operation["collection"] == "extrudes":
            targets = set(operation["target_body_ids"])
            need(targets and targets <= {505, 558, 575}
                 and (operation["operation"] == "cut"
                      or operation["operation"] == "join" and targets == {505}),
                 "Unreviewed physical geometry mutation")
        else:
            need(operation["collection"] == "body_features"
                 and operation["type"] == "move_copy"
                 and operation["body_ids"] == [827] and operation["copy"] is False
                 and operation["translation"] == {"x": 0, "y": -2, "z": 0}
                 and operation["rotation"] == [0, 0, 0, 1],
                 "Unreviewed body mutation")
    need(h["assembly_identical"] is True and h["all_named_views_identical"] is True
         and digest(model["assembly"]) == h["assembly_metadata_sha256"]
         and digest(model["views"]) == h["named_views_metadata_sha256"],
         "Assembly or named-view custody differs")


def native_equality(equality, source_sha):
    need(equality["source_sha256"] == source_sha
         and equality["canonical_binding_verified"] is True
         and equality["full_body_equivalence"]["passed"] is True,
         "Final saved cassette equality is unbound")
    hashes = {equality["final_candidate_STEP_sha256"], equality["canonical_native_STEP_sha256"]}
    rows = equality["full_body_equivalence"]["checks"]
    need(len(rows) == 2 and {x["direction"] for x in rows}
         == {"candidate_minus_actual", "actual_minus_candidate"}, "Incomplete final cassette equality")
    for row in rows:
        topology_counts(row["native_result_counts"], empty=True)
        need({row["target_STEP_sha256"], row["tool_STEP_sha256"]} == hashes
             and row["native_feature_error_count"] == 0 and row["empty"] is True
             and type(row["native_feature_error_count"]) is int,
             "Final cassette native difference is not empty")
    rows = equality["guard_candidate_correspondence"]["checks"]
    need(len(rows) == 4 and {(x["body_id"], x["direction"]) for x in rows}
         == {(b, direction) for b in GUARDS.values()
             for direction in ("candidate_minus_actual", "actual_minus_candidate")},
         "Final guard native equality is incomplete")
    for row in rows:
        topology_counts(row["native_result_counts"], empty=True)
        need(row["empty"] is True and type(row["native_feature_error_count"]) is int
             and row["native_feature_error_count"] == 0, "Final guard difference is not empty or error-free")


def guard_bound(proof):
    p = proof["full_rigid_P08_lift_against_guards"]
    need(p["translation_range_mm"] == [0, 80]
         and p["continuous_rigid_geometry_passed"] is True,
         "Continuous donor cassette/guard proof is missing")
    registrations = {row["semantic_body_id"]: row
                     for row in p["native_queried_body_registrations"]}
    source = next(row for row in proof["source_geometry"] if row["semantic_body_id"] == 505)
    need(set(registrations) == {505, *GUARDS.values()}
         and registrations[505]["native_body_id"] == source["native_import_body_id"]
         and registrations[505]["STEP_sha256"] == source["STEP_sha256"],
         "Guard donor native cassette registration differs")
    for row in proof["guard_reliefs"]:
        registered = registrations[row["semantic_body_id"]]
        need(registered["native_body_id"] == row["native_helper_body_id"]
             and registered["STEP_sha256"] == row["STEP_sha256"],
             "Guard donor native candidate registration differs")
    samples = {}
    for sample in p["samples"]:
        need(sample["z_mm"] not in samples and len(sample["pairs"]) == 2
             and {x["fixed_semantic_body_id"] for x in sample["pairs"]} == set(GUARDS.values()),
             "Guard donor sample coverage differs")
        for row in sample["pairs"]:
            moving, fixed = registrations[505], registrations[row["fixed_semantic_body_id"]]
            identity(row["native_exact_pair"], [(moving["native_body_id"], moving["native_occurrence_id"]),
                                                (fixed["native_body_id"], fixed["native_occurrence_id"])])
        samples[sample["z_mm"]] = min(clear(x["native_exact_pair"]) for x in sample["pairs"])
    need(p["native_exact_pair_count"] == len(samples) * 2, "Guard donor query count differs")
    intervals, bounds = sorted(p["intervals"], key=lambda x: x["interval_mm"]), []
    need(intervals and intervals[0]["interval_mm"][0] == 0
         and intervals[-1]["interval_mm"][1] == 80
         and all(a["interval_mm"][1] == b["interval_mm"][0]
                 for a, b in zip(intervals, intervals[1:])), "Guard interval coverage has a gap")
    for row in intervals:
        lo, hi = row["interval_mm"]
        mid, radius = (lo + hi) / 2, (hi - lo) / 2
        margin = row["numeric_margin_mm"]
        value = samples[mid] - margin - radius
        need(margin >= .01 and row["midpoint_mm"] == mid and row["certified"] is True
             and value > 0 and same(value, row["positive_clearance_lower_bound_mm"]),
             "Guard interval bound differs from exact native witnesses")
        bounds.append(value)
    need(same(min(bounds), p["minimum_positive_clearance_lower_bound_mm"]),
         "Guard minimum bound differs")
    return min(bounds), p["native_exact_pair_count"]


def validate(evidence, model, references):
    """Raise on incomplete, mutated or overstated composed cassette evidence."""
    need(evidence["record_kind"] == RECORD_KIND and evidence["derivation_schema_version"] == 1,
         "Unsupported cassette derivation")
    source = evidence["source_sha256"]
    native_custody(references["custody"], model, source)
    native_equality(references["equality"], source)
    guard_candidates = {x["semantic_body_id"]: x["STEP_sha256"]
                        for x in references["guard"]["guard_reliefs"]}
    guard_actual = {}
    for row in references["equality"]["guard_candidate_correspondence"]["checks"]:
        body = row["body_id"]
        candidate = row["target_STEP_sha256"] if row["direction"] == "candidate_minus_actual" else row["tool_STEP_sha256"]
        actual = row["tool_STEP_sha256"] if row["direction"] == "candidate_minus_actual" else row["target_STEP_sha256"]
        need(candidate == guard_candidates[body]
             and guard_actual.get(body, actual) == actual, "Guard equality hashes differ from donor geometry")
        guard_actual[body] = actual
    base_source = references["custody"]["prior_native_query_source"]["source_sha256"]
    need(evidence["baseline_source_sha256"] == base_source, "Donor source custody differs")
    containment = evidence["native_changed_material_containment"]
    need(containment["source_sha256"] == source and containment["complete"] is True
         and containment["passed"] is True and containment["native_feature_errors"] == 0
         and containment["actual505_STEP_sha256"] == references["equality"]["canonical_native_STEP_sha256"]
         and containment["base505_STEP_sha256"]
         == references["equality"]["retained_cell_transfer"]["mux_strip_cut"]["source_STEP_sha256"],
         "Changed cassette material containment is unbound")
    need(next(x["STEP_sha256"] for x in references["guard"]["source_geometry"]
              if x["semantic_body_id"] == 505) == containment["base505_STEP_sha256"],
         "Guard donor cassette geometry differs from contained base")
    checks = containment["checks"]
    for row in checks:
        topology_counts(row["native_result_counts"])
    topology_counts(checks[-1]["native_result_counts"], empty=True)
    need(len(checks) == 4 and checks[0]["label"] == "actual505_minus_original505"
         and all(v == 0 for v in checks[-1]["native_result_counts"].values()),
         "Final residual added material is not empty")
    for row, anchor in zip(checks[1:], PADS):
        need(row["label"] == "residual_minus_" + anchor
             and (row["exact_pad_min_mm"], row["exact_pad_max_mm"]) == PADS[anchor],
             "Containment pad region differs")
    path = evidence["paths"][0]
    fixed = {x["occurrence_id"]: x["body_ids"][0] for x in path["stationary_geometry"]}
    need(len(fixed) == 65 and set(GUARDS) <= fixed.keys(), "Cassette fixed scope differs")
    others = set(fixed) - set(GUARDS)
    donors = {}
    fresh_donors = 0
    for row in evidence["native_exact_donor_samples"]:
        z, obstacle = row["translation_mm"][2], row["stationary_occurrence_id"]
        key = (z, obstacle)
        need(key not in donors and z in POSITIONS and obstacle in others and row["exact"] is True
             and row["translation_mm"] == [0, 0, z],
             "Duplicate or invalid donor sample")
        pairs = {x["occurrence_a"] if x["occurrence_b"] == obstacle else x["occurrence_b"]: x
                 for x in row["pairs"]}
        need(len(row["pairs"]) == 4 and set(pairs) == set(MOVING), "Donor moving-group coverage differs")
        for moving, pair in pairs.items():
            expected = {moving: MOVING[moving], obstacle: fixed[obstacle]}
            need(all(pair["body_" + side] == expected[pair["occurrence_" + side]]
                     for side in ("a", "b")),
                 "Donor native body identity differs")
            clear(pair)
        origin = row["native_evidence_origin"]
        need(origin == ("fresh_missing_waypoint" if z in (20, 60) else "retained_baseline"),
             "Donor fresh/retained custody differs")
        fresh_donors += 4 * (origin == "fresh_missing_waypoint")
        donors[key] = pairs
    need(set(donors) == {(z, o) for z in POSITIONS for o in others}, "Missing donor waypoint pair")
    pad_distances = {}
    imports = {}
    for row in evidence["native_reference_guard_imports"]:
        imports[row["semantic_body"]] = row
    need(set(imports) == {558, 575, 540, 541, 663}
         and all(imports[b]["sha256"] == guard_actual[b] for b in GUARDS.values()),
         "Final guard native-import custody differs")
    queried = {row["semantic_body_id"]: row for row in evidence["native_queried_import_registrations"]}
    need(len(evidence["native_queried_import_registrations"]) == 5 and set(queried) == set(imports)
         and all(queried[b]["native_scene_id"] == "final_guard_import_scene"
                 and queried[b]["native_body_id"] == imports[b]["native_body"]
                 and queried[b]["STEP_sha256"] == imports[b]["sha256"] for b in queried),
         "Queried imported native registration differs")
    probes = {(row["native_scene_id"], row["anchor"]): row
              for row in evidence["native_pad_probe_registrations"]}
    need(len(evidence["native_pad_probe_registrations"]) == 6
         and set(probes) == {(scene, anchor) for scene in ("frozen76b_native_scene", "final_guard_import_scene")
                             for anchor in PADS}, "Native pad probe registrations incomplete")
    for row in evidence["native_added_pad_cassette_sweeps"]:
        anchor, obstacle = row["anchor"], row["fixed_source_occurrence"]
        key = (anchor, obstacle)
        lo, hi = PADS[anchor]
        need(key not in pad_distances and obstacle in fixed
             and row["fixed_source_body"] == fixed[obstacle]
             and row["prism_min_mm"] == lo
             and row["prism_max_mm"] == [hi[0], hi[1], hi[2] + 80],
             "Missing, duplicated or shifted pad sweep region")
        pair = row["native_exact_pair"]
        scene = "final_guard_import_scene" if obstacle in GUARDS else "frozen76b_native_scene"
        probe = probes[(scene, anchor)]
        need(row["native_scene_id"] == scene and probe["prism_min_mm"] == row["prism_min_mm"]
             and probe["prism_max_mm"] == row["prism_max_mm"], "Pad native registration region differs")
        fixed_registration = queried[fixed[obstacle]] if obstacle in GUARDS else {
            "native_body_id": fixed[obstacle], "native_occurrence_id": obstacle}
        identity(pair, [(probe["native_body_id"], probe["native_occurrence_id"]),
                        (fixed_registration["native_body_id"], fixed_registration["native_occurrence_id"])])
        pad_distances[key] = clear(pair)
    need(set(pad_distances) == {(a, o) for a in PADS for o in fixed}, "Incomplete changed-pad sweep scope")
    direct = {}
    for row in evidence["native_reference_guard_waypoints"]:
        key = (row["translation_mm"][2], row["fixed_source_occurrence"], row["moving_source_occurrence"])
        need(key not in direct and key[0] in POSITIONS and key[1] in GUARDS
             and key[2] in set(MOVING) - {269} and row["translation_mm"] == [0, 0, key[0]]
             and row["moving_source_body"] == MOVING[key[2]]
             and row["fixed_source_body"] == fixed[key[1]], "Invalid or duplicate fresh reference/guard pair")
        pair = row["native_exact_pair"]
        moving_registration, fixed_registration = queried[MOVING[key[2]]], queried[fixed[key[1]]]
        identity(pair, [(moving_registration["native_body_id"], moving_registration["native_occurrence_id"]),
                        (fixed_registration["native_body_id"], fixed_registration["native_occurrence_id"])])
        direct[key] = clear(row["native_exact_pair"])
    need(set(direct) == {(z, o, m) for z in POSITIONS for o in GUARDS for m in set(MOVING) - {269}},
         "Fresh reference/guard scope incomplete")
    guard_minimum, reused_guard_queries = guard_bound(references["guard"])
    samples = {}
    for row in path["samples"]:
        z, obstacle = row["translation_mm"][2], row["stationary_occurrence_id"]
        key = (z, obstacle)
        need(key not in samples and row.get("exact") is False and row.get("native_geometry_derived") is True,
             "Composed current sample falsely claims an exact current query")
        need(row["translation_mm"] == [0, 0, z], "Composed waypoint translation differs")
        need(len(row["pairs"]) == 4, "Composed group coverage differs")
        pairs = {}
        for pair in row["pairs"]:
            moving = pair["occurrence_a"]
            need(moving in MOVING and pair["occurrence_b"] == obstacle
                 and pair["body_a"] == MOVING[moving] and pair["body_b"] == fixed[obstacle]
                 and moving not in pairs, "Composed native body identity differs")
            distance = clear(pair)
            if moving == 269:
                original = clear(donors[key][moving]) if obstacle in others else guard_minimum
                value = min(original, *(pad_distances[(a, obstacle)] for a in PADS))
                value = max(0, value - .01) if obstacle in others else min(guard_minimum, value - .01)
                need(pair["clearance_kind"] == "native_subset_and_filled_prism_lower_bound"
                     and same(distance, value), "Current cassette lower bound differs from native witnesses")
            else:
                value = clear(donors[key][moving]) if obstacle in others else direct[(z, obstacle, moving)]
                need(pair["clearance_kind"] == ("unchanged_native_exact_transfer" if obstacle in others else "fresh_native_exact")
                     and same(distance, value), "Exact unchanged/reference witness differs")
            pairs[moving] = pair
        samples[key] = min(clear(x) for x in pairs.values())
    need(set(samples) == {(z, o) for z in POSITIONS for o in fixed}, "Current waypoint coverage incomplete")
    need([x["position_mm"] for x in path["waypoints"]] == POSITIONS, "Waypoint order differs")
    for row in path["waypoints"]:
        z = row["position_mm"]
        need(row["covered_pair_count"] == 260 and row["no_volumetric_interference"] is True
             and row["translation_mm"] == [0, 0, z] and row["segment"] == "lift"
             and row["all_retained_stationary_occurrences_checked"] is True
             and same(row["minimum_clearance_mm"], min(samples[(z, o)] for o in fixed)),
             "Waypoint aggregate differs")
    fresh = fresh_donors + len(pad_distances) + len(direct)
    need(fresh == 741 and evidence["fresh_native_exact_query_count"] == fresh
         and path["fresh_native_exact_query_count"] == fresh
         and path["native_exact_query_count"] == fresh
         and path["covered_waypoint_pair_count"] == len(samples) * 4 == 1820
         and path["native_exact_donor_pair_count"] == len(donors) * 4 == 1764,
         "Covered pairs and actual fresh native queries are conflated")
    need(path["intervals"] == [] and path["collisions"] == []
         and path["all_requested_waypoints_completed"] is True
         and path["scout_and_waypoint_scan_passed"] is True
         and path["no_native_volumetric_interference_at_completed_waypoints"] is True
         and path["segments"] == [{"id": "lift", "axis": "Z", "base_translation_mm": [0, 0, 0],
                                   "interval_mm": [0, 80], "certified_ranges_mm": [],
                                   "unresolved_ranges_mm": [[0, 80]],
                                   "all_retained_stationary_occurrences_considered": False}]
         and path["initial_seat_release_qualified"] is False
         and evidence["complete_service_or_harness_qualified"] is False and evidence["physical_fit"] is False,
         "Waypoint evidence overstates continuous or physical qualification")
    return {"covered_waypoint_pairs": 1820, "fresh_native_exact_queries": fresh,
            "reused_native_queries": 1260 + reused_guard_queries}
