"""Check enclosure custody and anomaly bookkeeping; optional installed-native probe.

Set ROLLER300_NATIVE_ENCLOSURE_PROBE=1 to reproduce the finite body456 distance
anomaly in one owned helper. The saved document and original STEP stay untouched.
"""

from copy import deepcopy
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import validate_added_material_drive_sweep as proof


NEUTRAL = {"translation": [0, 0, 0], "rotation": [0, 0, 0, 1]}


def pair(distance=0, collision=False):
    return {"body_a": 1, "body_b": 2, "occurrence_a": 1, "occurrence_b": 2,
            "minimum_clearance_mm": distance, "overlap_volume_mm3": int(collision),
            "interfering": collision}


class FakeNative:
    def __init__(self):
        self.metrics = {body: {"id": body, "bbox_min": [1, 2, 3], "bbox_max": [4, 5, 6],
                               "triangle_count": 12, "vertex_count": 36} for body in (1, 2, 3)}
        self.pose = {body: deepcopy(NEUTRAL) for body in self.metrics}
        self.faces, self.mesh_positions = [], []
        self.response = pair(10)

    def call(self, tool, arguments):
        if tool == "assembly_document":
            return {"component_structure": {
                "definitions": [{"id": body, "body_ids": [body],
                                 "local_coordinate_system": NEUTRAL} for body in self.metrics],
                "occurrences": [{"id": body, "component_id": body, "local_pose": self.pose[body]}
                                for body in self.metrics]}}
        if tool == "cad_compare_solids":
            return {"bodies": list(self.metrics.values()), "error_count": 0}
        if tool == "solid_combine":
            return {"body": {"id": 2, "faces": self.faces, "edges": [],
                             "mesh": {"positions": self.mesh_positions, "indices": []}}}
        if tool == "assembly_interference_check":
            return {"exact": True, "pairs": [self.response]}
        raise AssertionError(tool)


class EnclosureBookkeepingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "body456.step"
        self.path.write_bytes(b"native STEP binding fixture")
        self.client, self.records = FakeNative(), []
        self.enclosures = proof.VerifiedNativeSourceEnclosures(
            self.client, {456: {"path": str(self.path), "sha256": proof.digest(self.path)}},
            {456: 1}, .1, self.records)
        self.import_patch = patch.object(proof, "import_one", return_value=2)
        self.prism_patch = patch.object(proof, "native_prism",
                                        return_value=(3, [], deepcopy(self.client.metrics[3])))
        self.import_patch.start()
        self.prism_patch.start()
        self.addCleanup(self.import_patch.stop)
        self.addCleanup(self.prism_patch.stop)

    def test_cache_reuse_retains_one_native_containment_witness(self):
        self.assertEqual(self.enclosures.get(456), 3)
        self.assertEqual(self.enclosures.get(456), 3)
        self.assertEqual(len(self.records), 1)
        self.assertEqual(self.records[0]["validated_cache_reuse_count"], 1)

    def test_cached_enclosure_rejects_changed_step_bytes(self):
        self.enclosures.get(456)
        self.path.write_bytes(b"changed source")
        with self.assertRaisesRegex(ValueError, "STEP binding changed"):
            self.enclosures.get(456)

    def test_cached_enclosure_rejects_source_or_enclosure_pose_change(self):
        self.enclosures.get(456)
        for body in (1, 3):
            self.client.pose[body]["translation"][2] = 1
            with self.assertRaisesRegex(ValueError, "neutral world datum"):
                self.enclosures.get(456)
            self.client.pose[body] = deepcopy(NEUTRAL)

    def test_cached_enclosure_rejects_native_body_identity_change(self):
        self.enclosures.get(456)
        self.enclosures.native[456] = 2
        with self.assertRaisesRegex(ValueError, "identity or native geometry changed"):
            self.enclosures.get(456)

    def test_cached_enclosure_rejects_native_shape_metrics_change(self):
        self.enclosures.get(456)
        # Replace rather than mutate the retained witness object.
        self.client.metrics[3] = {**self.client.metrics[3], "triangle_count": 14}
        with self.assertRaisesRegex(ValueError, "enclosure geometry changed"):
            self.enclosures.get(456)

    def test_nonempty_native_cut_or_residual_mesh_cannot_prove_containment(self):
        for attribute in ("faces", "mesh_positions"):
            setattr(self.client, attribute, [1])
            with self.assertRaisesRegex(ValueError, "did not contain"):
                self.enclosures.get(456)
            setattr(self.client, attribute, [])

    def test_nonfinite_native_display_bounds_are_rejected(self):
        self.client.metrics[1]["bbox_min"][0] = float("inf")
        with self.assertRaisesRegex(ValueError, "finite enclosure candidates"):
            self.enclosures.get(456)

    def test_query_identity_is_verified(self):
        self.client.response["body_a"] = 3
        with self.assertRaisesRegex(ValueError, "identity differs"):
            proof.exact_native_pair(self.client, 1, 2)

    def test_alternate_witness_keeps_zero_raw_distance_and_rejects_collision(self):
        for witness in (pair(150), pair(0, True), pair(0)):
            with patch.object(proof, "exact_native_pair", side_effect=[pair(0), witness]):
                record = proof.clearance_basis(self.client, 456, 2, self.enclosures, .01)
            self.assertEqual(record["native_pair"]["minimum_clearance_mm"], 0)
            self.assertEqual(record["distance_basis"], "verified_native_enclosure")
            self.assertEqual(record["verified_positive_clearance"], witness["minimum_clearance_mm"] > .01)


