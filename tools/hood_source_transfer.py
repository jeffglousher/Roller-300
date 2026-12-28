"""Strict S31 single-hood metadata custody and retained evidence transfer.

This never authors or replays geometry. The reviewed native S31 suffix must be
pinned before use. Reversing precisely that suffix must reproduce the exact
S30 model, after which the existing fixture-only validator recovers S29.
Raw query records retain their original source and qualification limits.
"""

from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path

import fixture_source_transfer as fixture


RECORD_KIND = "Native S31 single-hood closure and retained S29/S30 evidence transfer"
TRANSFER_PATH = "design/interior-refit-2026-10-10/hood-source-transfer-validation.json"
SOURCE_SHA = "3e7ac8fe621c1da40d0b688711d06f410644346015d43f0add0ff2bc212c73da"
SOURCE_MODEL_SEMANTIC_SHA = fixture.CURRENT_MODEL_SEMANTIC_SHA
SOURCE_FEATURES = 2690
SOURCE_VIEWS = 37
CURRENT_VIEWS = 40
NATIVE_EXE_SHA = fixture.NATIVE_EXE_SHA
FIXTURE_TRANSFER_SHA = "5d7681fbc721543d4518e06a69583cc585aad8fe5c63f672670b3153fea15320"
FIXTURE_TRANSFER_SEMANTIC_SHA = "3617578153ff6d744c886fdf471adde94d5218c6582473be904f7524d3dfc3a6"
SOURCE_COUNTS = {
    "sketches": 884, "extrudes": 877, "revolves": 1, "sweeps": 0,
    "lofts": 0, "ribs": 0, "fillets": 0, "chamfers": 0, "holes": 0,
    "datum_planes": 789, "body_features": 139, "body_appearances": 124,
}
SOURCE_COUNTERS = {
    "sketch": 884, "extrude": 883, "revolve": 1, "sweep": 0,
    "loft": 0, "rib": 0, "fillet": 0, "chamfer": 0, "hole": 0,
}

# Reviewed private candidate custody. Mechanical/physical release remains in
# separate evidence; pinning these bytes does not promote its qualification.
# Callers cannot supply their own suffix policy or expand this allowlist.
CURRENT_FEATURES = 2818
CURRENT_SOURCE_SHA = "36d1d909325a91d280ef30f454e5e84f53d507e59b0661adcdc77852c77a1f36"
CURRENT_MODEL_SEMANTIC_SHA = "f9b7deccca6af71857d97c5afab50a2ef23f575de3255135f381f8e39fc861aa"
APPENDED_METADATA_SHA = "3f154e6e5f0b8e83fde3beb6969fafe3c116cc3164192d5c3c9383f3e17ffff5"
CURRENT_COUNTS = dict(SOURCE_COUNTS, sketches=913, extrudes=911,
                      datum_planes=818, body_features=175)
CURRENT_COUNTERS = dict(SOURCE_COUNTERS, sketch=913, extrude=917)
SOURCE_HIDDEN_BODY_IDS = [
    6, 7, 8, 14, 15, 16, 17, 31, 38, 47, 56, 65, 71, 96, 97, 100, 108,
    122, 123, 124, 125, 126, 127, 128, 129, 130, 131, 132, 141, 142, 143,
    144, 145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 155, 157, 158,
    159, 160, 161, 162, 163, 164, 165, 166, 167, 168, 169, 170, 171, 172,
    173, 174, 175, 176, 177, 178, 179, 217, 225, 226, 234, 300, 302, 303,
    304, 305, 306, 307, 308, 316, 317, 318, 319, 320, 321, 322, 323, 324,
    325, 326, 327, 328, 329, 330, 331, 332, 333, 334, 335, 336, 337, 338,
    339, 340, 341, 342, 343, 344, 345, 346, 347, 348, 349, 356, 359, 360,
    369, 370, 371, 372, 373, 374, 375, 379, 385, 386, 388, 389, 390, 391,
    392, 393, 394, 395, 396, 397, 398, 399, 400, 401, 402, 403, 404, 405,
    406, 407, 408, 409, 410, 411, 438, 439, 441, 442, 443, 444, 462, 501,
    502, 663, 825, 826, 827, 828, 829,
]
CURRENT_HIDDEN_BODY_IDS = sorted(SOURCE_HIDDEN_BODY_IDS + [591] + list(range(843, 881)))
REVERSE_PATCHES = (
    (("assembly", "component_structure", "next_component_id"), 331, 291),
    (("assembly", "component_structure", "next_occurrence_id"), 331, 291),
    (("visibility", "hidden_body_ids"), CURRENT_HIDDEN_BODY_IDS, SOURCE_HIDDEN_BODY_IDS),
)

