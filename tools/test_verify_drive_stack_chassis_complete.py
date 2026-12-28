"""Recovery guards for invalid native witnesses and independent topology."""
from copy import deepcopy
import json
import unittest
from unittest.mock import patch

import verify_drive_stack_chassis_complete as gate


FIRST = {"body_id": 10, "occurrence_id": 110}
SECOND = {"body_id": 20, "occurrence_id": 120}
SCENE = {10: {"bbox_min": [0, 0, 0], "bbox_max": [1, 1, 1]},
         20: {"bbox_min": [2, 0, 0], "bbox_max": [3, 1, 1]}}


def raw_pair(**changes):
    pair = {"body_a": 10, "body_b": 20, "minimum_clearance_mm": 1,
            "overlap_volume_mm3": 0, "interfering": False,
            "closest_point_a": [1, .5, .5], "closest_point_b": [2, .5, .5]}
    pair.update(changes)
    return pair


class Client:
    def __init__(self, pair):
        self.pair = pair

    def call(self, name, args):
        if name != "assembly_interference_check":
            raise AssertionError(name)
        return {"exact": True, "pairs": [deepcopy(self.pair)]}


class RecoveryTests(unittest.TestCase):
    def audit(self, pair, *, empty=True):
        audit = gate.Audit(Client(pair), {"native_boolean_ledger": []})
        audit.boolean = lambda *a: {"id": 7, "empty_native_topology": empty}
        return audit

    def test_invalid_witness_empty_common_disjoint_but_unqualified(self):
        raw = raw_pair(closest_point_a=[1, 9, .5], closest_point_b=[2, 9, .5])
        audit = self.audit(raw)
        row = audit.pair(FIRST, SECOND, "invalid", SCENE)
        self.assertTrue(row["nominal_containment_closed"])
        self.assertFalse(row["nominal_margin_or_allowed_contact_pass"])
        self.assertEqual(row["boundary"]["pair"], raw)
        self.assertFalse(row["boundary"]["boundary_query_valid"])
        check = row["boundary"]["spatial_witness_check"]
        self.assertEqual(check["requested_first"], FIRST)
        self.assertEqual(check["requested_second"], SECOND)
        self.assertGreater(check["body_point_checks"][0]["excess_mm"][1], 0)

    def test_clear_or_invalid_boundary_nonempty_common_blocked(self):
        for pair in (raw_pair(), raw_pair(closest_point_a=[1, 9, .5], closest_point_b=[2, 9, .5])):
            with self.subTest(pair=pair):
                row = self.audit(pair, empty=False).pair(FIRST, SECOND, "nonempty", SCENE)
                self.assertFalse(row["nominal_containment_closed"])
                self.assertFalse(row["nominal_margin_or_allowed_contact_pass"])
                self.assertEqual(row["native_Common_ledger_id"], 7)

    def test_allowed_contact_invalid_distance_does_not_pass(self):
        pair = raw_pair(minimum_clearance_mm=0, closest_point_a=[1, 8, .5], closest_point_b=[1, 8, .5])
        row = self.audit(pair).pair(FIRST, SECOND, "contact", SCENE, allow_contact=True)
        self.assertFalse(row["intentional_zero_distance_interface_contact"])
        self.assertFalse(row["nominal_margin_or_allowed_contact_pass"])

    def test_unreviewed_zero_distance_frame_contacts_are_blocked(self):
        scene = {10: SCENE[10], 20: SCENE[10]}
        pair = raw_pair(minimum_clearance_mm=0, closest_point_a=[1, .5, .5], closest_point_b=[1, .5, .5])
        for retained in (437, 440):
            row = self.audit(pair).pair(FIRST, SECOND, f"candidate-frame:retained:{retained}", scene)
            self.assertTrue(row["boundary"]["boundary_query_valid"])
            self.assertFalse(row["nominal_margin_or_allowed_contact_pass"])

    def test_reversed_native_order_maps_translation_by_body(self):
        pair = raw_pair(body_a=20, body_b=10, minimum_clearance_mm=4,
                        closest_point_a=[5, .5, .5], closest_point_b=[1, .5, .5])
        result = gate.checked_boundary(Client(pair), FIRST, SECOND, SCENE, {}, offset=3)
        self.assertTrue(result["boundary_query_valid"])
        checks = result["spatial_witness_check"]["body_point_checks"]
        self.assertEqual([c["translation_X_mm"] for c in checks], [3, 0])
        self.assertEqual(checks[0]["validation_bounds_mm"]["min"], [5, 0, 0])

    def test_certified_containing_box_can_enclose_nonmesh_witness(self):
        pair = raw_pair(closest_point_a=[1, 1.4, .5], closest_point_b=[2, 1.4, .5])
        boxes = {10: {"min": [-1, -1, -1], "max": [2, 2, 2]},
                 20: {"min": [1, -1, -1], "max": [4, 2, 2]}}
        self.assertFalse(gate.checked_boundary(Client(pair), FIRST, SECOND, SCENE, {})["boundary_query_valid"])
        result = gate.checked_boundary(Client(pair), FIRST, SECOND, SCENE, boxes)
        self.assertTrue(result["boundary_query_valid"])
        for check in result["spatial_witness_check"]["body_point_checks"]:
            self.assertEqual(check["method"], "EXACT_DIFFERENCE_CERTIFIED_CONTAINING_BOX")
            self.assertEqual(check["allowance_mm"], gate.ROUNDING_GUARD)

    def test_invalid_distance_cannot_enter_lipschitz_cover(self):
        samples = [{"X_mm": 0, "boundary_query_valid": False,
                    "native_pair": raw_pair(minimum_clearance_mm=100)}]
        self.assertFalse(gate.valid_coverage(samples, [-2, 1])["qualified"])

    def test_nonfinite_native_distance_is_diagnostic_strict_json(self):
        row = self.audit(raw_pair(minimum_clearance_mm=float("nan"))).pair(FIRST, SECOND, "nan", SCENE)
        self.assertFalse(row["nominal_margin_or_allowed_contact_pass"])
        self.assertFalse(row["boundary"]["boundary_query_valid"])
        saved = json.loads(json.dumps(gate.diagnostic_json(row), allow_nan=False))
        self.assertEqual(saved["boundary"]["pair"]["minimum_clearance_mm"],
                         {"invalid_native_nonfinite_scalar": "nan"})

    def test_invalid_nominal_and_endpoints_remain_unqualified_and_restore(self):
        audit = self.audit(raw_pair())
        invalid = {"pair": raw_pair(minimum_clearance_mm=100), "boundary_query_valid": False,
                   "spatial_witness_check": {"valid": False}}
        audit.boundary = lambda *a: deepcopy(invalid)
        nominal = {"label": "invalid", "boundary": invalid, "nominal_containment_closed": True}
        poses = []
        with patch.object(gate, "set_pose", side_effect=lambda c, o, x: poses.append((o, x))):
            row = audit.travel(FIRST, SECOND, nominal, SCENE, [-2, 1])
        self.assertEqual(poses, [(120, -2), (120, 1), (120, 0)])
        self.assertTrue(row["poses_restored"])
        self.assertFalse(row["qualified"])
        self.assertEqual(len(row["samples"]), 3)

    def test_endpoint_native_error_restores_then_propagates(self):
        audit = self.audit(raw_pair())
        boundary = {"pair": raw_pair(minimum_clearance_mm=0), "boundary_query_valid": True,
                    "spatial_witness_check": {"valid": True}}
        audit.boundary = lambda *a: (_ for _ in ()).throw(RuntimeError("native endpoint failed"))
        nominal = {"label": "endpoint", "boundary": boundary, "nominal_containment_closed": True}
        poses = []
        with patch.object(gate, "set_pose", side_effect=lambda c, o, x: poses.append(x)):
            with self.assertRaisesRegex(RuntimeError, "native endpoint failed"):
                audit.travel(FIRST, SECOND, nominal, SCENE, [-2, 1])
        self.assertEqual(poses, [-2, 0])

    def test_common_executes_before_boundary_and_transport_errors_stay_fatal(self):
        audit = self.audit(raw_pair())
        calls = []
        audit.boolean = lambda *a: calls.append("common") or {"id": 8, "empty_native_topology": True}
        def failed(*args):
            calls.append("query")
            raise TimeoutError("transport")
        audit.boundary = failed
        with self.assertRaises(TimeoutError):
            audit.pair(FIRST, SECOND, "transport", SCENE)
        self.assertEqual(calls, ["common", "query"])

    def test_certified_swept_boxes_remain_independent(self):
        audit = self.audit(raw_pair())
        audit.boxes = {10: {"min": [0, 0, 0], "max": [1, 1, 1]},
                       20: {"min": [9, 0, 0], "max": [10, 1, 1]}}
        audit.boundary = lambda *a: self.fail("Independent box proof queried invalid distance")
        row = audit.travel(FIRST, SECOND, {"label": "boxes"}, SCENE, [-2, 1])
        self.assertTrue(row["qualified"])
        self.assertEqual(row["method"], "CERTIFIED_SWEPT_ENCLOSURE_GAP")

    def test_wall_budget_expiry_still_allows_neutral_pose_restoration(self):
        client = object.__new__(gate.BoundedNativeClient)
        client.deadline, client.timeout_seconds = 1, 30
        neutral = {"occurrence_id": 120,
                   "local_pose": {"translation": [0, 0, 0], "rotation": [0, 0, 0, 1]}}
        with patch.object(gate.time, "monotonic", return_value=2):
            with patch.object(gate.NativeCadClient, "call", return_value={}) as native:
                with self.assertRaisesRegex(RuntimeError, "wall-time exhausted"):
                    client.call("cad_compare_solids", {})
                native.assert_not_called()
                client.call("assembly_set_occurrence_pose", neutral)
                native.assert_called_once()
        self.assertEqual(client.timeout_seconds, 30)


