"""Adversarial matrix omissions and honest-HOLD behavior using a small fixture."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from check_battery_corridors import EXCLUSIONS
from check_indoor_wheel_integration import REPLACED_SUFFIXES, coverage
from validate_indoor_wheel_matrix import validate_matrix, validate_r1_transfer


def occurrence(body):
    return {"body_id": body, "occurrence_id": body+10000, "name": "Fixture body "+str(body)}


def metric(body):
    return {"id": body, "bbox_min": [0, 0, 0], "bbox_max": [10, 10, 10],
            "triangle_count": 12, "vertex_count": 36}


def pair(first, second, distance=5, overlap=0):
    return {"body_a": first, "body_b": second,
            "occurrence_a": first+10000, "occurrence_b": second+10000,
            "closest_point_a": [0, 0, 0], "closest_point_b": [distance, 0, 0],
            "interfering": overlap > 0, "minimum_clearance_mm": distance,
            "overlap_volume_mm3": overlap, "below_clearance": True}


def row(first, second, *, side=None, frame=False):
    result = {"stationary": occurrence(second), "exact": True,
              "pair": pair(first, second, distance=0 if frame else 5),
              "no_penetration": True, "intentional_frame_seat_contact": frame,
              "nominal_contact_policy_pass": True}
    if side:
        result.update(module_side=side, module_body_id=first)
    if frame:
        result["candidate_frame_pair"] = True
    return result


def write_native(root, name, model):
    path = root/name
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("model.json", json.dumps(model))
    return {"path": name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def native_fixture(bodies):
    identity = {"translation": [0, 0, 0], "rotation": [0, 0, 0, 1]}
    features = [{"type": "import_step", "feature_id": i+1, "body_id": body} for i, body in enumerate(bodies)]
    history = [{"id": f["feature_id"], "suppressed": False, "status": {"state": "ok"}} for f in features]
    return {"body_features": features, "sketches": [], "extrudes": [],
            "document": {"settings": {"units": "mm"}, "history": {"features": history, "rollback_index": len(history)}},
            "views": [{"name": "Fixture view "+str(i)} for i in range(40)],
            "assembly": {"component_structure": {
                "definitions": [{"id": b, "body_ids": [b], "local_coordinate_system": copy.deepcopy(identity)} for b in bodies],
                "occurrences": [{"id": b+10000, "component_id": b, "local_pose": copy.deepcopy(identity),
                                 "parent_occurrence_id": None} for b in bodies]}}}


class MatrixFixture:
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="roller-matrix-")
        self.root = Path(self.temp.name).resolve()
        self.assertTrue(self.root.is_relative_to(Path(tempfile.gettempdir()).resolve()))
        self.addCleanup(self.temp.cleanup)
        assembly = {side+" "+suffix: 1+i+side_index*len(REPLACED_SUFFIXES)
                    for side_index, side in enumerate(("L", "R"))
                    for i, suffix in enumerate(REPLACED_SUFFIXES)}
        assembly.update({"stationary frame": 29, "input moving bodies L": [40],
                         "input moving bodies R": [41], "input adjustment travel mm": [-2, 1]})
        excluded = set(EXCLUSIONS)|set(range(1, 30))
        bodies = sorted(excluded|{40, 41, 42})
        source_binding = write_native(self.root, "source.limo", native_fixture(bodies))
        params = {"assembly_parts": assembly,
                  "native_model": {"features": len(bodies), "native_named_views": 40,
                                   "native_active_body_count": len(bodies), "source": source_binding["path"],
                                   "source_sha256": source_binding["sha256"]}}
        (self.root/"parameters.json").write_text(json.dumps(params), encoding="utf-8")
        nominal = [row(body, obstacle, side=side, frame=obstacle == 9003)
                   for side, body in (("left", 9001), ("right", 9002))
                   for obstacle in (40, 41, 42, 9003)]
        travel = []
        for side, body in (("left", 9001), ("right", 9002)):
            for obstacle in (40, 41):
                travel.append({"module_side": side, "module_body_id": body,
                               "input_body_id": obstacle, "input_occurrence_id": obstacle+10000,
                               "samples": [{"X_mm": 0, "native_pair": pair(body, obstacle)}],
                               "poses_restored": True,
                               "continuous_translation_certificate": {
                                   "qualified": True, "domain_X_mm": [-2, 1],
                                   "covering_witnesses": [{"interval_X_mm": [-2, 1], "witness_X_mm": 0,
                                                           "witness_native_distance_mm": 5,
                                                           "guaranteed_minimum_clearance_mm": 0.01}]}})
        self.record = {
            "inputs": {"source": source_binding},
            "run_complete": True, "revision": "NIW3", "physical_fit_qualified": False,
            "silent_behavior_qualified": False, "complete_chassis_integration_qualified": False,
            "shared_desktop_modified": False, "canonical_saved_file_unchanged": True,
            "source_error_count": 0, "native_final_error_count": 0,
            "source_features": len(bodies), "source_named_views": 40, "source_active_body_count": len(bodies),
            "source_occurrences": [occurrence(body) for body in bodies],
            "source_body_metrics": [metric(body) for body in bodies],
            "replaced_or_uninstalled_bodies": {str(body): "Declared fixture exclusion" for body in excluded},
            "retained_source_occurrences": [occurrence(body) for body in (40, 41, 42)],
            "retained_source_body_count": 3, "retained_input_body_ids": [40, 41],
            "input_translation_domain_X_mm": [-2, 1], "input_translation_numeric_margin_mm": 0.01,
            "actual_imports": {
                "left_module_added_body_count": 1, "left_module_body_metrics": [metric(9001)],
                "right_module_copy_body_count": 1, "right_module_body_metrics": [metric(9002)],
                "candidate_frame_body_id": 9003,
                "imported_occurrences": [occurrence(body) for body in (9001, 9002, 9003)]},
            "candidate_frame_metrics": metric(9003), "native_final_active_body_count": len(bodies)+3,
            "nominal_pairs": nominal, "opposite_module_pairs": [row(9001, 9002)],
            "input_travel_pairs": travel, "nominal_exact_pair_count": 9, "nominal_screen_count": 9, "nominal_containing_cover_count": 0,
            "nominal_blockers": [], "nominal_no_interference_and_contact_policy_pass": True,
            "input_travel_unqualified_pairs": [],
            "all_module_vs_input_translation_pairs_continuously_qualified": True,
        }

    def rejected(self, change, message):
        data = copy.deepcopy(self.record)
        change(data)
        with self.assertRaisesRegex(ValueError, message):
            validate_matrix(self.root, data)


class MatrixGateTests(MatrixFixture, unittest.TestCase):
    def test_complete_small_matrix_passes_without_physical_release(self):
        result = validate_matrix(self.root, self.record)
        self.assertEqual(result["nominal_pairs"], 8)
        self.assertEqual(result["opposite_module_pairs"], 1)
        self.assertEqual(result["input_travel_pairs"], 4)
        self.assertEqual(result["physical_release"], "HOLD")

    def test_missing_opposite_module_query_is_not_vacuous_success(self):
        self.rejected(lambda r: r.update(opposite_module_pairs=[], nominal_exact_pair_count=8), "opposite-module.*incomplete")

    def test_opposite_pair_allows_either_actual_query_order(self):
        data = copy.deepcopy(self.record)
        data["opposite_module_pairs"][0]["stationary"] = occurrence(9001)
        self.assertEqual(validate_matrix(self.root, data)["opposite_module_pairs"], 1)

    def test_missing_input_query_fails_even_if_summary_still_says_qualified(self):
        self.rejected(lambda r: r["input_travel_pairs"].pop(), "input-travel.*incomplete")

    def test_obstacle_and_its_queries_cannot_be_removed_together(self):
        def remove_obstacle(r):
            r["retained_source_occurrences"] = [x for x in r["retained_source_occurrences"] if x["body_id"] != 42]
            r["retained_source_body_count"] = 2
            r["nominal_pairs"] = [x for x in r["nominal_pairs"] if x["stationary"]["body_id"] != 42]
            r["nominal_exact_pair_count"] = 7
        self.rejected(remove_obstacle, "retained obstacle roster")

    def test_adding_new_exclusion_cannot_hide_a_collision(self):
        self.rejected(lambda r: r["replaced_or_uninstalled_bodies"].update({"42": "Hide fixture obstacle"}), "exclusions differ")

    def test_duplicate_nominal_query_cannot_replace_a_missing_query(self):
        self.rejected(lambda r: r["nominal_pairs"].__setitem__(-1, copy.deepcopy(r["nominal_pairs"][0])), "duplicate/unexpected nominal")

    def test_duplicate_travel_query_cannot_replace_missing_input(self):
        self.rejected(lambda r: r["input_travel_pairs"].__setitem__(-1, copy.deepcopy(r["input_travel_pairs"][0])), "duplicate/unexpected input-travel")

    def test_wrong_native_pair_body_cannot_inherit_row_identity(self):
        self.rejected(lambda r: r["nominal_pairs"][0]["pair"].update(body_b=42), "bodies differ")

    def test_nonfinite_native_distance_is_rejected(self):
        self.rejected(lambda r: r["nominal_pairs"][0]["pair"].update(minimum_clearance_mm=float("nan")), "not finite")

    def test_boolean_distance_is_not_zero_clearance(self):
        self.rejected(lambda r: r["nominal_pairs"][0]["pair"].update(minimum_clearance_mm=False), "not finite")

    def test_native_points_must_agree_with_reported_distance(self):
        self.rejected(lambda r: r["nominal_pairs"][0]["pair"].update(minimum_clearance_mm=0), "points disagree")

    def test_finite_false_zero_outside_obstacle_is_rejected(self):
        def false_zero(r):
            r["nominal_pairs"][0]["pair"].update(closest_point_a=[50, 0, 0], closest_point_b=[50, 0, 0], minimum_clearance_mm=0)
        self.rejected(false_zero, "outside its native body bounds")

    def test_travel_body_bounds_follow_actual_x_translation(self):
        def move_witness(r):
            sample = {"X_mm": -2, "native_pair": pair(9001, 40, distance=2)}
            sample["native_pair"].update(closest_point_a=[8, 0, 0], closest_point_b=[10, 0, 0])
            r["input_travel_pairs"][0]["samples"].append(sample)
        self.rejected(move_witness, "outside its native body bounds")

    def test_pose_restore_claim_is_required(self):
        self.rejected(lambda r: r["input_travel_pairs"][0].update(poses_restored=False), "pose was not restored")

    def test_forged_continuous_certificate_is_recomputed(self):
        self.rejected(lambda r: r["input_travel_pairs"][0]["continuous_translation_certificate"]["covering_witnesses"][0].update(witness_native_distance_mm=500), "continuous travel certificate")

    def test_changed_nominal_witness_cannot_hide_behind_cached_certificate(self):
        self.rejected(lambda r: r["input_travel_pairs"][0]["samples"][0]["native_pair"].update(
            minimum_clearance_mm=6, closest_point_b=[6, 0, 0]), "nominal travel witness")

    def test_clear_waypoint_does_not_prove_the_entire_travel_domain(self):
        def shorten_clearance(r):
            native = pair(9001, 40, distance=0.1)
            r["nominal_pairs"][0]["pair"] = copy.deepcopy(native)
            r["input_travel_pairs"][0]["samples"][0]["native_pair"] = native
        self.rejected(shorten_clearance, "continuous travel certificate")

    def test_omitting_source_and_retained_obstacle_cannot_reduce_expected_roster(self):
        def remove_source(r):
            r["source_occurrences"] = [x for x in r["source_occurrences"] if x["body_id"] != 42]
            r["source_body_metrics"] = [x for x in r["source_body_metrics"] if x["id"] != 42]
            r["source_active_body_count"] -= 1
        self.rejected(remove_source, "source_active_body_count differs from parameters")

    def test_same_count_source_substitution_cannot_hide_a_real_obstacle(self):
        def substitute(r):
            def visit(value):
                if isinstance(value, dict):
                    for key, item in value.items():
                        if key in ("body_id", "body_a", "body_b", "id") and item == 42:
                            value[key] = 43
                        elif key in ("occurrence_id", "occurrence_a", "occurrence_b") and item == 10042:
                            value[key] = 10043
                        else:
                            visit(item)
                elif isinstance(value, list):
                    for item in value:
                        visit(item)
            visit(r)
        self.rejected(substitute, "source body identities differ from saved native history")

    def test_a_clear_covering_witness_cannot_hide_an_explicit_collision(self):
        def add_collision(r):
            raw = pair(9001, 40, distance=0, overlap=1)
            raw.update(closest_point_a=[1, 0, 0], closest_point_b=[1, 0, 0])
            r["input_travel_pairs"][0]["samples"].append({"X_mm": 1, "native_pair": raw})
        self.rejected(add_collision, "qualification contradicts an explicit native failing witness")

    def test_a_clear_covering_witness_cannot_hide_an_explicit_margin_failure(self):
        def add_close_witness(r):
            raw = pair(9001, 40, distance=0.005)
            raw.update(closest_point_a=[1, 0, 0], closest_point_b=[1.005, 0, 0])
            r["input_travel_pairs"][0]["samples"].append({"X_mm": 1, "native_pair": raw})
        self.rejected(add_close_witness, "qualification contradicts an explicit native failing witness")

    def test_honest_native_blocker_is_valid_hold_evidence(self):
        data = copy.deepcopy(self.record)
        collision = next(r for r in data["nominal_pairs"] if r["module_side"] == "left" and r["stationary"]["body_id"] == 42)
        collision["pair"] = pair(9001, 42, distance=0, overlap=1)
        collision.update(no_penetration=False, nominal_contact_policy_pass=False)
        data["nominal_blockers"] = [copy.deepcopy(collision)]
        data["nominal_no_interference_and_contact_policy_pass"] = False
        self.assertEqual(validate_matrix(self.root, data)["nominal_blockers"], 1)

    def test_honest_unqualified_motion_is_valid_hold_evidence(self):
        data = copy.deepcopy(self.record)
        nominal = data["nominal_pairs"][0]
        nominal["pair"] = pair(9001, 40, distance=0, overlap=1)
        nominal.update(no_penetration=False, nominal_contact_policy_pass=False)
        trial = data["input_travel_pairs"][0]
        trial["samples"][0]["native_pair"] = copy.deepcopy(nominal["pair"])
        trial["continuous_translation_certificate"] = {"qualified": False, "domain_X_mm": [-2, 1],
                                                       "covered_prefix_ends_X_mm": -2,
                                                       "candidate_witness_intervals": []}
        data["nominal_blockers"] = [copy.deepcopy(nominal)]
        data["nominal_no_interference_and_contact_policy_pass"] = False
        data["input_travel_unqualified_pairs"] = [{"module_side": "left", "module_body_id": 9001, "input_body_id": 40}]
        data["all_module_vs_input_translation_pairs_continuously_qualified"] = False
        self.assertEqual(validate_matrix(self.root, data)["unqualified_input_pairs"], 1)

    def test_omitted_blocker_summary_is_rejected(self):
        self.rejected(lambda r: r.update(nominal_no_interference_and_contact_policy_pass=False), "nominal pass summary")

    def test_incomplete_and_physical_claims_are_rejected(self):
        self.rejected(lambda r: r.update(run_complete=False), "incomplete")
        self.rejected(lambda r: r.update(physical_fit_qualified=True), "unsupported")


class CoverProofTests(MatrixFixture, unittest.TestCase):
    """Small saved native-history fixture; no claim of physical/CAD qualification."""

    def rewrite_setup(self, data, change):
        binding = data["native_followup"]["witness_setup_project"]
        with zipfile.ZipFile(self.root/binding["path"]) as archive:
            model = json.loads(archive.read("model.json"))
        change(model)
        updated = write_native(self.root, binding["path"], model)
        binding.update(updated)

    def setUp(self):
        super().setUp()
        bodies = [r["body_id"] for r in self.record["source_occurrences"]]+[9001, 9002, 9003]
        primary = native_fixture(bodies)
        self.record["native_chassis_candidate"] = write_native(self.root, "primary.limo", primary)
        setup = copy.deepcopy(primary)
        next_id = len(primary["document"]["history"]["features"])
        def add(table, **fields):
            nonlocal next_id
            next_id += 1
            feature = {"feature_id": next_id, **fields}
            setup[table].append(feature)
            setup["document"]["history"]["features"].append({"id": next_id, "suppressed": False, "status": {"state": "ok"}})
            setup["document"]["history"]["rollback_index"] += 1
            return next_id
        cover, scratch = 9500, 9501
        origin, size = [4, -1, -1], [3, 3, 3]
        entities = [[i+1, {"type": "point", "position": {"x": x, "y": y}}]
                    for i, (x, y) in enumerate(((0, 0), (3, 0), (3, 3), (0, 3))) ]
        entities += [[i+5, {"type": "line", "start": i+1, "end": (i+1)%4+1}] for i in range(4)]
        constraints = [[1, {"type": "horizontal", "entity": 5}], [2, {"type": "horizontal", "entity": 7}],
                       [3, {"type": "vertical", "entity": 6}], [4, {"type": "vertical", "entity": 8}],
                       [5, {"type": "distance", "from": 1, "to": 2, "value": 3}],
                       [6, {"type": "distance", "from": 1, "to": 4, "value": 3}], [7, {"type": "fix", "entity": 1}]]
        add("sketches", name="Receiving cover", plane={"type": "origin_plane", "plane": "xy"},
            basis={"origin": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "normal": [0, 0, 1]},
            snapshot={"entities": entities, "reference_edges": [], "offset_sides": {}, "generated_points": [1, 2, 3, 4],
                      "constraints": constraints, "fix_targets": {"7": [0, 0]}, "dim_params": {"5": 1, "6": 2},
                      "dim_modes": {"5": "driving", "6": "driving"}, "params": {"params": [
                          {"id": 1, "name": "d1", "kind": "length", "expression": None, "value": 3},
                          {"id": 2, "name": "d2", "kind": "length", "expression": None, "value": 3}]}},
            profile_identities={"next": 1, "records": [{"id": 0, "key": [[[{"entity": i}], 1] for i in range(5, 9)],
                                                      "shape": [[0, 0], [3000000, 0], [3000000, 3000000], [0, 3000000]]}]})
        add("extrudes", sketch_name="Receiving cover", new_body_ids=[cover], operation="new_body", target_body_ids=[],
            profile_indices=[0], flip=False, taper_angle_deg=0, extent={"type": "distance", "distance": 3})
        add("body_features", type="move_copy", body_ids=[cover], result_body_ids=[cover], copy=False,
            rotation=[0, 0, 0, 1], translation=dict(zip(("x", "y", "z"), origin)))
        add("body_features", type="move_copy", body_ids=[40], result_body_ids=[scratch], copy=True,
            rotation=[0, 0, 0, 1], translation={"x": 0, "y": 0, "z": 0})
        cut = add("body_features", type="combine", target_body_id=scratch, tool_body_ids=[cover], operation="cut", keep_tools=True)
        extra_occurrences = native_fixture([cover, scratch])["assembly"]["component_structure"]
        for key in ("definitions", "occurrences"):
            setup["assembly"]["component_structure"][key] += extra_occurrences[key]
        obstacle = next(m for m in self.record["source_body_metrics"] if m["id"] == 40)
        obstacle.update(bbox_min=[5, 0, 0], bbox_max=[6, 1, 1])
        cover_metric = metric(cover)
        cover_metric.update(bbox_min=origin, bbox_max=[7, 2, 2])
        cert = {"method": "native_containing_obstacle_cover", "status": "COMPLETE", "X_mm": 0,
                "module_side": "left", "module_body_id": 9001, "source_obstacle_body_id": 40,
                "source_obstacle_occurrence_id": 10040, "cover_body_id": cover, "cover_occurrence_id": cover+10000,
                "cover_origin_xyz_mm": origin, "cover_size_xyz_mm": size, "cover_native_body_metrics": cover_metric,
                "source_obstacle_native_body_metrics": copy.deepcopy(obstacle),
                "containment": {"target_original_body_id": 40, "target_copy_body_id": scratch, "tool_body_ids": [cover],
                                "operation": "cut", "keep_tools": True, "cut_feature_ids": [cut],
                                "native_topology_counts": {"faces": 0, "edges": 0},
                                "raw_native_topology": {"body_id": scratch, "faces": [], "edges": []},
                                "native_query_error_count": 0, "native_replay_error_count": 0},
                "module_cover_native_query": {"exact": True, "pair": pair(9001, cover, distance=4)},
                "conservative_minimum_clearance_mm": 4}
        binding = write_native(self.root, "setup.limo", setup)
        binding.update(source_native_candidate_sha256=self.record["native_chassis_candidate"]["sha256"], native_query_error_count=0)
        self.record["native_followup"] = {"witness_setup_project": binding, "containing_cover_certificates": {"left40": cert}}
        nominal = self.record["nominal_pairs"][0]
        nominal.pop("pair")
        nominal.pop("exact")
        nominal.update(method="native_containing_cover", containing_cover_certificate_id="left40", conservative_minimum_clearance_mm=4)
        self.record.update(nominal_exact_pair_count=8, nominal_containing_cover_count=1)
        travel = self.record["input_travel_pairs"][0]
        travel["samples"] = [{"X_mm": 0, "method": "native_containing_cover", "containing_cover_certificate_id": "left40", "conservative_minimum_clearance_mm": 4}]
        travel["continuous_translation_certificate"] = coverage([{"X_mm": 0, "native_pair": pair(9001, 40, distance=4)}], [-2, 1])
        travel["continuous_translation_certificate"]["witness_sources"] = [{"X_mm": 0, "method": "native_containing_cover", "containing_cover_certificate_id": "left40"}]

    def test_complete_containing_cover_proves_lower_bound_without_exact_original_pair(self):
        result = validate_matrix(self.root, self.record)
        self.assertEqual(result["direct_native_pairs"], 8)
        self.assertEqual(result["conservative_cover_certificates"], 1)
        self.assertEqual(result["physical_release"], "HOLD")

    def test_empty_volume_cannot_replace_literal_empty_topology(self):
        self.rejected(lambda r: r["native_followup"]["containing_cover_certificates"]["left40"]["containment"]["raw_native_topology"].update(faces=[{"id": 1}]), "containment faces")

    def test_empty_topology_for_another_body_is_not_containment(self):
        self.rejected(lambda r: r["native_followup"]["containing_cover_certificates"]["left40"]["containment"]["raw_native_topology"].update(body_id=999), "another body")

    def test_saved_cut_must_use_the_queried_cover(self):
        self.rejected(lambda r: self.rewrite_setup(r, lambda m: m["body_features"][-1].update(tool_body_ids=[999])), "saved native containment cut")

    def test_scratch_copy_must_preserve_actual_obstacle_position(self):
        self.rejected(lambda r: self.rewrite_setup(r, lambda m: m["body_features"][-2].update(translation={"x": 1, "y": 0, "z": 0})), "containment copy translation")

    def test_original_native_geometry_cannot_change_in_witness_setup(self):
        self.rejected(lambda r: self.rewrite_setup(r, lambda m: m["body_features"][0].update(body_id=999)), "changed original native geometry")

    def test_source_suppression_cannot_change_in_witness_setup(self):
        self.rejected(lambda r: self.rewrite_setup(r, lambda m: m["document"]["history"]["features"][0].update(suppressed=True)), "changed original native suppression")

    def test_box_dimensions_require_matching_native_rectangle(self):
        def change_rectangle(r):
            self.rewrite_setup(r, lambda m: m["sketches"][-1]["snapshot"]["entities"][1][1]["position"].update(x=30))
        self.rejected(change_rectangle, "rectangle topology")

    def test_box_driving_dimension_cannot_override_the_recorded_points(self):
        def change_dimension(r):
            self.rewrite_setup(r, lambda m: m["sketches"][-1]["snapshot"]["params"]["params"][0].update(value=30))
        self.rejected(change_dimension, "rectangle parameters")

    def test_native_cover_points_must_be_spatially_valid(self):
        self.rejected(lambda r: r["native_followup"]["containing_cover_certificates"]["left40"]["module_cover_native_query"]["pair"].update(closest_point_b=[5, 0, 0]), "points disagree")

    def test_conservative_bound_cannot_exceed_real_cover_distance(self):
        self.rejected(lambda r: r["native_followup"]["containing_cover_certificates"]["left40"].update(conservative_minimum_clearance_mm=40), "cover lower bound")

    def test_cover_row_cannot_masquerade_as_exact_original_query(self):
        self.rejected(lambda r: r["nominal_pairs"][0].update(pair=pair(9001, 40)), "falsely declares a direct")

    def test_cover_travel_certificate_needs_explicit_witness_source(self):
        self.rejected(lambda r: r["input_travel_pairs"][0]["continuous_translation_certificate"].pop("witness_sources"), "certificate keys differ")

    def test_cover_lower_bound_is_not_counted_as_direct_exact_pair(self):
        self.rejected(lambda r: r.update(nominal_exact_pair_count=9), "exact-pair total differs")


class ActualR1TransferTests(unittest.TestCase):
    """Tamper the saved proof in memory; all native source files stay read-only."""

    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[1]
        cls.record = json.loads((cls.root/"design/indoor-wheel-2026-10-17/chassis-integration-R1.json").read_text(encoding="utf-8"))

    def rejected(self, change, message):
        data = copy.deepcopy(self.record)
        change(data)
        with self.assertRaisesRegex(ValueError, message):
            validate_r1_transfer(self.root, data)

    def test_actual_R1_transfer_replaces_only_two_unqualified_donor_rows(self):
        result = validate_r1_transfer(self.root, self.record)
        self.assertEqual(result["transferred_nominal_screens"], 81)
        self.assertEqual(result["fresh_retainer_native_queries"], 6)
        self.assertEqual(result["donor_unqualified_input_pairs"], 2)
        self.assertEqual(result["qualified_input_travel_pairs"], 56)
        self.assertEqual(result["physical_release"], "HOLD")

    def test_R1_missing_fresh_retainer_row_cannot_inherit_56_of_56(self):
        self.rejected(lambda r: r["fresh_retainer_travel_pairs"].pop(), "fresh travel matrix is incomplete")

    def test_R1_missing_endpoint_cannot_inherit_continuous_coverage(self):
        self.rejected(lambda r: r["fresh_retainer_travel_pairs"][0]["samples"].pop(), "fresh endpoint coverage differs")

    def test_R1_summary_cannot_claim_81_fresh_native_queries(self):
        self.rejected(lambda r: r["monotonic_transfer"].update(new_direct_native_query_count=81), "transfer count differs")

    def test_R1_clear_nominal_witness_cannot_hide_failing_endpoint(self):
        def false_contact(r):
            sample = next(s for s in r["fresh_retainer_travel_pairs"][0]["samples"] if s["X_mm"] == -2)
            raw = sample["native_pair"]
            raw.update(closest_point_a=raw["closest_point_b"].copy(), minimum_clearance_mm=0)
        self.rejected(false_contact, "qualification contradicts an explicit failing witness")

    def test_R1_reported_cut_feature_must_match_saved_Boolean(self):
        self.rejected(lambda r: r["native_root_flat_cuts"][0].update(cut_feature_ids=r["native_root_flat_cuts"][-1]["cut_feature_ids"]), "recorded cut feature")

    def test_R1_asymmetric_relief_is_outside_the_proved_scope(self):
        self.rejected(lambda r: r["native_root_flat_cuts"][0]["origin_xyz_mm"].__setitem__(0, 20), "cutter geometry differs")

    def test_R1_symmetry_requires_the_correct_cutter_bijection(self):
        self.rejected(lambda r: r["symmetry"].update(cutter_index_bijection_left_to_right=[[0, 2], [1, 3]]), "mirrored cutter")

    def test_R1_cannot_drop_a_belt_preservation_witness(self):
        self.rejected(lambda r: r["belt_preservation"]["native_belt_bounds"].pop(), "belt coverage differs")

    def test_R1_donor_reference_must_match_its_unchanged_file(self):
        self.rejected(lambda r: r["inputs"]["donor_integration"].update(sha256="0"*64), "donor integration SHA differs")

    def test_R1_poses_and_physical_hold_remain_explicit(self):
        self.rejected(lambda r: r.update(native_assembly_restored_to_saved_candidate=False), "assembly was not restored")
        self.rejected(lambda r: r.update(physical_fit_qualified=True), "unsupported physical_fit")


if __name__ == "__main__":
    unittest.main()