S30_DONORS = {
    "first-prints/current-article-2026-10-12/fixture-clearance-validation.json": {
        "sha256": "9344ec53477e4262ba769f45c4ceb20928bd8c28f8a401a95be9e5fd379b20e7",
        "semantic_sha256": "c3f43047e7ca07b17aea915d45348bc9d7161ea88d5c0d66b46908b6c6b2b5e5",
    },
    "first-prints/current-article-2026-10-12/native-captures.json": {
        "sha256": "3691017733f673516a5703b49e761ab8795fcdfd5ac0701f236386816610b6ea",
        "semantic_sha256": "c732313471929d8bf4bb950ca9eaea02cfa262ac0cb441974c6d045c85771f29",
    },
    "first-prints/one-drive-fit-current-2026-10-12/project-validation.json": {
        "sha256": "24a52f3df94086a2fbfc71779d21dbb87f3b5fc6a6aacbbcc77ebf3231ab2f54",
        "semantic_sha256": "7d6c3b6a2a04c0ae4fcf938dcfcae265b8b8f3ecf86d23ce615b094367998c24",
    },
    "first-prints/meshes/manifest.json": {
        "sha256": "60b078e96d137de3dea1f228f56de49ff3e5d0e55528179a7a7644f40a51c35f",
        "semantic_sha256": "f7f8c79bf373541f0c5f4895e9847396426b0a28ea2fe850e3e7153ab952d442",
    },
    "first-prints/current-holder-fit-2026-10-12/holder-project-validation.json": {
        "sha256": "d47eade43c81718cf1abbb25f5405db779a1e75732ad37f69efd8ee1389356f0",
        "semantic_sha256": "e7c4bb03b14e75abf8e2cd9472a6dfd21a5def30e5016d23299090934e4389df",
        "excluded_current_bom_ids": ["P10"],
    },
}
GEOMETRY_CHANNELS = ("sketches", "extrudes", "revolves", "sweeps", "lofts", "ribs",
                     "fillets", "chamfers", "holes", "datum_planes", "body_features")
HOOD_BASELINE_EXCLUSIONS = {179, 180, 279, 286, 287, 288, 289, 290}


def need(condition, message):
    fixture.need(condition, message)


def semantic_digest(value):
    return fixture.semantic_digest(value)


def geometry_and_assembly_digest(model):
    """The fresh reviewer digest excludes only display/manufacturing metadata."""
    value = {"document_settings": model["document"]["settings"],
             "native_feature_history": model["document"]["history"]["features"],
             "assembly": model["assembly"],
             **{key: model[key] for key in GEOMETRY_CHANNELS}}
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False).encode("utf-8")).hexdigest()


def _reviewed():
    need(type(CURRENT_FEATURES) is int and CURRENT_FEATURES > SOURCE_FEATURES
         and isinstance(CURRENT_MODEL_SEMANTIC_SHA, str)
         and len(CURRENT_MODEL_SEMANTIC_SHA) == 64
         and isinstance(APPENDED_METADATA_SHA, str) and len(APPENDED_METADATA_SHA) == 64
         and isinstance(CURRENT_COUNTS, dict) and set(CURRENT_COUNTS) == set(SOURCE_COUNTS)
         and isinstance(CURRENT_COUNTERS, dict),
         "S31 hood candidate has not been pinned after native review")


def appended_metadata(model):
    """Fingerprint exact native suffix payloads, not merely its operation names."""
    return {
        "features": model["document"]["history"]["features"][SOURCE_FEATURES:],
        "arrays": {key: model[key][count:] for key, count in SOURCE_COUNTS.items()},
        "views": model["views"][SOURCE_VIEWS:],
    }


def prior_metadata_model(model):
    """Recover the exact S30 metadata; do not execute an old model or migration."""
    _reviewed()
    features = model["document"]["history"]["features"]
    need(len(features) == CURRENT_FEATURES
         and all(row.get("status", {}).get("state") == "ok" for row in features)
         and all(row.get("suppressed") is False for row in features[SOURCE_FEATURES:])
         and model["document"]["history"]["rollback_index"] == CURRENT_FEATURES,
         "Hood transfer current feature/status/rollback binding differs")
    need(len(model["views"]) == CURRENT_VIEWS
         and len({row["name"] for row in model["views"]}) == CURRENT_VIEWS,
         "Hood transfer requires 37 preserved and exactly three appended views")
    need(all(len(model[key]) == count for key, count in CURRENT_COUNTS.items())
         and model["counters"] == CURRENT_COUNTERS,
         "Hood transfer native array counts or counters differ")
    need(semantic_digest(appended_metadata(model)) == APPENDED_METADATA_SHA,
         "Hood transfer appended native operations or new views differ")
    prior = deepcopy(model)
    prior["document"]["history"]["features"] = features[:SOURCE_FEATURES]
    prior["document"]["history"]["rollback_index"] = SOURCE_FEATURES
    for key, count in SOURCE_COUNTS.items():
        prior[key] = prior[key][:count]
    prior["counters"] = deepcopy(SOURCE_COUNTERS)
    prior["views"] = prior["views"][:SOURCE_VIEWS]
    # Exact fixed native lifecycle/visibility deltas only. No caller patches.
    for path, current_value, source_value in REVERSE_PATCHES:
        node = prior
        for key in path[:-1]:
            node = node[key]
        need(node[path[-1]] == current_value,
             "Hood transfer reviewed metadata delta differs: " + "/".join(map(str, path)))
        node[path[-1]] = deepcopy(source_value)
    need(semantic_digest(prior) == SOURCE_MODEL_SEMANTIC_SHA,
         "Hood transfer changed retained S30 geometry, assembly, views or metadata")
    need(semantic_digest(model) == CURRENT_MODEL_SEMANTIC_SHA,
         "Hood transfer current reviewed metadata fingerprint differs")
    return prior