class SuffixAndCapTests(unittest.TestCase):
    def fixture(self):
        original = {k: [] for k in ("body_features", "extrudes", "sketches", "datum_planes")}
        original["document"] = {"history": {"features": [], "rollback_index": 0}}
        final = deepcopy(original)
        for key, identifier in (("body_features", 1), ("extrudes", 2), ("sketches", 3), ("datum_planes", 4)):
            final[key] = [{"feature_id": identifier}]
            final["document"]["history"]["features"].append(
                {"id": identifier, "status": {"state": "ok"}, "suppressed": False})
        final["document"]["history"]["rollback_index"] = 4
        masks = [{"actual_extrude": {"feature_id": 2}, "actual_sketch_feature_id": 3,
                  "actual_datum": {"feature_id": 4}}]
        return original, final, masks

    def test_exact_suffix_and_reject_extra_table_rows(self):
        for key in ("sketches", "datum_planes", "extrudes", "body_features"):
            original, final, masks = self.fixture()
            gate.exact_suffix_accounting(original, final, {1}, masks)
            final[key].append({"feature_id": 99})
            with self.subTest(key=key), self.assertRaisesRegex(RuntimeError, "Unaccounted"):
                gate.exact_suffix_accounting(original, final, {1}, masks)

    def test_reject_unmatched_duplicate_or_inactive_history(self):
        for mutation in ("extra", "duplicate", "suppressed"):
            original, final, masks = self.fixture()
            history = final["document"]["history"]
            if mutation == "extra":
                history["features"].append({"id": 99, "status": {"state": "ok"}, "suppressed": False})
                history["rollback_index"] += 1
            elif mutation == "duplicate":
                history["features"][-1]["id"] = 3
            else:
                history["features"][-1]["suppressed"] = True
            with self.subTest(mutation=mutation), self.assertRaisesRegex(RuntimeError, "Unaccounted/inactive"):
                gate.exact_suffix_accounting(original, final, {1}, masks)

    def test_caps_preserve_last_report_and_emit_terminal_receipt(self):
        import tempfile
        from pathlib import Path
        for report_cap, study_cap in ((64, 4096), (4096, 64)):
            with self.subTest(report_cap=report_cap), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                study = root/"study"
                study.mkdir()
                output = study/"report.json"
                previous = b'{"status":"IN PROGRESS"}'
                output.write_bytes(previous)
                record = {"data": "x"*100, "failure": {"message": "test"}}
                with patch.object(gate, "BUDGET", report_cap), patch.object(gate, "STUDY_BUDGET", study_cap):
                    with self.assertRaises(RuntimeError) as caught:
                        gate.save_or_diagnose(record, output, study, root/"terminal")
                    receipt, = (root/"terminal").glob("*.json")
                self.assertEqual(output.read_bytes(), previous)
                terminal = json.loads(receipt.read_text())
                self.assertFalse(terminal["run_complete"])
                self.assertEqual(terminal["last_saved_report_sha256"], gate.digest(previous))
                self.assertLess(receipt.stat().st_size, 8192)


if __name__ == "__main__":
    unittest.main()
