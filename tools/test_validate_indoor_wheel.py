"""Regressions for stale NIW3 reports and unsafe release omissions."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import validate_indoor_wheel as gate
from prepare_holder_projects import placed_normal_meshes


ROOT = Path(__file__).resolve().parents[1]


class IndoorWheelEvidenceTests(unittest.TestCase):
    def test_edited_json_totals_cannot_override_saved_slicer_mass(self):
        summary = gate.load(ROOT, gate.STUDY/"slicing/niw3/slice-review.json")
        summary = deepcopy(summary)
        summary["parts"]["wheel-core"]["grams_including_supports_and_brim"] += 10
        summary["parts"]["wheel-core"]["material_cost_usd"] += .2299
        summary["total_printed_kit_mass_g"] += 10
        summary["total_material_cost_usd"] += .2299
        original = gate.load

        def edited(root, path):
            data = original(root, path)
            if Path(path).as_posix().endswith("wheel-core/slice-report.json"):
                data["estimate_grams_including_supports_brim"] += 10
                data["material_cost_usd"] += .2299
            return data

        with patch.object(gate, "load", side_effect=edited):
            with self.assertRaisesRegex(ValueError, "saved3MF mass"):
                gate.validate_kit(ROOT, summary)

    def test_changed_placement_cannot_hide_behind_matching_source_hash(self):
        folder = ROOT/gate.STUDY/"slicing/niw3/wheel-core"
        proof = json.loads((folder/"slice-report.json").read_text(encoding="utf-8"))
        triangles = placed_normal_meshes(folder/"wheel-core-placement.3mf")[0]
        triangles[0][0][0] += .5
        with self.assertRaisesRegex(ValueError, "STL to saved manufacturing geometry"):
            gate.source_to_placement(ROOT, proof, triangles)

    def test_partial_print_total_is_rejected(self):
        summary = gate.load(ROOT, gate.STUDY/"slicing/niw3/slice-review.json")
        del summary["parts"]["fixed-spindle"]
        with self.assertRaisesRegex(ValueError, "all seven"):
            gate.validate_kit(ROOT, summary)

    def test_empty_physical_gate_list_is_rejected(self):
        original = gate.load

        def edited(root, path):
            data = original(root, path)
            if Path(path).name == "requirements.json":
                data["physical_release"]["gates"] = []
            return data

        with patch.object(gate, "load", side_effect=edited):
            with self.assertRaisesRegex(ValueError, "physical acceptance"):
                gate.validate(ROOT)

    def test_sliced_coupon_cannot_use_another_coupons_native_record(self):
        coupons = gate.load(ROOT, gate.STUDY/"coupons/coupon-review.json")
        coupons["coupons"][0]["STL"] = deepcopy(coupons["coupons"][-1]["STL"])
        with self.assertRaisesRegex(ValueError, "does not match its native coupon record"):
            gate.validate_coupon_plates(ROOT, coupons)


class RootReliefEvidenceTests(unittest.TestCase):
    """Tampering must not inherit donor clearance or donor manufacturing proof."""

    @classmethod
    def setUpClass(cls):
        cls.relief = gate.load(ROOT, gate.STUDY/"native-root-relief.json")
        cls.donor = gate.native_model(ROOT/cls.relief["donor_project"])
        cls.candidate = gate.native_model(ROOT/cls.relief["project"])

    def reject_native_change(self, change, message):
        candidate = deepcopy(self.candidate)
        change(candidate)
        with self.assertRaisesRegex(ValueError, message):
            gate.native_subtractions(self.donor, candidate, self.relief["cuts"], label="test")

    def test_actual_r1_is_only_the_declared_native_subtraction(self):
        gate.native_subtractions(self.donor, self.candidate, self.relief["cuts"], label="test")

    def test_original_geometry_edit_cannot_inherit_monotonic_clearance(self):
        self.reject_native_change(lambda m: m["extrudes"][0]["extent"].update(distance=900),
                                  "changed donor native history")

    def test_join_is_not_a_subtractive_clearance_transfer(self):
        self.reject_native_change(lambda m: m["body_features"][-1].update(operation="join"),
                                  "exact subtractive Boolean")

    def test_unbound_extra_native_geometry_is_rejected(self):
        self.reject_native_change(lambda m: m["revolves"].append({"feature_id":99999}),
                                  "unbound new geometry")

    def test_reported_cut_box_cannot_hide_a_different_saved_rectangle(self):
        def change(m):
            m["sketches"][-1]["snapshot"]["entities"][1][1]["position"]["x"] = 4
        self.reject_native_change(change, "cutter rectangle geometry")

    def test_reported_cut_box_cannot_hide_a_different_saved_translation(self):
        self.reject_native_change(lambda m: m["body_features"][-2]["translation"].update(y=124),
                                  "cutter placement")

    def test_cut_cannot_modify_another_part(self):
        self.reject_native_change(lambda m: m["body_features"][-1].update(target_body_id=1),
                                  "exact subtractive Boolean")

    def test_rolled_back_relief_cannot_claim_the_cut_exists(self):
        self.reject_native_change(lambda m: m["document"]["history"].update(rollback_index=470),
                                  "rolled back")

    def test_occurrence_move_cannot_hide_behind_unchanged_body_history(self):
        def change(m):
            m["assembly"]["component_structure"]["occurrences"][0]["local_pose"]["translation"][0] += 1
        self.reject_native_change(change, "occurrence geometry/poses")

    def test_final_kit_cannot_edit_a_reused_donor_part(self):
        original = gate.load
        def edited(root,path):
            data = original(root,path)
            if Path(path) == gate.STUDY/"slicing/niw3-r1/slice-review.json":
                data["parts"]["wheel-core"]["grams_including_supports_and_brim"] += 1
            return data
        with patch.object(gate,"load",side_effect=edited):
            with self.assertRaisesRegex(ValueError,"changed a reused donor slice"):
                gate.validate_r1_kit(ROOT,self.relief)

    def test_final_kit_cannot_use_the_old_stator_revision(self):
        original = gate.load
        def edited(root,path):
            data = original(root,path)
            if Path(path) == gate.STUDY/"slicing/niw3-r1/slice-review.json":
                data["parts"]["fixed-spindle"]["source_revision"] = "niw3"
            return data
        with patch.object(gate,"load",side_effect=edited):
            with self.assertRaisesRegex(ValueError,"part revision differs"):
                gate.validate_r1_kit(ROOT,self.relief)

    def test_r1_json_totals_cannot_override_actual_resliced_stator(self):
        summary = gate.load(ROOT,gate.STUDY/"slicing/niw3-r1/slice-review.json")
        summary["parts"]["fixed-spindle"]["grams_including_supports_and_brim"] += 10
        summary["parts"]["fixed-spindle"]["material_cost_usd"] += .2299
        summary["total_printed_kit_mass_g"] += 10
        summary["total_material_cost_usd"] += .2299
        original = gate.load
        def edited(root,path):
            data = original(root,path)
            if Path(path) == gate.STUDY/"slicing/niw3-r1/fixed-spindle/slice-report.json":
                data["estimate_grams_including_supports_brim"] += 10
                data["material_cost_usd"] += .2299
            return data
        with patch.object(gate,"load",side_effect=edited):
            with self.assertRaisesRegex(ValueError,"saved3MF mass"):
                gate.validate_kit(ROOT,summary,variant="niw3-r1")


class FinalR1LinkageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.relief = gate.load(ROOT,gate.STUDY/"native-root-relief.json")
        cls.full = gate.load(ROOT,gate.STUDY/"chassis-integration-R1.json")

    def localization_change(self, change):
        original = gate.load
        def edited(root,path):
            data = original(root,path)
            if Path(path) == gate.STUDY/"native-belt-localization-R1.json":
                change(data)
            return data
        return patch.object(gate,"load",side_effect=edited)

    def test_full_candidate_cannot_claim_another_printed_stator(self):
        full = deepcopy(self.full)
        full["standalone_R1_equivalence"]["source_R1_project"]["sha256"] = self.relief["donor_project_sha256"]
        with self.assertRaisesRegex(ValueError,"standalone/full-module equivalence"):
            gate.validate_r1_source_linkage(ROOT,self.relief,full)

    def test_missing_noncore_belt_query_is_not_complete_localization(self):
        with self.localization_change(lambda r:r["noncore_exact_pairs"].pop()):
            with self.assertRaisesRegex(ValueError,"query coverage"):
                gate.validate_belt_localization(ROOT,self.relief)

    def test_nonempty_native_remainder_is_not_radial_containment(self):
        def change(r):
            r["original_48T_native_radial_containment"]["raw_native_topology"]["faces"] = ["remaining face"]
        with self.localization_change(change):
            with self.assertRaisesRegex(ValueError,"not literally empty"):
                gate.validate_belt_localization(ROOT,self.relief)

    def test_reported_radius_cannot_hide_a_larger_native_exclusion(self):
        original = gate.native_model
        def edited(path):
            model = original(path)
            if Path(path).name == "native-right-belt-localization-witness.limo":
                model["sketches"][-2]["snapshot"]["entities"][0][1]["radius"] = 26
            return model
        with patch.object(gate,"native_model",side_effect=edited):
            with self.assertRaisesRegex(ValueError,"annulus/cylinder sketch"):
                gate.validate_belt_localization(ROOT,self.relief)

    def test_belt_distance_must_match_native_closest_points(self):
        def change(r):
            r["noncore_exact_pairs"][0]["native_query"]["pair"]["minimum_clearance_mm"] += 1
        with self.localization_change(change):
            with self.assertRaisesRegex(ValueError,"points disagree"):
                gate.validate_belt_localization(ROOT,self.relief)

    def test_positive_donor_difference_cannot_be_reported_as_zero(self):
        with self.localization_change(lambda r:r.update(donor_positive_right_difference_overlap_volume_mm3=0)):
            with self.assertRaisesRegex(ValueError,"positive right-belt difference"):
                gate.validate_belt_localization(ROOT,self.relief)

    def test_new_capture_cannot_use_donor_geometry(self):
        original = gate.load
        def edited(root,path):
            data = original(root,path)
            if Path(path) == gate.STUDY/"native-captures.json":
                row = next(i for i in data["images"] if i["path"].endswith("NIW3-R1-root-native.png"))
                row["source_project"] = self.relief["donor_project"]
                row["source_project_sha256"] = self.relief["donor_project_sha256"]
            return data
        with patch.object(gate,"load",side_effect=edited):
            with self.assertRaisesRegex(ValueError,"stale donor geometry"):
                gate.validate_captures(ROOT,self.relief,self.full)


if __name__ == "__main__":
    unittest.main()