@unittest.skipUnless(os.environ.get("ROLLER300_NATIVE_ENCLOSURE_PROBE") == "1",
                     "Set ROLLER300_NATIVE_ENCLOSURE_PROBE=1 for an owned native helper")
class InstalledNativeEnclosureProbe(unittest.TestCase):
    def test_body456_zero_distance_with_repeated_verified_enclosure(self):
        source = Path(os.environ["TEMP"]) / "roller300-service-native-s28/body-456.step"
        self.assertEqual(proof.digest(source), "05cf085685dee6425f67409a4ea9853b36afd9ca05345e350b631f94164f2125")
        with tempfile.TemporaryDirectory() as directory:
            owned_copy = Path(directory) / "owned-body456.step"
            owned_copy.write_bytes(source.read_bytes())
            with proof.NativeCadClient(timeout_seconds=300) as client:
                native = {456: proof.import_one(client, owned_copy)}
                cover, calls, metrics = proof.native_prism(
                    client, "Previously anomalous A04 inverse cover", [4.4, 57.2, 9.9], [15.6, 62.8, 153.1])
                records = []
                enclosures = proof.VerifiedNativeSourceEnclosures(client,
                    {456: {"path": str(owned_copy), "sha256": proof.digest(owned_copy)}}, native, .1, records)
                pairs = [proof.clearance_basis(client, 456, cover, enclosures, .01) for _ in range(2)]
                self.assertTrue(all(row["native_pair"]["minimum_clearance_mm"] == 0 for row in pairs))
                self.assertTrue(all(row["verified_positive_clearance"] for row in pairs))
                self.assertTrue(all(row["verified_continuous_clearance_lower_bound_mm"] > 148 for row in pairs))
                self.assertEqual(len(records), 1)
                self.assertEqual(records[0]["validated_cache_reuse_count"], 1)
                original = owned_copy.read_bytes()
                owned_copy.write_bytes(b"stale STEP")
                with self.assertRaisesRegex(ValueError, "STEP binding changed"):
                    enclosures.get(456)
                owned_copy.write_bytes(original)
                occurrence = proof.occurrence_map(client)[native[456]]
                proof.checked(client, "assembly_set_occurrence_pose", {
                    "occurrence_id": occurrence,
                    "local_pose": {"translation": [0, 0, 1], "rotation": [0, 0, 0, 1]}})
                with self.assertRaisesRegex(ValueError, "neutral world datum"):
                    enclosures.get(456)
                proof.checked(client, "assembly_set_occurrence_pose", {
                    "occurrence_id": occurrence, "local_pose": NEUTRAL})
                self.assertEqual(proof.checked(client, "cad_compare_solids")["error_count"], 0)
            evidence = {"native_executable_sha256": proof.digest(
                        Path.home() / "AppData/Local/limo-cad/bevy/Limo-CAD.exe"),
                        "body456_STEP_sha256": proof.digest(source), "native_cover_calls": calls,
                        "native_cover_metrics": metrics, "pairs": pairs, "enclosures": records,
                        "stale_STEP_reuse_rejected": True, "moved_source_reuse_rejected": True,
                        "owned_native_helper_closed": True, "shared_desktop_modified": False}
            (Path(os.environ["TEMP"]) / "roller300-verified-enclosure-regression.json").write_text(
                json.dumps(evidence, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    unittest.main()
