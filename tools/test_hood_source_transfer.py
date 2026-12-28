"""Tamper tests for exact hood custody, immutable donors and scope reduction."""

from copy import deepcopy
import json
import hashlib
import os
from pathlib import Path
import unittest
import zipfile

import fixture_source_transfer as fixture
import hood_source_transfer as hood


ROOT = Path(__file__).resolve().parents[1]


class OpenHoodScopeTests(unittest.TestCase):
    def test_guard_route_maps_two_removed_covers_to_one_hood(self):
        result = hood.open_hood_scope([275], [265, 279], [86, 269, 272, 273, 281])
        self.assertEqual(result["removed_occurrence_ids"], [265])
        self.assertEqual(result["stationary_occurrence_ids"], [86, 269, 272, 273, 281])
        self.assertFalse(result["native_minima_are_exact_current_group_minima"])

    def test_cassette_route_drops_consumed_stationary_panel(self):
        result = hood.open_hood_scope([269, 272, 273, 281], [265], [86, 275, 277, 279, 283, 285])
        self.assertEqual(result["stationary_occurrence_ids"], [86, 275, 277, 283, 285])
        self.assertEqual(result["consumed_obstacle_occurrence_ids"], [279])
        self.assertFalse(result["continuous_or_physical_handling_promoted"])

    def test_closed_hood_cannot_transfer_old_static_fit(self):
        with self.assertRaisesRegex(ValueError, "requires fresh native"):
            hood.open_hood_scope([269, 272, 273, 281], [], [86, 265, 279])

    def test_old_panel_service_cannot_become_new_hood_service(self):
        with self.assertRaisesRegex(ValueError, "requires fresh native"):
            hood.open_hood_scope([279], [265], [86, 269, 272, 273, 281])

    def test_nonremoved_hood_cannot_be_excluded_by_omission(self):
        with self.assertRaisesRegex(ValueError, "requires fresh native"):
            hood.open_hood_scope([285], [], [86, 283])

    def test_ambiguous_scope_rejected(self):
        with self.assertRaisesRegex(ValueError, "overlaps"):
            hood.open_hood_scope([285], [265, 279], [279, 283])

    def test_bool_or_duplicate_ids_rejected(self):
        for moving in ([True], [285, 285]):
            with self.subTest(moving=moving), self.assertRaisesRegex(ValueError, "positive integers"):
                hood.open_hood_scope(moving, [265], [283])


class RetainedDonorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = json.loads((ROOT / fixture.TRANSFER_PATH).read_text(encoding="utf-8-sig"))
        cls.proof = {"retained_S30_donors": deepcopy(hood.S30_DONORS)}

    def test_raw_s30_cap_check_retains_its_original_source(self):
        path = "first-prints/current-article-2026-10-12/fixture-clearance-validation.json"
        donor = json.loads((ROOT / path).read_text(encoding="utf-8-sig"))
        self.assertEqual(hood.validate_donor(self.proof, donor, path, self.fixture), "S30")
        self.assertEqual(donor["source_sha256"], hood.SOURCE_SHA)

    def test_raw_s29_query_cannot_be_retagged_s31(self):
        path = fixture.DONOR_PATHS[0]
        donor = json.loads((ROOT / path).read_text(encoding="utf-8-sig"))
        self.assertEqual(hood.validate_donor(self.proof, donor, path, self.fixture), "S29")
        donor["revision"] = "S31"
        with self.assertRaisesRegex(ValueError, "donor content differs"):
            hood.validate_donor(self.proof, donor, path, self.fixture)

    def test_fixture_certificate_cannot_rebind_a_modified_donor(self):
        modified = deepcopy(self.fixture)
        modified["retained_native_donors"][fixture.DONOR_PATHS[0]]["semantic_sha256"] = "a" * 64
        with self.assertRaisesRegex(ValueError, "modified or retagged"):
            hood.validate_fixture_record(modified)

    def test_donor_allowlist_cannot_expand(self):
        proof = deepcopy(self.proof)
        proof["retained_S30_donors"]["elsewhere.json"] = {"sha256": "a" * 64}
        with self.assertRaisesRegex(ValueError, "allowlist differs"):
            hood.validate_donor(proof, {}, "elsewhere.json", self.fixture)

    def test_p10_donor_is_not_a_current_holder_release(self):
        path = "first-prints/current-holder-fit-2026-10-12/holder-project-validation.json"
        self.assertEqual(hood.S30_DONORS[path]["excluded_current_bom_ids"], ["P10"])

    def test_all_retained_raw_bytes_remain_bound(self):
        self.assertTrue(hood.verify_donor_files(ROOT, self.proof, self.fixture))


class CassetteCompositionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        donor = json.loads((ROOT / "design/interior-refit-2026-10-10/native-static-layout-S29-donor.json").read_text(encoding="utf-8-sig"))
        cls.layout = donor["checks"]["current_cassette_layout"]
        # Existing DTOs exercise composition/coverage only. This fixture is not
        # presented as actual S31 geometry or used to publish a certificate.
        pairs = next(row["pairs"] for row in cls.layout["samples"] if row["stationary_occurrence_id"] == 265)
        cls.fresh = {"native_query_source_model_sha256": "0" * 64,
                     "closed_hood": {"moving_occurrence_id": 265, "moving_body_id": 461,
                         "no_native_volumetric_interference": True,
                         "exact_native_pairs": deepcopy(pairs)}}

    def compose(self, fresh):
        return hood.compose_cassette_layout(self.layout, fresh, {"path": "fixture"},
                                            {"path": "hood"}, {"path": "fresh"})

    def test_both_old_cover_samples_are_replaced_without_modifying_donor(self):
        original = deepcopy(self.layout)
        result = self.compose(self.fresh)
        self.assertEqual(self.layout, original)
        self.assertEqual(len(result["samples"]), 66)
        self.assertEqual(result["retained_native_pair_count"], 260)
        self.assertEqual(result["fresh_hood_native_pair_count"], 4)
        self.assertNotIn(279, result["stationary_occurrence_ids"])
        self.assertFalse(result["current_minima_exact"])

    def test_omitted_or_duplicate_fresh_board_pair_rejected(self):
        for replace in (False, True):
            fresh = deepcopy(self.fresh)
            if replace:
                fresh["closed_hood"]["exact_native_pairs"][-1] = deepcopy(fresh["closed_hood"]["exact_native_pairs"][0])
            else:
                fresh["closed_hood"]["exact_native_pairs"].pop()
            with self.subTest(replace=replace), self.assertRaisesRegex(ValueError, "all four"):
                self.compose(fresh)

    def test_new_hood_collision_or_infinite_distance_rejected(self):
        for field, value in (("interfering", True), ("minimum_clearance_mm", float("inf"))):
            fresh = deepcopy(self.fresh)
            fresh["closed_hood"]["exact_native_pairs"][0][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "all four"):
                self.compose(fresh)


class NativeHoodCustodyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if hood.CURRENT_FEATURES is None:
            raise unittest.SkipTest("Native S31 candidate has not yet been pinned")
        # Before publication the parent can test the exact separately saved
        # candidate; after publication the canonical container is the source.
        path = Path(os.environ.get("ROLLER300_S31_TEST_MODEL", ROOT / "Roller-300.nbcad"))
        if "ROLLER300_S31_TEST_MODEL" not in os.environ and hashlib.sha256(path.read_bytes()).hexdigest() == hood.SOURCE_SHA:
            raise unittest.SkipTest("Exact S30 is still published; set ROLLER300_S31_TEST_MODEL to test the pinned private S31 candidate")
        if path.suffix.lower() == ".json":
            cls.model = json.loads(path.read_text(encoding="utf-8-sig"))
        else:
            with zipfile.ZipFile(path) as archive:
                manifest = json.loads(archive.read("manifest.json"))
                cls.model = json.loads(archive.read(manifest["model"]))

    def rejected(self, mutate, pattern):
        model = deepcopy(self.model)
        mutate(model)
        with self.assertRaisesRegex(ValueError, pattern):
            hood.prior_metadata_model(model)

    def test_exact_reviewed_suffix_recovers_s30_then_s29(self):
        prior = hood.prior_metadata_model(self.model)
        self.assertEqual(hood.semantic_digest(prior), hood.SOURCE_MODEL_SEMANTIC_SHA)
        proof = json.loads((ROOT / fixture.TRANSFER_PATH).read_text(encoding="utf-8-sig"))
        older = fixture.validate_transfer(proof, prior, hood.SOURCE_SHA)
        self.assertEqual(hood.semantic_digest(older), fixture.SOURCE_MODEL_SEMANTIC_SHA)

    def test_original_frame_authoring_cannot_change(self):
        self.rejected(lambda m: m["extrudes"][0].update(flip=not m["extrudes"][0]["flip"]), "retained S30")

    def test_original_view_camera_cannot_change(self):
        def mutate(model):
            model["views"][0]["camera"]["position"][0] += 1
        self.rejected(mutate, "retained S30")

    def test_independent_output_pose_cannot_change(self):
        def mutate(model):
            occurrence = next(row for row in model["assembly"]["component_structure"]["occurrences"] if row["id"] == 26)
            occurrence["local_pose"]["translation"][1] += .1
        self.rejected(mutate, "retained S30")

    def test_appended_operation_target_cannot_change(self):
        def mutate(model):
            operation = model["extrudes"][hood.SOURCE_COUNTS["extrudes"]]
            operation["target_body_ids"] = [32]
        self.rejected(mutate, "appended native operations")

    def test_third_new_view_cannot_be_replaced(self):
        self.rejected(lambda m: m["views"][-1].update(name="Unreviewed print orientation"), "appended native operations")

    def test_native_suffix_cannot_be_suppressed(self):
        self.rejected(lambda m: m["document"]["history"]["features"][-1].update(suppressed=True), "feature/status")


class NativeRemovalBoundsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with zipfile.ZipFile(ROOT / "Roller-300.nbcad") as archive:
            manifest = json.loads(archive.read("manifest.json"))
            cls.model = json.loads(archive.read(manifest["model"]))
        cls.evidence = json.loads((ROOT / "design/interior-refit-2026-10-10/single-hood-validation.json").read_text(encoding="utf-8-sig"))

    def reject(self, mutate, pattern):
        evidence = deepcopy(self.evidence)
        mutate(evidence)
        with self.assertRaisesRegex(ValueError, pattern):
            hood.validate_removal_evidence(evidence, self.model)

    def test_actual_native_bounds_pass_with_two_explicit_contact_gaps(self):
        result = hood.validate_removal_evidence(self.evidence, self.model)
        self.assertEqual(result, {"native_primary_query_count": 553,
            "terminal_interval_count": 359, "positive_interval_count": 357,
            "unqualified_interval_count": 2, "continuous_complete_removal_qualified": False})

    def test_actual_endpoint_query_cannot_be_omitted(self):
        def mutate(evidence):
            evidence["samples"] = [row for row in evidence["samples"]
                if not (row["stationary_occurrence_id"] == 86 and row["translation_mm"] == [2, 0, 145])]
            evidence["native_exact_query_count"] -= 1
            evidence["native_exact_primary_query_count"] -= 1
            evidence["native_exact_query_count_total"] -= 1
        self.reject(mutate, "endpoint native coverage")

    def test_native_sample_collision_cannot_be_declared_clear(self):
        self.reject(lambda evidence: evidence["samples"][-1]["pair"].update(interfering=True), "native sample interferes")

    def test_radius_cannot_be_shrunk_to_fake_a_positive_bound(self):
        self.reject(lambda evidence: evidence["intervals"][2].update(translation_radius_mm=0), "bound math")

    def test_cached_endpoint_cannot_be_labeled_a_measured_midpoint(self):
        def mutate(evidence):
            row = next(row for row in evidence["intervals"]
                       if row["certified"] and row["bound_method"] == "native_persisted_sample_max_endpoint_translation"
                       and row["actual_sample_parameter"] != sum(row["parameter_interval"])/2)
            row.update(bound_method="native_midpoint_half_interval_translation", sample_is_reused=False,
                       midpoint_parameter=sum(row["parameter_interval"])/2)
        self.reject(mutate, "midpoint witness is mislabeled")

    def test_unmeasured_pose_cannot_be_substituted_for_native_sample(self):
        def mutate(evidence):
            evidence["intervals"][2]["native_sample_translation_mm"][0] += .01
        self.reject(mutate, "actual pose differs")

    def test_whole_obstacle_terminal_coverage_cannot_be_omitted(self):
        def mutate(evidence):
            evidence["intervals"] = [row for row in evidence["intervals"]
                                     if not (row["segment"] == "roof_lift_Z" and row["stationary_occurrence_id"] == 2)]
        self.reject(mutate, "omit obstacle coverage")

    def test_certified_range_cannot_cover_unqualified_initial_contact(self):
        self.reject(lambda evidence: evidence["segments"][1].update(certified_parameter_ranges=[[0, 1]]),
                    "declared segment qualification")

    def test_partial_removal_cannot_be_promoted_to_complete_release(self):
        self.reject(lambda evidence: evidence.update(continuous_complete_removal_qualified=True), "complete-release qualification")

    def test_nominal_hood_route_cannot_change_without_fresh_measurements(self):
        self.reject(lambda evidence: evidence["segments"][-1].update(b=[2, 0, 160]), "route or declared scouts")


if __name__ == "__main__":
    unittest.main()