def validate_fixture_record(proof):
    need(semantic_digest(proof) == FIXTURE_TRANSFER_SEMANTIC_SHA,
         "Hood transfer retained fixture certificate was modified or retagged")


def validate_transfer(evidence, model, expected_current_sha, fixture_evidence):
    """Return the exact two earlier metadata models for raw-donor validation."""
    _reviewed()
    need(evidence.get("record_kind") == RECORD_KIND and evidence.get("schema_version") == 1,
         "Unsupported hood source transfer")
    need(evidence.get("revision") == "S31"
         and isinstance(expected_current_sha, str) and len(expected_current_sha) == 64
         and expected_current_sha == CURRENT_SOURCE_SHA
         and evidence.get("source_sha256") == expected_current_sha
         and evidence.get("source_features") == CURRENT_FEATURES
         and evidence.get("source_feature_errors") == 0
         and evidence.get("source_named_views") == CURRENT_VIEWS,
         "Hood transfer current saved-source binding differs")
    need(evidence.get("native_executable_sha256") == NATIVE_EXE_SHA,
         "Hood transfer native runtime differs")
    need(evidence.get("prior_native_source") == {
        "revision": "S30", "source_sha256": SOURCE_SHA, "features": SOURCE_FEATURES,
        "named_views": SOURCE_VIEWS, "model_semantic_sha256": SOURCE_MODEL_SEMANTIC_SHA},
        "Hood transfer S30 donor source differs")
    need(evidence.get("fixture_transfer") == {
        "path": fixture.TRANSFER_PATH, "sha256": FIXTURE_TRANSFER_SHA},
        "Hood transfer fixture certificate binding differs")
    validate_fixture_record(fixture_evidence)
    prior = prior_metadata_model(model)
    older = fixture.validate_transfer(fixture_evidence, prior, SOURCE_SHA)
    need(evidence.get("current_model_semantic_sha256") == CURRENT_MODEL_SEMANTIC_SHA
         and evidence.get("appended_metadata_sha256") == APPENDED_METADATA_SHA
         and evidence.get("assembly_metadata_sha256") == semantic_digest(model["assembly"])
         and evidence.get("named_views_metadata_sha256") == semantic_digest(model["views"]),
         "Hood transfer saved metadata fingerprints differ")
    need(evidence.get("retained_S30_donors") == S30_DONORS,
         "Hood transfer S30 donor allowlist differs")
    need(evidence.get("changed_semantic_body_ids") == [461, 591]
         and evidence.get("changed_occurrence_ids") == [265, 279]
         and evidence.get("consumed_semantic_body_ids") == [591]
         and evidence.get("active_single_hood_body_id") == 461
         and evidence.get("all_37_previous_view_definitions_preserved") is True
         and evidence.get("unchanged_first_article_definition_meshes") == 11
         and evidence.get("raw_native_query_provenance_preserved") is True
         and evidence.get("changed_hood_closed_clearance_transferred") is False
         and evidence.get("shared_desktop_modified") is False
         and evidence.get("physical_fit") is False
         and evidence.get("actual_gasket_seal_qualified") is False
         and evidence.get("strength_optimized") is False
         and evidence.get("complete_kit_release") is False,
         "Hood transfer geometry, donor provenance or physical gate differs")
    return {"S30": prior, "S29": older}


