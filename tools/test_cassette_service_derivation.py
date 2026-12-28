"""Tamper checks for retained native cassette proof bookkeeping; no CAD launch."""

from copy import deepcopy
import json
from pathlib import Path
import unittest
import zipfile

from cassette_service_derivation import validate
from fixture_source_transfer import TRANSFER_PATH, validate_transfer
import hood_source_transfer as hood


ROOT = Path(__file__).resolve().parents[1]
REFIT = ROOT / "design/interior-refit-2026-10-10"


class CassetteDerivationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = json.loads((REFIT / "cassette-service-validation.json").read_text())
        cls.references = {key: json.loads((ROOT / value["path"]).read_text())
                          for key, value in cls.evidence["reference_bindings"].items()}
        with zipfile.ZipFile(ROOT / "Roller-300.nbcad") as archive:
            cls.model = json.loads(archive.read("model.json"))
        if len(cls.model["document"]["history"]["features"]) == 2818:
            transfer = json.loads((ROOT / TRANSFER_PATH).read_text())
            hood_transfer = json.loads((ROOT / hood.TRANSFER_PATH).read_text())
            cls.model = hood.validate_transfer(
                hood_transfer, cls.model, hood.CURRENT_SOURCE_SHA, transfer)["S29"]
        if len(cls.model["document"]["history"]["features"]) == 2690:
            transfer = json.loads((ROOT / TRANSFER_PATH).read_text())
            # Existing cassette witnesses remain bound to their exact S29
            # metadata. The separate fixture tests reject any unreviewed current
            # append or old-model mutation before this projection is accepted.
            cls.model = validate_transfer(transfer, cls.model, transfer["source_sha256"])

    def rejected(self, mutate, message):
        evidence, model, refs = deepcopy(self.evidence), deepcopy(self.model), deepcopy(self.references)
        mutate(evidence, model, refs)
        with self.assertRaisesRegex(ValueError, message):
            validate(evidence, model, refs)

    def test_current_witnesses_and_distinct_counts(self):
        result = validate(self.evidence, self.model, self.references)
        self.assertEqual(result, {"covered_waypoint_pairs": 1820,
                                  "fresh_native_exact_queries": 741,
                                  "reused_native_queries": 1356})

    def test_missing_intermediate_donor_rejected(self):
        self.rejected(lambda e, m, r: e["native_exact_donor_samples"].pop(), "Missing donor")

    def test_derived_distance_cannot_claim_exact_current_query(self):
        self.rejected(lambda e, m, r: e["paths"][0]["samples"][0].update(exact=True), "falsely claims")

    def test_overstated_current_distance_rejected(self):
        self.rejected(lambda e, m, r: e["paths"][0]["samples"][0]["pairs"][0].update(
            minimum_clearance_mm=99), "lower bound differs")

    def test_shortened_swept_cover_rejected(self):
        self.rejected(lambda e, m, r: e["native_added_pad_cassette_sweeps"][0]["prism_max_mm"].__setitem__(2, 232),
                      "shifted pad sweep")

    def test_positive_native_overlap_rejected(self):
        self.rejected(lambda e, m, r: e["native_added_pad_cassette_sweeps"][0]["native_exact_pair"].update(
            overlap_volume_mm3=.01), "colliding native witness")

    def test_old_geometry_mutation_rejected(self):
        self.rejected(lambda e, m, r: m["extrudes"][0].update(flip=not m["extrudes"][0]["flip"]),
                      "geometry prefix differs")

    def test_guard_query_body_swap_rejected(self):
        self.rejected(lambda e, m, r: e["native_reference_guard_waypoints"][0]["native_exact_pair"].update(
            body_a=999), "body/occurrence identity differs")

    def test_unregistered_pad_probe_rejected(self):
        self.rejected(lambda e, m, r: e["native_added_pad_cassette_sweeps"][0]["native_exact_pair"].update(
            body_b=999, occurrence_b=999), "body/occurrence identity differs")

    def test_guard_donor_participant_swap_rejected(self):
        self.rejected(lambda e, m, r: r["guard"]["full_rigid_P08_lift_against_guards"]["samples"][0]["pairs"][0]["native_exact_pair"].update(
            body_a=999, occurrence_a=999), "body/occurrence identity differs")

    def test_guard_query_occurrence_swap_rejected(self):
        self.rejected(lambda e, m, r: e["native_reference_guard_waypoints"][0]["native_exact_pair"].update(
            occurrence_a=999), "body/occurrence identity differs")

    def test_equality_trial_body_cannot_replace_selected_query_import(self):
        self.rejected(lambda e, m, r: e["native_queried_import_registrations"][0].update(
            native_body_id=4), "registration differs")

    def test_covered_count_cannot_be_fresh_query_count(self):
        self.rejected(lambda e, m, r: e.update(fresh_native_exact_query_count=1820), "conflated")

    def test_waypoints_cannot_be_continuous_full_chassis_release(self):
        self.rejected(lambda e, m, r: e["paths"][0]["segments"][0].update(certified_ranges_mm=[[0, 80]]),
                      "overstates continuous")

    def test_nonempty_added_material_residual_rejected(self):
        self.rejected(lambda e, m, r: e["native_changed_material_containment"]["checks"][-1]["native_result_counts"].update(
            faces=1), "topology counts.*nonempty")

    def test_empty_guard_count_object_rejected(self):
        self.rejected(lambda e, m, r: r["equality"]["guard_candidate_correspondence"]["checks"][0].update(
            native_result_counts={}), "topology counts.*incomplete")

    def test_empty_containment_count_object_rejected(self):
        self.rejected(lambda e, m, r: e["native_changed_material_containment"]["checks"][-1].update(
            native_result_counts={}), "topology counts.*incomplete")

    def test_guard_feature_error_rejected(self):
        self.rejected(lambda e, m, r: r["equality"]["guard_candidate_correspondence"]["checks"][0].update(
            native_feature_error_count=1), "error-free")


if __name__ == "__main__":
    unittest.main()
