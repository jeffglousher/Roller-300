"""Focused proof bookkeeping checks; no installed CAD process is launched."""

from contextlib import redirect_stdout
import io
from types import SimpleNamespace
import unittest

from validate_service_access import inspect_path, PATHS


class FakeNativeClient:
    def __init__(self, clearance=1000, collision=False, exact=True):
        self._closed = False
        self._process = SimpleNamespace(poll=lambda: None)
        self.pose = [0, 0, 0]
        self.poses = {}
        self.clearance = clearance
        self.collision = collision
        self.exact = exact
        self.pairs = []

    def call(self, operation, arguments):
        if operation == "assembly_set_occurrence_pose":
            self.pose = arguments["local_pose"]["translation"]
            self.poses[arguments["occurrence_id"]] = self.pose
            return {"component_structure": {"occurrences": [{"id": arguments["occurrence_id"],
                                                            "local_pose": arguments["local_pose"]}]}}
        if operation == "assembly_interference_check":
            *moving, stationary = arguments["occurrence_ids"]
            pairs = []
            for identifier in moving:
                self.pairs.append((identifier, stationary, tuple(self.pose)))
                pairs.append({"occurrence_a": identifier, "occurrence_b": stationary,
                    "body_a": identifier, "body_b": stationary, "interfering": self.collision,
                    "minimum_clearance_mm": 0 if self.collision else self.clearance,
                    "overlap_volume_mm3": 1 if self.collision else 0})
            # Conservative reference geometry may overlap within the co-moving
            # assembly; those pairs must never become external collisions.
            if any(identifier in (269, 272, 273, 281) for identifier in moving):
                pairs.append({"occurrence_a": 269, "occurrence_b": 272,
                    "minimum_clearance_mm": 0, "overlap_volume_mm3": 100, "interfering": True})
            return {"exact": self.exact, "pairs": pairs}
        raise AssertionError(operation)


class ServiceProofTests(unittest.TestCase):
    fixed = [{"occurrence_id": 86, "body_ids": [32]}, {"occurrence_id": 269, "body_ids": [505]}]

    def inspect(self, client, budget=0):
        with redirect_stdout(io.StringIO()):
            return inspect_path(client, PATHS[0], self.fixed, .01, .15625, budget)

    def test_waypoints_only_checks_every_pair_without_certifying_between_them(self):
        client = FakeNativeClient()
        result = self.inspect(client)
        self.assertTrue(result["all_requested_waypoints_completed"])
        self.assertEqual(result["native_exact_query_count"], 10)
        self.assertTrue(all(record["exact_pair_count"] == 2 for record in result["waypoints"]))
        self.assertEqual(result["segments"][0]["certified_ranges_mm"], [])
        self.assertEqual(result["segments"][0]["unresolved_ranges_mm"], [[0, 100]])
        self.assertEqual(client.pose, [0, 0, 0])
        self.assertTrue(all(moving == 279 and stationary in (86, 269)
                            for moving, stationary, _ in client.pairs))

    def test_invalid_scout_stops_expensive_work_and_marks_remaining_path_unresolved(self):
        client = FakeNativeClient(collision=True)
        result = self.inspect(client, 400)
        self.assertFalse(result["scout_and_waypoint_scan_passed"])
        self.assertEqual(result["native_exact_query_count"], 2)
        self.assertEqual(result["interval_query_count"], 0)
        self.assertEqual(result["segments"][0]["unresolved_ranges_mm"], [[0, 100]])

    def test_positive_bound_certifies_only_after_every_stationary_pair(self):
        result = self.inspect(FakeNativeClient(), 2)
        self.assertEqual(result["segments"][0]["certified_ranges_mm"], [[0, 100]])
        self.assertTrue(result["segments"][0]["all_retained_stationary_occurrences_considered"])
        self.assertEqual(len(result["intervals"]), 2)
        self.assertTrue(all(record["positive_clearance_lower_bound_mm"] > 0
                            for record in result["intervals"]))

    def test_nonexact_reply_fails_and_restores_owned_trial_pose(self):
        client = FakeNativeClient(exact=False)
        with self.assertRaisesRegex(ValueError, "exact geometry"):
            self.inspect(client)
        self.assertEqual(client.pose, [0, 0, 0])

    def test_group_checks_every_external_pair_and_ignores_internal_reference_overlap(self):
        client = FakeNativeClient()
        with redirect_stdout(io.StringIO()):
            result = inspect_path(client, PATHS[3], [{"occurrence_id": 86}, {"occurrence_id": 283}], .01, .15625, 0)
        self.assertTrue(result["scout_and_waypoint_scan_passed"])
        self.assertEqual(result["moving_occurrence_ids"], [269, 272, 273, 281])
        self.assertEqual(result["native_exact_moving_stationary_pair_count"], 56)
        self.assertEqual(result["native_exact_query_count"], 56)
        self.assertTrue(all(record["exact_pair_count"] == 8 for record in result["waypoints"]))
        self.assertEqual(result["collisions"], [])
        self.assertTrue(result["internal_co_moving_pairs_excluded"])
        self.assertTrue(all(pose == [0, 0, 0] for pose in client.poses.values()))


if __name__ == "__main__":
    unittest.main()
