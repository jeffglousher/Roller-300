"""Tamper checks around current native fixture provenance and remaining parts."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from fixture_source_transfer import TRANSFER_PATH
from first_article_print_validation import (PROJECT_PATH, PLACEMENT_AUDIT_PATH,
    validate_selected_stage3, validate_first_article_print_dependencies, maximum_error)


ROOT = Path(__file__).resolve().parents[1]


class FirstArticlePrintTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.transfer = json.loads((ROOT/TRANSFER_PATH).read_text())
        cls.audit = json.loads((ROOT/PLACEMENT_AUDIT_PATH).read_text())
        mesh = cls.transfer["native_fixture_subset"]["current_fixture_STEP"]["definition_mesh"]
        cls.meshes = [{"native_body_id":373,"file":mesh["path"],"sha256":mesh["sha256"],
            "ordered_float32_vertex_payload_sha256":mesh["ordered_float32_vertex_payload_sha256"],
            "triangles":mesh["triangles"]}]
        cls.stage = {"project":PROJECT_PATH,"sha256":hashlib.sha256((ROOT/PROJECT_PATH).read_bytes()).hexdigest(),
                     "physical_print":False}

    def rejected_audit(self, mutate, message):
        audit = deepcopy(self.audit)
        mutate(audit)
        original = Path.read_text
        def read(path,*args,**kwargs):
            return json.dumps(audit) if path.resolve() == (ROOT/PLACEMENT_AUDIT_PATH).resolve() else original(path,*args,**kwargs)
        with patch.object(Path,"read_text",read):
            with self.assertRaisesRegex(ValueError,message):
                validate_selected_stage3(ROOT,self.stage,self.transfer,self.meshes)

    def test_actual_fine_native_placement_and_sliced_project(self):
        result = validate_selected_stage3(ROOT,self.stage,self.transfer,self.meshes)
        self.assertEqual(result["normal_body_ids"],[9,373,378,383])
        self.assertEqual(result["native_fixture_triangles"],9820)
        self.assertEqual(result["maximum_native_to_placement_difference_mm"],0)

    def test_old_baseline_cannot_be_selected(self):
        stage = dict(self.stage,project="first-prints/corrected-full-fit-2026-10-06/Roller-300-full-fit-corrected.3mf")
        with self.assertRaisesRegex(ValueError,"current remaining"):
            validate_selected_stage3(ROOT,stage,self.transfer,self.meshes)

    def test_physical_print_gate_cannot_be_promoted(self):
        with self.assertRaisesRegex(ValueError,"physical gate"):
            validate_selected_stage3(ROOT,dict(self.stage,physical_print=True),self.transfer,self.meshes)

    def test_coarse_definition_metadata_rejected(self):
        meshes = deepcopy(self.meshes)
        meshes[0]["triangles"] = 4786
        with self.assertRaisesRegex(ValueError,"fine native export"):
            validate_selected_stage3(ROOT,self.stage,self.transfer,meshes)

    def test_duplicate_remaining_body_rejected(self):
        self.rejected_audit(lambda d:d["normal_parts"][0].update(native_body_id=378),"part set")

    def test_reused_gate_missing_rejected(self):
        self.rejected_audit(lambda d:d["reused_gate_body_ids"].pop(),"part set")

    def test_axis_swap_rejected(self):
        self.rejected_audit(lambda d:d["native_to_original_fixture_local"].update(output_axis_source_axis=[0,1,2]),"centering/orientation")

    def test_recentered_fixture_rejected(self):
        self.rejected_audit(lambda d:d["native_to_original_fixture_local"]["offset_mm"].__setitem__(0,-30.1),"centering/orientation")

    def test_fixture_build_shift_rejected(self):
        self.rejected_audit(lambda d:next(x for x in d["normal_parts"] if x["native_body_id"]==373).update(original_build_transform="1 0 0 0 1 0 0 0 1 75.1 139 52.5"),"original fixture")

    def test_false_unchanged_fixture_claim_rejected(self):
        self.rejected_audit(lambda d:next(x for x in d["normal_parts"] if x["native_body_id"]==373).update(unchanged_original_geometry_and_placement=True),"falsely claims")

    def test_retained_body_labels_cannot_be_swapped(self):
        def mutate(data):
            data["normal_parts"][0]["native_body_id"],data["normal_parts"][1]["native_body_id"] = 378,383
        self.rejected_audit(mutate,"retained body identity")

    def test_nonfinite_triangle_difference_fails_closed(self):
        left = [[[0.,0.,0.],[1.,0.,0.],[0.,1.,0.]]]
        for value in (float("nan"),float("inf"),float("-inf")):
            right = deepcopy(left)
            right[0][2][2] = value
            self.assertEqual(maximum_error(left,right),float("inf"))

    def installation_stages(self):
        rows = json.loads((ROOT/"design/interior-refit-2026-10-10/assembly-register.json").read_text())["ordered_installation_stages"]
        return {row["id"]:row for row in rows}

    def test_actual_part_availability_dependencies(self):
        self.assertTrue(validate_first_article_print_dependencies(self.installation_stages()))

    def test_input_closure_requires_later_outboard_cap(self):
        stages = self.installation_stages()
        stages["DRIVE03"]["requires_stage_ids"].remove("PRINT03")
        with self.assertRaisesRegex(ValueError,"DRIVE03.*body378"):
            validate_first_article_print_dependencies(stages)

    def test_output_hub_assembly_requires_later_pulley(self):
        stages = self.installation_stages()
        stages["DRIVE05"]["requires_stage_ids"].remove("PRINT03")
        with self.assertRaisesRegex(ValueError,"DRIVE05.*body9"):
            validate_first_article_print_dependencies(stages)

    def check_kit(self, mutate=None):
        from check_current_state import Check
        check = Check(ROOT)
        kit = check.load_json("design/interior-refit-2026-10-10/assembly-register.json")
        harness = check.load_json("design/interior-refit-2026-10-10/harness-register.json")
        check.load_json("first-prints/meshes/manifest.json")
        check.bom_ids = {row["id"] for row in check.load_json("parts-sources.json")["bom"]["rows"]}
        if mutate:
            mutate(kit)
        check.kit_contract(kit,harness)
        return check.errors

    def test_descriptive_gate_semantics_are_not_stage_references(self):
        self.assertEqual(self.check_kit(),[])

    def test_unknown_actual_stage_gate_still_rejected(self):
        errors = self.check_kit(lambda kit:kit["ordered_installation_stages"][0]["completion_gate_ids"].append("G_MISSING"))
        self.assertTrue(any("unknown references" in error and "G_MISSING" in error for error in errors),errors)

    def test_missing_stage_local_completion_criteria_rejected(self):
        errors = self.check_kit(lambda kit:kit["ordered_installation_stages"][0].update(stage_local_completion_criteria=[]))
        self.assertTrue(any("PRINT01: stage-local completion criteria" in error for error in errors),errors)


if __name__ == "__main__":
    unittest.main()