def build_transfer_record(model, current_sha, fixture_evidence):
    """Create only the fixed custody index after the native candidate is pinned.

    This adds no geometric or physical qualification. The fresh closure,
    removal, sealing allocations and native exports have separate records.
    """
    prior_metadata_model(model)
    validate_fixture_record(fixture_evidence)
    evidence = {
        "schema_version": 1, "record_kind": RECORD_KIND,
        "revision": "S31", "source": "Roller-300.nbcad", "source_sha256": current_sha,
        "source_features": CURRENT_FEATURES, "source_feature_errors": 0,
        "source_named_views": CURRENT_VIEWS, "native_executable_sha256": NATIVE_EXE_SHA,
        "prior_native_source": {"revision": "S30", "source_sha256": SOURCE_SHA,
            "features": SOURCE_FEATURES, "named_views": SOURCE_VIEWS,
            "model_semantic_sha256": SOURCE_MODEL_SEMANTIC_SHA},
        "fixture_transfer": {"path": fixture.TRANSFER_PATH, "sha256": FIXTURE_TRANSFER_SHA},
        "current_model_semantic_sha256": CURRENT_MODEL_SEMANTIC_SHA,
        "appended_metadata_sha256": APPENDED_METADATA_SHA,
        "assembly_metadata_sha256": semantic_digest(model["assembly"]),
        "named_views_metadata_sha256": semantic_digest(model["views"]),
        "retained_S30_donors": deepcopy(S30_DONORS),
        "changed_semantic_body_ids": [461, 591], "changed_occurrence_ids": [265, 279],
        "consumed_semantic_body_ids": [591], "active_single_hood_body_id": 461,
        "all_37_previous_view_definitions_preserved": True,
        "unchanged_first_article_definition_meshes": 11,
        "raw_native_query_provenance_preserved": True,
        "changed_hood_closed_clearance_transferred": False,
        "shared_desktop_modified": False, "physical_fit": False,
        "actual_gasket_seal_qualified": False, "strength_optimized": False,
        "complete_kit_release": False,
        "scope": "Exact S31 native hood suffix reverses to exact S30 metadata, then the unchanged fixture certificate recovers S29. Raw donor query records keep their own sources and limits. Open-hood service can drop consumed panel279; changed-hood closed fit requires separate fresh queries. Separate P10 print is inactive. Gasket seal, loaded strength and physical assembly remain unqualified.",
    }
    validate_transfer(evidence, model, current_sha, fixture_evidence)
    return evidence


def validate_donor(evidence, proof, path, fixture_evidence):
    """Exact reviewed raw records only; this does not qualify their current scope."""
    validate_fixture_record(fixture_evidence)
    need(evidence.get("retained_S30_donors") == S30_DONORS,
         "Hood transfer S30 donor allowlist differs")
    if path in S30_DONORS:
        need(semantic_digest(proof) == S30_DONORS[path]["semantic_sha256"],
             "Hood transfer retained S30 donor was changed or retagged")
        return "S30"
    need(path in fixture.DONOR_PATHS, "Hood transfer donor path is not allowed")
    fixture.validate_donor(fixture_evidence, proof, path)
    return "S29"


def open_hood_scope(moving_occurrence_ids, removed_occurrence_ids, stationary_occurrence_ids):
    """Map a donor scope after one hood removal; never transfer closed-hood fit.

    Removing an additional donor obstacle preserves positive lower bounds, but
    the old group minimum is not a newly queried exact current group minimum.
    The returned mapping does not promote waypoint tests to continuous travel.
    """
    values = (moving_occurrence_ids, removed_occurrence_ids, stationary_occurrence_ids)
    need(all(isinstance(rows, (list, tuple))
             and all(type(item) is int and item > 0 for item in rows)
             and len(rows) == len(set(rows)) for rows in values),
         "Hood scope IDs must be unique positive integers")
    moving, removed, stationary = (set(rows) for rows in values)
    need(moving and not moving & removed and not moving & stationary
         and not removed & stationary, "Hood donor scope overlaps or has no moving parts")
    need(265 in removed and not moving & {265, 279}
         and 265 not in stationary,
         "Changed or moving hood geometry requires fresh native evidence")
    return {
        "moving_occurrence_ids": sorted(moving),
        "donor_removed_occurrence_ids": sorted(removed),
        "donor_stationary_occurrence_ids": sorted(stationary),
        "removed_occurrence_ids": sorted(removed - {279}),
        "stationary_occurrence_ids": sorted(stationary - {279}),
        "consumed_obstacle_occurrence_ids": sorted(stationary & {279}),
        "native_minima_are_exact_current_group_minima": False,
        "continuous_or_physical_handling_promoted": False,
    }


