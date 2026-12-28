"""Adversarial checks against retained wheel evidence; never launch CAD."""

from copy import deepcopy
import json
from pathlib import Path
import unittest
import zipfile

from validate_purchased_wheel_envelope import validate, validate_candidates


ROOT = Path(__file__).resolve().parents[1]


class WheelEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.proof = json.loads((ROOT / "design/purchased-wheel-envelope-review.json").read_text())
        cls.candidates = json.loads((ROOT / "design/purchased-wheel-candidates.json").read_text())
        with zipfile.ZipFile(ROOT / "Roller-300.nbcad") as archive:
            cls.model = json.loads(archive.read("model.json"))

    def reject(self, mutate, message):
        proof = deepcopy(self.proof)
        mutate(proof)
        with self.assertRaisesRegex(ValueError, message):
            validate(ROOT, self.model, proof)

    def reject_candidate(self, mutate, message):
        candidates = deepcopy(self.candidates)
        mutate(candidates)
        with self.assertRaisesRegex(ValueError, message):
            validate_candidates(ROOT, self.proof, candidates)

    def test_retained_evidence_and_decision_register(self):
        validate(ROOT, self.model, self.proof)
        validate_candidates(ROOT, self.proof, self.candidates)

    def test_missing_mirrored_trial_rejected(self):
        self.reject(lambda p: p["trials"].pop(), "six side/centre")

    def test_omitted_obstacle_rejected(self):
        self.reject(lambda p: p["trials"][0]["all_retained_scope"]["pairs"].pop(), "omits/adds")

    def test_duplicated_obstacle_rejected(self):
        self.reject(lambda p: p["trials"][0]["all_retained_scope"]["pairs"].append(
            p["trials"][0]["all_retained_scope"]["pairs"][0]), "duplicate/invalid")

    def test_inexact_native_query_rejected(self):
        self.reject(lambda p: p["trials"][0]["all_retained_scope"]["pairs"][0].update(exact=False),
                    "inexact")

    def test_pair_identity_swap_rejected(self):
        self.reject(lambda p: p["trials"][0]["all_retained_scope"]["pairs"][0]["pair"].update(
            occurrence_a=99999), "identity differs|stationary body/occurrence")

    def test_positive_overlap_cannot_keep_pass(self):
        self.reject(lambda p: p["trials"][0]["all_retained_scope"]["pairs"][0]["pair"].update(
            overlap_volume_mm3=.001), "pass flag differs")

    def test_nonfinite_distance_rejected(self):
        for bad in (float("nan"), float("inf"), -1, True):
            with self.subTest(value=bad):
                self.reject(lambda p: p["trials"][0]["all_retained_scope"]["pairs"][0]["pair"].update(
                    minimum_clearance_mm=bad), "Invalid native minimum_clearance")

    def test_hub_exclusion_cannot_hide_another_component(self):
        self.reject(lambda p: p["trials"][0]["current_hub_excluded_summary"].update(
            excluded_body_ids=[4, 383]), "omits more than its current hub")

    def test_shortened_endplay_sweep_rejected(self):
        self.reject(lambda p: p["gauge"].update(filled_axial_sweep_width_mm=38.608), "gauge")

    def test_wrong_gauge_bounds_rejected(self):
        self.reject(lambda p: p["trials"][0]["native_gauge_bbox"]["bbox_max"].__setitem__(1, 149),
                    "native gauge maximum")

    def test_source_substitution_rejected(self):
        self.reject(lambda p: p.update(source_sha256="0" * 64), "canonical/source")

    def test_scope_cannot_be_promoted(self):
        for key in ("physical_fit_qualified", "complete_vendor_wheel_fit_qualified",
                    "adapter_authored", "wheel_selected", "strength_qualified"):
            with self.subTest(key=key):
                self.reject(lambda p: p.update({key: True}), "promotes unqualified")

    def test_relative_historical_executable_rejected(self):
        for path in ("relative/Limo-CAD.exe", r"C:relative\Limo-CAD.exe", r"\relative\Limo-CAD.exe"):
            with self.subTest(path=path):
                self.reject(lambda p: p.update(native_executable=path), "provenance")

    def test_windows_historical_path_is_host_independent(self):
        proof = deepcopy(self.proof)
        proof["native_executable"] = r"C:\historical\Limo-CAD.exe"
        validate(ROOT, self.model, proof)

    def test_posix_historical_path_is_host_independent(self):
        proof = deepcopy(self.proof)
        proof["native_executable"] = "/historical/Limo-CAD"
        validate(ROOT, self.model, proof)

    def test_candidate_clearance_cannot_be_inflated(self):
        self.reject_candidate(lambda c: c["native_body_band_review"]["trial_summaries"][1].update(
            minimum_excluding_hub_clearance_mm=30), "candidate minimum")

    def test_candidate_cannot_drop_shaft_width_lower_bound(self):
        self.reject_candidate(lambda c: c["native_body_band_review"]["trial_summaries"][0].update(
            known_band_and_uncut_shaft_envelope_lower_bound_mm=299.008), "lower_bound")

    def test_candidate_cannot_erase_hub_collision(self):
        self.reject_candidate(lambda c: c["native_body_band_review"]["trial_summaries"][0].update(
            all_retained_scope_pass=True, blocking_current_hub_body_ids=[]), "pass/blockers")

    def test_candidate_cannot_invent_complete_fit_or_selection(self):
        self.reject_candidate(lambda c: c["native_body_band_review"].update(
            complete_vendor_wheel_fit_qualified=True), "promotes complete fit")
        self.reject_candidate(lambda c: c.update(candidate_selected=True), "promotes unqualified")

    def test_candidate_query_count_cannot_double_count(self):
        self.reject_candidate(lambda c: c["native_body_band_review"].update(
            exact_pair_queries=792), "query count")

    def test_candidate_summary_needs_both_sides_once(self):
        self.reject_candidate(lambda c: c["native_body_band_review"]["trial_summaries"].__setitem__(
            3, c["native_body_band_review"]["trial_summaries"][0]), "identity/pass")

    def test_unscreened_study_preference_rejected(self):
        self.reject_candidate(lambda c: c["native_body_band_review"].update(
            preferred_next_interface_trial_center_y_mm=[133, -133]), "screened mirrored")

    def test_malformed_evidence_reports_value_error(self):
        self.reject(lambda p: p.update(trials=None), "six side/centre")
        self.reject_candidate(lambda c: c.update(native_body_band_review=None), "Malformed")


if __name__ == "__main__":
    unittest.main()
