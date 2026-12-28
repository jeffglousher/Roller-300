"""Tamper tests for the exact adopted fixture subtraction and retained donors."""

from copy import deepcopy
import json
from pathlib import Path
import unittest
import zipfile
import hood_source_transfer as hood

from fixture_source_transfer import (TRANSFER_PATH, SOURCE_MODEL_SEMANTIC_SHA,
    DONOR_PATHS, semantic_digest, prior_metadata_model, validate_transfer, validate_donor)
from check_current_state import Check


ROOT = Path(__file__).resolve().parents[1]


class FixtureTransferTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with zipfile.ZipFile(ROOT/"Roller-300.nbcad") as archive:
            cls.model = json.loads(archive.read("model.json"))
        cls.current_model = deepcopy(cls.model)
        if len(cls.model["document"]["history"]["features"]) != 2690:
            # Retain every original fixture assertion against its exact S30
            # source; only the reviewed S31 reverse patch can recover it.
            cls.model = hood.prior_metadata_model(cls.model)
        cls.proof = json.loads((ROOT/TRANSFER_PATH).read_text())
        cls.sha = cls.proof["source_sha256"]

    def rejected(self, mutate, message):
        proof,model = deepcopy(self.proof),deepcopy(self.model)
        mutate(proof,model)
        with self.assertRaisesRegex(ValueError,message):
            validate_transfer(proof,model,self.sha)

    def test_current_and_exact_retained_source(self):
        source = validate_transfer(self.proof,self.model,self.sha)
        self.assertEqual(semantic_digest(source),SOURCE_MODEL_SEMANTIC_SHA)
        self.assertEqual(len(source["views"]),37)

    def test_wrong_target_rejected(self):
        self.rejected(lambda e,m:m["extrudes"][-1].update(target_body_ids=[32]),"373-only")

    def test_short_relief_rejected(self):
        self.rejected(lambda e,m:m["extrudes"][-1].update(extent={"type":"distance","distance":13}),"373-only")

    def test_join_rejected(self):
        self.rejected(lambda e,m:m["extrudes"][-1].update(operation="join"),"373-only")

    def test_flipped_relief_rejected(self):
        self.rejected(lambda e,m:m["extrudes"][-1].update(flip=True),"373-only")

    def test_wrong_datum_rejected(self):
        self.rejected(lambda e,m:m["sketches"][-1]["plane"].update(datum_id=776),"datum")

    def test_wrong_footprint_rejected(self):
        def mutate(e,m):
            point = next(x[1] for x in m["sketches"][-1]["snapshot"]["entities"] if x[1]["type"]=="point")
            point["position"]["x"] += .1
        self.rejected(mutate,"footprints")

    def test_solver_parameter_mutation_cannot_rebind_current_fingerprint(self):
        def mutate(e,m):
            m["sketches"][-1]["snapshot"]["params"]["params"][0]["value"] += 1
            e["current_model_semantic_sha256"] = semantic_digest(m)
        self.rejected(mutate,"metadata fingerprints")

    def test_omitted_profile_rejected(self):
        self.rejected(lambda e,m:m["extrudes"][-1].update(profile_indices=[0]),"373-only")

    def test_suppressed_relief_rejected(self):
        self.rejected(lambda e,m:m["document"]["history"]["features"][-1].update(suppressed=True),"one sketch")

    def test_old_geometry_rejected(self):
        self.rejected(lambda e,m:m["extrudes"][0].update(flip=not m["extrudes"][0]["flip"]),"retained S29")

    def test_assembly_mutation_rejected(self):
        self.rejected(lambda e,m:m["assembly"]["component_structure"]["occurrences"][0]["local_pose"]["translation"].__setitem__(0,.1),"retained S29")

    def test_saved_view_mutation_rejected(self):
        self.rejected(lambda e,m:m["views"][0]["camera"]["position"].__setitem__(0,m["views"][0]["camera"]["position"][0]+.1),"retained S29")

    def test_nonempty_native_cut_rejected(self):
        self.rejected(lambda e,m:e["native_fixture_subset"]["current_minus_prior"]["native_result_counts"].update(faces=1),"complete, empty")

    def test_incomplete_native_cut_rejected(self):
        self.rejected(lambda e,m:e["native_fixture_subset"]["current_minus_prior"].update(native_result_counts={}),"complete, empty")

    def test_native_participant_reuse_rejected(self):
        self.rejected(lambda e,m:e["native_fixture_subset"]["current_minus_prior"].update(native_tool_body_id=e["native_fixture_subset"]["current_minus_prior"]["native_target_body_id"]),"complete, empty")

    def test_current_step_swap_rejected(self):
        self.rejected(lambda e,m:e["native_fixture_subset"]["current_minus_prior"].update(target_STEP_sha256="f"*64),"complete, empty")

    def test_unchanged_mesh_claim_rejected(self):
        self.rejected(lambda e,m:e["native_fixture_subset"].update(current_ordered_float32_vertex_payload_sha256=e["native_fixture_subset"]["prior_ordered_float32_vertex_payload_sha256"]),"mesh/closed-solid")

    def test_coarse_native_tessellation_rejected(self):
        self.rejected(lambda e,m:e["native_fixture_subset"]["current_fixture_STEP"]["definition_mesh"]["native_arguments"].update(linear_deflection=.15),"tessellation")

    def test_runtime_relabel_rejected(self):
        self.rejected(lambda e,m:e.update(native_executable_sha256="f"*64),"runtime")

    def test_complete_kit_release_rejected(self):
        self.rejected(lambda e,m:e.update(complete_kit_release=True),"physical gate")

    def test_donor_allowlist_expansion_rejected(self):
        self.rejected(lambda e,m:e["retained_native_donors"].update({"elsewhere.json":{}}),"allowlist")

    def test_donor_query_relabel_rejected(self):
        path = DONOR_PATHS[0]
        donor = json.loads((ROOT/path).read_text())
        validate_donor(self.proof,donor,path)
        donor["source_sha256"] = self.sha
        with self.assertRaisesRegex(ValueError,"donor content differs"):
            validate_donor(self.proof,donor,path)

    def test_checker_accepts_only_exact_retained_source(self):
        path = DONOR_PATHS[0]
        donor = json.loads((ROOT/path).read_text())
        checker = Check(ROOT)
        checker.model = deepcopy(self.current_model)
        self.assertTrue(checker.native_source_binding(donor,path))
        self.assertFalse(checker.errors)

    def test_checker_cannot_relabel_donor_as_current_query(self):
        path = DONOR_PATHS[0]
        donor = json.loads((ROOT/path).read_text())
        donor.update(source_sha256=self.sha,revision="S30",features=2690)
        checker = Check(ROOT)
        checker.model = deepcopy(self.current_model)
        self.assertFalse(checker.native_source_binding(donor,path))

    def test_checker_rejects_modified_donor_distance(self):
        path = DONOR_PATHS[0]
        donor = json.loads((ROOT/path).read_text())
        donor["samples"][0]["pairs"][0]["minimum_clearance_mm"] += .1
        checker = Check(ROOT)
        checker.model = deepcopy(self.current_model)
        self.assertFalse(checker.native_source_binding(donor,path))

    def test_checker_rejects_unrelated_old_source(self):
        donor = json.loads((ROOT/DONOR_PATHS[0]).read_text())
        checker = Check(ROOT)
        checker.model = deepcopy(self.current_model)
        self.assertFalse(checker.native_source_binding(donor,"arbitrary.json"))


if __name__ == "__main__":
    unittest.main()