def compose_cassette_layout(donor, fresh_hood, fixture_reference, hood_reference,
                            fresh_hood_reference):
    """Retain unchanged-obstacle witnesses and replace both old cover samples.

    Native pair DTOs are copied literally. The mixed record declares old query
    provenance and conservative fixture distances; it never claims all pairs
    were queried again against the S31 model.
    """
    moving = {269, 272, 273, 281}
    need(donor["moving_occurrence_ids"] == sorted(moving)
         and len(donor["stationary_occurrence_ids"]) == 67
         and {265, 279} <= set(donor["stationary_occurrence_ids"]),
         "Hood cassette donor static scope differs")
    closed = fresh_hood["closed_hood"]
    need(closed["moving_occurrence_id"] == 265 and closed["moving_body_id"] == 461
         and closed["no_native_volumetric_interference"] is True,
         "Fresh hood closed-pair scope differs or collides")
    pairs = [deepcopy(pair) for pair in closed["exact_native_pairs"]
             if {pair["occurrence_a"], pair["occurrence_b"]} & moving]
    need(len(pairs) == 4
         and {frozenset((pair["occurrence_a"], pair["occurrence_b"])) for pair in pairs}
         == {frozenset((265, oid)) for oid in moving}
         and all(pair["interfering"] is False and pair["overlap_volume_mm3"] == 0
                 and type(pair["minimum_clearance_mm"]) in (int, float)
                 and math.isfinite(pair["minimum_clearance_mm"])
                 and pair["minimum_clearance_mm"] >= 0 for pair in pairs),
         "Fresh hood must contain all four noninterfering cassette pairs")
    layout = deepcopy(donor)
    layout["stationary_occurrence_ids"] = [oid for oid in donor["stationary_occurrence_ids"] if oid != 279]
    layout["samples"] = [sample for sample in layout["samples"]
                         if sample["stationary_occurrence_id"] not in {265, 279}]
    layout["samples"].append({"stationary_occurrence_id": 265, "exact": True, "pairs": pairs})
    layout["samples"].sort(key=lambda sample: layout["stationary_occurrence_ids"].index(sample["stationary_occurrence_id"]))
    layout["exact_pair_count"] = len(layout["stationary_occurrence_ids"]) * len(moving)
    layout.update(
        native_query_source_sha256=fixture.SOURCE_SHA,
        fresh_hood_native_query_source_model_sha256=fresh_hood["native_query_source_model_sha256"],
        query_provenance="retained_S29_fixture_subset_and_fresh_S31_hood_pairs",
        current_minima_exact=False,
        retained_native_pair_count=260,
        fresh_hood_native_pair_count=4,
        fixture_transfer=deepcopy(fixture_reference),
        hood_transfer=deepcopy(hood_reference),
        fresh_hood_evidence=deepcopy(fresh_hood_reference),
    )
    return layout


def validate_closed_hood_evidence(evidence, model, current_sha, source_active_body_ids):
    """Check fresh native source custody, full closed-pair coverage and limits.

    Interval/remove-path certification is separate. This validates the closed
    rigid physical baseline, including nominal allocations and excluding only
    the explicitly named print fixtures and five HOLD packing reservations.
    """
    need(evidence.get("revision") == "S31" and evidence.get("source_sha256") == current_sha
         and type(evidence.get("native_feature_errors")) is int and evidence.get("native_feature_errors") == 0
         and evidence.get("features_expected") == evidence.get("features_observed")
             == len(model["document"]["history"]["features"])
         and evidence.get("native_executable_sha256") == NATIVE_EXE_SHA,
         "Fresh hood evidence saved source or runtime differs")
    binding = evidence["source_binding"]
    geometry_sha = geometry_and_assembly_digest(model)
    need(binding.get("canonical_source_sha256") == current_sha
         and binding.get("candidate_model_sha256") == evidence.get("native_query_source_model_sha256")
         and binding.get("candidate_geometry_and_assembly_semantic_sha256")
             == binding.get("canonical_geometry_and_assembly_semantic_sha256")
             == evidence.get("candidate_geometry_and_assembly_semantic_sha256") == geometry_sha
         and binding.get("geometry_and_assembly_semantic_equal") is True
         and binding.get("checked_geometry_channels") == list(GEOMETRY_CHANNELS)
         and binding.get("checked_additional_channels")
             == ["document.settings", "document.history.features", "assembly"]
         and binding.get("candidate_named_view_count") == SOURCE_VIEWS
         and binding.get("canonical_named_view_count") == CURRENT_VIEWS,
         "Fresh hood candidate-to-canonical geometry custody differs")
    active = evidence["active_body_ids"]
    need(isinstance(active, list) and len(active) == len(set(active))
         and all(type(item) is int and item > 0 for item in active)
         and set(active) == set(source_active_body_ids) - {591}
         and 461 in active and 591 not in active,
         "Fresh hood active-body scope differs from single consumed panel")
    structure = model["assembly"]["component_structure"]
    definitions = {row["id"]: row for row in structure["definitions"]}
    occurrences = {row["id"]: row for row in structure["occurrences"]}
    fixed = {oid for oid, occurrence in occurrences.items()
             if oid not in HOOD_BASELINE_EXCLUSIONS | {265}
             and set(active).intersection(definitions[occurrence["component_id"]]["body_ids"])}
    closed = evidence["closed_hood"]
    need(closed.get("moving_occurrence_id") == 265 and closed.get("moving_body_id") == 461
         and len(closed["stationary_occurrence_ids"]) == len(fixed)
         and set(closed["stationary_occurrence_ids"]) == fixed
         and closed.get("scoped_cassette_occurrence_ids") == [269, 272, 273, 281],
         "Fresh hood closed stationary/cassette scope differs")
    pairs = closed["exact_native_pairs"]
    need(type(closed.get("native_exact_pair_count")) is int
         and closed["native_exact_pair_count"] == len(pairs) == len(fixed)
         and {frozenset((pair["occurrence_a"], pair["occurrence_b"])) for pair in pairs}
             == {frozenset((265, oid)) for oid in fixed},
         "Fresh hood native pair coverage is missing or duplicated")
    for pair in pairs:
        for side in ("a", "b"):
            oid, bid = pair[f"occurrence_{side}"], pair[f"body_{side}"]
            need(type(oid) is int and type(bid) is int and bid in active
                 and bid in definitions[occurrences[oid]["component_id"]]["body_ids"],
                 "Fresh hood native pair body does not match its occurrence")
        distance, overlap = pair["minimum_clearance_mm"], pair["overlap_volume_mm3"]
        need(type(distance) in (int, float) and math.isfinite(distance) and distance >= 0
             and type(overlap) in (int, float) and math.isfinite(overlap) and overlap == 0
             and pair.get("interfering") is False,
             "Fresh hood closed pair interferes or has invalid distance/volume")
    if "minimum_clearance_mm" in closed:
        need(type(closed["minimum_clearance_mm"]) in (int, float)
             and math.isclose(closed["minimum_clearance_mm"],
                              min(pair["minimum_clearance_mm"] for pair in pairs),
                              rel_tol=0, abs_tol=1e-10),
             "Fresh hood aggregate clearance differs from native pairs")
    need(closed.get("no_native_volumetric_interference") is True
         and evidence.get("complete_equipment_or_physical_fit_qualified") is False
         and evidence.get("physical_seal_qualified") is False
         and evidence.get("loaded_strength_qualified") is False
         and evidence.get("powered_release") is False,
         "Fresh hood rigid or physical qualification limits differ")
    return True


def validate_removal_evidence(evidence, model):
    """Recompute native sample coverage and translational bounds, preserving gaps.

    This certifies only the stated rigid translation intervals. Contact at the
    initial hard seat cannot be promoted to a complete handling or seal release.
    Cached native samples keep their actual poses; they are never relabeled as
    measured interval midpoints.
    """
    fixed = set(evidence["closed_hood"]["stationary_occurrence_ids"])
    need(evidence.get("stationary_occurrence_count") == len(fixed) == 67
         and evidence.get("moving_occurrence_id") == 265
         and evidence.get("moving_body_id") == 461
         and evidence.get("moving_occurrence_ids") == [265]
         and evidence.get("removed_occurrence_ids") == []
         and evidence.get("open_service_state_removed_occurrence_ids") == [265]
         and evidence.get("included_nominal_allocations") == [663, 14, 31]
         and set(map(int, evidence["excluded_occurrences"])) == HOOD_BASELINE_EXCLUSIONS
         and evidence.get("numeric_margin_mm") == .01,
         "Fresh hood removal scope or numeric margin differs")
    structure = model["assembly"]["component_structure"]
    definitions = {row["id"]: row for row in structure["definitions"]}
    occurrences = {row["id"]: row for row in structure["occurrences"]}
    geometry = evidence["stationary_geometry"]
    need(len(geometry) == len(fixed)
         and {row["occurrence_id"] for row in geometry} == fixed
         and all(row["body_ids"] == definitions[occurrences[row["occurrence_id"]]["component_id"]]["body_ids"]
                 for row in geometry), "Fresh hood removal stationary geometry differs")

    def finite_number(value):
        return type(value) in (int, float) and math.isfinite(value)

    def position(a, b, parameter):
        return [x + (y - x) * parameter for x, y in zip(a, b)]

    def near_vector(a, b):
        return len(a) == len(b) == 3 and all(finite_number(x) and finite_number(y)
            and math.isclose(x, y, rel_tol=0, abs_tol=1e-9) for x, y in zip(a, b))

    samples = evidence["samples"]
    witnesses = {}
    for row in samples:
        oid, pose, pair = row["stationary_occurrence_id"], row["translation_mm"], row["pair"]
        need(type(oid) is int and oid in fixed and row.get("exact") is True
             and len(pose) == 3 and all(finite_number(value) for value in pose)
             and {pair["occurrence_a"], pair["occurrence_b"]} == {265, oid},
             "Fresh hood removal native sample pose or occurrence differs")
        for side in ("a", "b"):
            need(pair[f"body_{side}"] in definitions[occurrences[pair[f"occurrence_{side}"]]["component_id"]]["body_ids"],
                 "Fresh hood removal sample body differs from its occurrence")
        need(finite_number(pair["minimum_clearance_mm"]) and pair["minimum_clearance_mm"] >= 0
             and finite_number(pair["overlap_volume_mm3"]) and pair["overlap_volume_mm3"] == 0
             and pair.get("interfering") is False,
             "Fresh hood removal native sample interferes or has invalid distance")
        key = (oid, tuple(pose))
        need(key not in witnesses or witnesses[key] == pair,
             "Fresh hood removal duplicate native sample disagrees")
        witnesses[key] = pair
    need(evidence.get("native_exact_primary_query_count") == evidence.get("native_exact_query_count") == len(samples)
         and evidence.get("native_exact_secondary_query_count") == len(evidence["secondary_packing_samples"])
         and evidence.get("native_exact_query_count_total") == len(samples) + len(evidence["secondary_packing_samples"]),
         "Fresh hood removal native query counts differ")
    for pair in evidence["closed_hood"]["exact_native_pairs"]:
        oid = next(oid for oid in (pair["occurrence_a"], pair["occurrence_b"]) if oid != 265)
        need(witnesses.get((oid, (0, 0, 0))) == pair,
             "Fresh hood closed pairs differ from literal zero-pose samples")

    expected = [
        ("pin_release_X", [0, 0, 0], [.8, 0, 0], [0, .125, .5, 1]),
        ("diagonal_XZ", [.8, 0, 0], [2, 0, 2], [.05, .1, .2, .4, 1]),
        ("roof_lift_Z", [2, 0, 2], [2, 0, 145], [0, 3/143, 23/143, 58/143, 1]),
    ]
    segments = evidence["segments"]
    need(len(segments) == len(expected)
         and all(row["id"] == name and row["a"] == a and row["b"] == b
                 and row["scouts"] == scouts and row["all_stationary_obstacles_considered"] is True
                 for row, (name, a, b, scouts) in zip(segments, expected)),
         "Fresh hood removal route or declared scouts differ")
    for _, a, b, scouts in expected:
        for endpoint in (a, b):
            need(all((oid, tuple(endpoint)) in witnesses for oid in fixed),
                 "Fresh hood removal full endpoint native coverage is incomplete")
        for parameter in scouts:
            pose = position(a, b, parameter)
            need(any(oid == 86 and near_vector(list(actual_pose), pose)
                     for oid, actual_pose in witnesses),
                 "Fresh hood removal frame scout native coverage is incomplete")

    def merged(ranges):
        result = []
        for low, high in sorted(ranges):
            if result and low <= result[-1][1] + 1e-12:
                result[-1][1] = max(result[-1][1], high)
            else:
                result.append([low, high])
        return result

    intervals = evidence["intervals"]
    groups = {(row["id"], oid): [] for row in segments for oid in fixed}
    positive = []
    segment_by_id = {row["id"]: row for row in segments}
    for row in intervals:
        key = (row["segment"], row["stationary_occurrence_id"])
        need(key in groups, "Fresh hood removal interval obstacle or segment differs")
        segment = segment_by_id[row["segment"]]
        low, high = row["parameter_interval"]
        parameter = row["actual_sample_parameter"]
        need(all(finite_number(value) for value in (low, high, parameter))
             and 0 <= low < high <= 1 and 0 <= parameter <= 1
             and type(row["certified"]) is bool and type(row["sample_is_reused"]) is bool
             and near_vector(row["native_sample_translation_mm"], position(segment["a"], segment["b"], parameter)),
             "Fresh hood removal bound sample parameter or actual pose differs")
        pair = witnesses.get((key[1], tuple(row["native_sample_translation_mm"])))
        need(pair is not None, "Fresh hood removal bound lacks its literal native witness")
        radius = max(math.dist(row["native_sample_translation_mm"], position(segment["a"], segment["b"], edge))
                     for edge in (low, high))
        lower = pair["minimum_clearance_mm"] - .01 - radius
        need(finite_number(row["translation_radius_mm"])
             and math.isclose(row["translation_radius_mm"], radius, rel_tol=0, abs_tol=1e-9)
             and finite_number(row["positive_clearance_lower_bound_mm"])
             and math.isclose(row["positive_clearance_lower_bound_mm"], lower, rel_tol=0, abs_tol=1e-9),
             "Fresh hood removal translational bound math differs")
        method = row["bound_method"]
        if method == "native_midpoint_half_interval_translation":
            need(row["sample_is_reused"] is False
                 and row.get("midpoint_parameter") == parameter == (low + high) / 2,
                 "Fresh hood removal midpoint witness is mislabeled")
        elif method == "native_persisted_sample_max_endpoint_translation":
            need(row["sample_is_reused"] is True,
                 "Fresh hood removal cached witness is mislabeled")
        else:
            need(method == "native_contact_samples_no_continuous_release_claim"
                 and row["sample_is_reused"] is True and row["certified"] is False
                 and row["reason"] == "intentional_hardseat_contact_unqualified"
                 and key == ("pin_release_X", 86),
                 "Fresh hood removal contact bound method differs")
        if row["certified"]:
            need(lower > 0 and row["reason"] == "positive_translation_bound",
                 "Fresh hood removal positive interval has no positive bound")
            positive.append(lower)
        else:
            need(row["reason"] in {"intentional_hardseat_contact_unqualified", "contact_or_insufficient_bound"},
                 "Fresh hood removal unresolved interval reason differs")
        groups[key].append(row)
    unresolved = []
    for segment in segments:
        gaps = []
        for oid in fixed:
            ordered = sorted(groups[(segment["id"], oid)], key=lambda row: row["parameter_interval"])
            edge = 0
            for row in ordered:
                low, high = row["parameter_interval"]
                need(math.isclose(low, edge, rel_tol=0, abs_tol=1e-12),
                     "Fresh hood removal terminal intervals overlap or omit obstacle coverage")
                edge = high
                if not row["certified"]:
                    gaps.append([low, high])
            need(math.isclose(edge, 1, rel_tol=0, abs_tol=1e-12),
                 "Fresh hood removal terminal intervals omit obstacle coverage")
        gaps = merged(gaps)
        certified, edge = [], 0
        for low, high in gaps:
            if low > edge:
                certified.append([edge, low])
            edge = high
        if edge < 1:
            certified.append([edge, 1])
        need(segment["unresolved_parameter_ranges"] == gaps
             and segment["certified_parameter_ranges"] == certified,
             "Fresh hood removal declared segment qualification differs from intervals")
        unresolved.extend(gaps)
    need(evidence.get("inspection_complete") is True
         and evidence.get("scout_and_waypoint_overlap_free") is True
         and evidence.get("collisions") == []
         and evidence.get("continuous_complete_removal_qualified") is (not unresolved)
         and evidence.get("sampled_geometry_only_unresolved_regions") is bool(unresolved)
         and evidence.get("positive_interval_count") == len(positive)
         and math.isclose(evidence["minimum_positive_interval_lower_bound_mm"], min(positive), rel_tol=0, abs_tol=1e-9),
         "Fresh hood removal aggregate or complete-release qualification differs")
    return {"native_primary_query_count": len(samples), "terminal_interval_count": len(intervals),
            "positive_interval_count": len(positive), "unqualified_interval_count": len(intervals)-len(positive),
            "continuous_complete_removal_qualified": not unresolved}


def packing_hood_interface(evidence, model):
    """Report only the fresh hood-to-five-HOLD-allocation static interface."""
    samples = evidence.get("secondary_packing_samples", [])
    result = {"changed_hood_packing_clearance_qualified": False,
              "fresh_hood_native_pair_count": 0,
              "actual_selected_equipment_qualified": False,
              "installed_mounts_wiring_or_physical_handling_qualified": False}
    if not samples:
        return result
    fixed = {286, 287, 288, 289, 290}
    need(len(samples) == 5
         and {row["stationary_occurrence_id"] for row in samples} == fixed,
         "Fresh hood packing interface must cover all five HOLD allocations")
    structure = model["assembly"]["component_structure"]
    definitions = {row["id"]: row for row in structure["definitions"]}
    occurrences = {row["id"]: row for row in structure["occurrences"]}
    clear = True
    for row in samples:
        pair = row["pair"]
        need(row.get("translation_mm") == [0, 0, 0] and row.get("exact") is True
             and {pair["occurrence_a"], pair["occurrence_b"]} == {265, row["stationary_occurrence_id"]},
             "Fresh hood packing query pose or pair differs")
        for side in ("a", "b"):
            oid, bid = pair[f"occurrence_{side}"], pair[f"body_{side}"]
            need(type(oid) is int and type(bid) is int
                 and bid in definitions[occurrences[oid]["component_id"]]["body_ids"],
                 "Fresh hood packing native body differs from its occurrence")
        distance, overlap = pair["minimum_clearance_mm"], pair["overlap_volume_mm3"]
        need(type(distance) in (int, float) and math.isfinite(distance) and distance >= 0
             and type(overlap) in (int, float) and math.isfinite(overlap) and overlap >= 0
             and type(pair.get("interfering")) is bool,
             "Fresh hood packing native separation is invalid")
        clear = clear and not pair["interfering"] and overlap == 0
    result.update(changed_hood_packing_clearance_qualified=clear,
                  fresh_hood_native_pair_count=5,
                  native_query_source_model_sha256=evidence["native_query_source_model_sha256"])
    return result


def verify_donor_files(root, evidence, fixture_evidence):
    """Check exact bytes plus contents without traversing unrelated artifacts."""
    root = Path(root).resolve()
    validate_fixture_record(fixture_evidence)
    need(evidence.get("retained_S30_donors") == S30_DONORS,
         "Hood transfer S30 donor allowlist differs")
    records = {**fixture_evidence["retained_native_donors"], **S30_DONORS}
    records[fixture.TRANSFER_PATH] = {"sha256": FIXTURE_TRANSFER_SHA}
    for path, binding in records.items():
        target = (root / path).resolve()
        need(target.is_relative_to(root), "Hood donor path escapes project")
        data = target.read_bytes()
        need(hashlib.sha256(data).hexdigest() == binding["sha256"],
             "Hood transfer raw donor bytes differ: " + path)
        proof = json.loads(data.decode("utf-8-sig"))
        if path == fixture.TRANSFER_PATH:
            validate_fixture_record(proof)
        else:
            validate_donor(evidence, proof, path, fixture_evidence)
    return True
