"""Retain compact, checked native drive/cassette and nominal PCB evidence.

This compiler validates existing native pair records and interval arithmetic;
it never generates geometry, queries a desktop, or changes the saved project.
The complete fixed-chassis route and physical equipment remain unqualified.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import zipfile
from copy import deepcopy

from bind_frame_drive_proofs import validate_added_proof
from validate_service_access import require, separation


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load(path):
    data = path.read_bytes()
    return json.loads(data), {"sha256": digest(data), "bytes": len(data)}


def compact_pair(pair):
    distance, collision = separation(pair)
    require(not collision, "Retained native pair contains volumetric interference")
    return {key: pair[key] for key in (
        "body_a", "body_b", "occurrence_a", "occurrence_b", "minimum_clearance_mm",
        "overlap_volume_mm3", "interfering")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--evidence-directory", type=Path, required=True)
    parser.add_argument("--cassette-equivalence", type=Path, required=True)
    parser.add_argument("--frame-validation", type=Path, required=True)
    parser.add_argument("--added-material-validation", type=Path,
                        help="Current native pad/head transfer; required for appended cassette revisions")
    parser.add_argument("--source-transfer", type=Path,
                        help="Native history custody certificate for an appended saved revision")
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve()
    source = root / "Roller-300.nbcad"
    require(args.output.resolve() != source, "Evidence cannot replace the canonical native project")
    source_bytes = source.read_bytes()
    require(digest(source_bytes) == args.expected_sha256, "Canonical source binding changed")
    with zipfile.ZipFile(source) as archive:
        require(archive.testzip() is None, "Saved native archive CRC failed")
        model = json.loads(archive.read("model.json"))
    features = model["document"]["history"]["features"]
    require(all(feature["status"]["state"] == "ok" for feature in features),
            "Saved model contains feature errors")
    evidence, bindings = {}, {}
    for name in ("drive-cassette-continuous-certificate.json",
                 "proposed-assembly-service-resumed-proof.json",
                 "final-cassette-service-transfer-proof.json", "manifest.json"):
        evidence[name], bindings[name] = load(args.evidence_directory / name)
    cert = evidence["drive-cassette-continuous-certificate.json"]
    proposed = evidence["proposed-assembly-service-resumed-proof.json"]
    final = evidence["final-cassette-service-transfer-proof.json"]
    manifest = evidence["manifest.json"]
    equivalence, bindings["cassette-geometry-equivalence"] = load(args.cassette_equivalence)
    frame, bindings["frame-adjustment-validation"] = load(args.frame_validation)
    transferred = "full_body_equivalence" in equivalence
    added = custody = None
    if transferred:
        prior_equivalence = equivalence["retained_cell_transfer"]["checked_candidate_reference_equivalence"]
        require(prior_equivalence["passed"] is True, "Original cassette correspondence is missing")
        difference_checks = prior_equivalence["checks"]
        equiv_hashes = {row[key] for row in difference_checks
                        for key in ("target_source_sha256", "tool_source_sha256")}
        directory = root / "design/interior-refit-2026-10-10"
        added, bindings["current-added-material-validation"] = load(
            args.added_material_validation or directory / "tie-anchor-drive-transfer-validation.json")
        custody, bindings["final-native-source-transfer"] = load(
            args.source_transfer or directory / "frame-drive-final-source-transfer.json")
        require(added["source_sha256"] == equivalence["source_sha256"]
                == custody["final_saved_native_source"]["source_sha256"] == args.expected_sha256
                and custody["native_history_custody"]["identical_original_native_feature_prefix"] is True
                and custody["native_history_custody"]["assembly_identical"] is True
                and custody["native_history_custody"]["all_named_views_identical"] is True,
                "Current cassette/native history saved-source binding differs")
    else:
        require(equivalence.get("complete") is True
                and equivalence.get("native_full_body_equivalent") is True,
                "Final candidate/current cassette equivalence is incomplete")
        difference_checks = equivalence["native_difference_checks"]
        equiv_hashes = {record["sha256"] for record in equivalence["source_exports"]}
    require(len(difference_checks) == 2, "Expected both native cassette difference directions")
    require(all(all(count == 0 for count in row["native_result_counts"].values())
                for row in difference_checks),
            "Cassette equivalence did not return empty native topology")
    require(final["final_P08_STEP_sha256"] in equiv_hashes, "Equivalence uses another cassette")
    require(cert["P08_STEP_sha256"] == proposed["final_505_step_sha256"]
            == final["source_P08_STEP_sha256"], "Candidate proof chain differs")
    require(cert["base_source_sha256"] == proposed["base_source_sha256"]
            == final["base_source_sha256"] == manifest["source_sha256"],
            "Base native source chain differs")
    require(frame["source_sha256"] == args.expected_sha256
            and frame["all_four_cap_frame_pairs_continuously_clear"] is True,
            "Actual saved frame adjustment certificate is missing")
    require(cert["continuous_domain_Z_mm"] == [0, 140]
            and cert["required_pair_count"] == len(cert["pairs"]) == 112
            and cert["all_112_external_cassette_board_pairs_continuously_clear"] is True,
            "Drive certificate has incomplete scope")
    parameters = json.loads((root / "parameters.json").read_text(encoding="utf-8"))
    moving = {side: set(parameters["assembly_parts"][f"input moving bodies {side}"])
              for side in ("L", "R")}
    require(all(len(bodies) == 14 for bodies in moving.values()), "Expected fourteen co-moving bodies per drive")
    if transferred:
        added_transfer = validate_added_proof(added, equivalence, moving)
        require(custody["cassette_added_material_native_transfer"] == added_transfer,
                "Retained current added-material transfer differs from custody certificate")
    expected = {(side, body, fixed) for side, bodies in moving.items()
                for body in bodies for fixed in (505, 540, 541, 663)}
    require({(row["side"], row["moving_source_body"], row["fixed_source_body"])
             for row in cert["pairs"]} == expected, "Drive pair identities differ")
    rows, bounds = [], []
    for row in cert["pairs"]:
        witnesses = [{"Z_mm": sample["Z_mm"], "native_pair": compact_pair(sample["native_pair"])}
                     for sample in row["witnesses"]]
        intervals, cursor = [], 0
        require(not row["uncovered_Z_intervals_mm"], "Drive row has an uncovered interval")
        for interval in row["continuous_interval_certificate"]:
            a, b = interval["Z_interval_mm"]
            x, distance = interval["native_witness_Z_mm"], interval["native_witness_distance_mm"]
            radius = max(abs(a - x), abs(b - x))
            bound = distance - radius - cert["numeric_margin_mm"]
            require(math.isclose(a, cursor, abs_tol=1e-9) and b > a and bound > 0,
                    "Drive certificate is discontinuous or lacks a positive bound")
            require(math.isclose(bound, interval["certified_distance_lower_bound_mm"], abs_tol=1e-9)
                    and math.isclose(radius, interval["maximum_rigid_translation_mm"], abs_tol=1e-9),
                    "Drive interval arithmetic differs")
            witness_index = next((index for index, witness in enumerate(witnesses)
                                  if math.isclose(witness["Z_mm"], x, abs_tol=1e-10)
                                  and math.isclose(witness["native_pair"]["minimum_clearance_mm"],
                                                   distance, abs_tol=1e-10)), None)
            require(witness_index is not None, "Drive interval lacks its retained native witness")
            intervals.append({"Z_interval_mm": [a, b], "native_witness_index": witness_index,
                              "maximum_rigid_translation_mm": radius,
                              "positive_clearance_lower_bound_mm": bound})
            bounds.append(bound)
            cursor = b
        require(math.isclose(cursor, 140, abs_tol=1e-9), "Drive certificate does not reach Z140")
        rows.append({"side": row["side"], "moving_source_body": row["moving_source_body"],
                     "fixed_source_body": row["fixed_source_body"], "native_exact_witnesses": witnesses,
                     "continuous_intervals": intervals})
    require(len(final["added_region_exact_input_pairs"]) == 28
            and {row["moving_source_body"] for row in final["added_region_exact_input_pairs"]}
            == moving["L"] | moving["R"]
            and final["added_region_input_lift_continuously_clear"] is True,
            "Added cassette material lacks full input coverage")
    extra_pairs = [{"moving_source_body": row["moving_source_body"],
                    "native_pair": compact_pair(row["native_pair"])}
                   for row in final["added_region_exact_input_pairs"]]
    boards = []
    for board in proposed["individual_board_swept_prisms"]:
        require(board["all_retained_pairs_no_interference"] is True and len(board["exact_pairs"]) == 8,
                "Nominal board swept-solid proof is incomplete")
        boards.append({key: board[key] for key in (
            "source_board_body", "bounds_xyz_mm", "covered_lift_Z_mm", "qualified_scope",
            "retained_source_bodies")})
        boards[-1]["native_exact_pairs"] = [
            {"stationary_source_body": row["stationary_source_body"],
             "native_pair": compact_pair(row["native_pair"])} for row in board["exact_pairs"]]
    require(len(boards) == 2 and sum(len(board["native_exact_pairs"]) for board in boards) == 16,
            "Expected both nominal board sweeps")
    # Native history metadata confirms appended S29 solid operations only alter
    # the frame, P08, shifted Pix sheet or independent HOLD references.
    altered = set()
    for kind in ("extrudes", "revolves", "sweeps", "lofts", "ribs", "fillets", "chamfers", "holes", "body_features"):
        for operation in model.get(kind, []):
            if operation.get("feature_id", 0) <= 2600:
                continue
            for key in ("body_ids", "target_body_ids"):
                altered.update(operation.get(key, []))
            if "target_body_id" in operation:
                altered.add(operation["target_body_id"])
    require(altered.isdisjoint(moving["L"] | moving["R"] | {540, 663}),
            "S29 modifies a previously checked drive/Pi body")
    output = {
        "schema_version": 1, "revision": args.revision, "source": "Roller-300.nbcad",
        "source_sha256": args.expected_sha256, "features": len(features), "feature_errors": 0,
        "native_named_views": len(model["views"]), "compiled_at_utc": datetime.now(timezone.utc).isoformat(),
        "native_executable_sha256": frame["native_executable_sha256"],
        "native_evidence_bindings": bindings,
        "method": "Existing exact installed-native pair distances with complete positive rigid-translation interval coverage; native final-cassette equivalence and conservative inverse-lift added-solid transfer.",
        "base_native_source_sha256": cert["base_source_sha256"],
        "saved_model_transfer": {
            "appended_S29_geometry_altered_body_ids": sorted(altered),
            "drive_Pi_and_Pi_clearance_proxy_geometry_retained": True,
            "Pix_reference_body541_translation_from_base_X_mm": -6,
            "Pix_reference_nominal_XY_bounds_mm": [[-14, 19], [22, 55]],
            "prototype_P08_STEP_sha256": cert["P08_STEP_sha256"],
            "final_P08_STEP_sha256": final["final_P08_STEP_sha256"],
            "current_P08_STEP_sha256": next(sha for sha in equiv_hashes if sha != final["final_P08_STEP_sha256"]),
            "full_native_P08_bidirectional_difference_empty": True,
            "frame_extra_material_native_bounds_mm": frame["native_frame_difference"][1]["native_result_metrics"],
            "frame_extra_X_gap_to_nominal_PCB_swept_prisms_mm": 54.5,
            "nominal_PCB_sweep_final_return_X_gap_mm": 5,
        },
        "drive_vs_cassette_and_board_references": {
            "moving_body_ids_by_side": {side: sorted(bodies) for side, bodies in moving.items()},
            "stationary_body_ids": [505, 540, 541, 663], "continuous_domain_Z_mm": [0, 140],
            "numeric_margin_mm": cert["numeric_margin_mm"], "required_external_pair_count": 112,
            "native_exact_witness_count": sum(len(row["native_exact_witnesses"]) for row in rows),
            "continuous_interval_count": sum(len(row["continuous_intervals"]) for row in rows),
            "minimum_positive_interval_bound_mm": min(bounds),
            "all_112_external_pairs_continuously_clear": True, "pairs": rows},
        "final_cassette_refinement_transfer": {
            "added_material_bounds_xyz_mm": final["added_material_declared_bounds_xyz_mm"],
            "native_inverse_lift_envelope_bounds_xyz_mm": final["added_material_inverse_lift_envelope_bounds_xyz_mm"],
            "covered_input_lift_Z_mm": final["covered_input_lift_Z_mm"],
            "native_exact_added_region_input_pairs": extra_pairs,
            "minimum_added_region_input_clearance_mm": min(pair["native_pair"]["minimum_clearance_mm"] for pair in extra_pairs),
            "subtractive_changes_cannot_create_rigid_collision": True,
            "native_exact_final_static_interfaces": [
                {"stationary_source_body": row["stationary_source_body"],
                 "native_pair": compact_pair(row["native_pair"])} for row in final["final_static_interfaces"]]},
        "individual_nominal_PCB_lifts": boards,
        "nominal_PCB_scope": "Filled rectangular swept prisms cover the saved native PCB reference sheets and declared initial 0.2 mm release; actual board thickness, accessories, mated plugs, seated release and handling remain open.",
        "service_prerequisites": {
            "removed_occurrence_ids_by_side": {"L": [265, 279, 275], "R": [265, 279, 277]},
            "corresponding_closed_belt_bodies_removed_or_released": {"L": 11, "R": 28},
            "noninstalled_fixture_occurrence_id": 179, "noninstalled_fixture_body_id": 373,
            "retained_cassette_occurrence_ids": [269, 272, 273, 281],
            "unselected_HOLD_connector_references_excluded_as_physical_equipment": [825, 826, 827, 828, 829],
            "unplug_both_Pi_USB_reservations_before_right_input_lift": True},
        "all_other_fixed_chassis_drive_pairs_continuously_qualified": False,
        "continuous_complete_drive_service_qualified": False,
        "fully_plugged_selected_equipment_service_qualified": False,
        "complete_board_retention_or_initial_seat_release_qualified": False,
        "closed_belt_handling_real_clamps_tools_harness_or_physical_fit_qualified": False,
        "physical_print_or_fit_test_occurred": False,
        "shared_desktop_modified": False, "canonical_saved_file_unchanged": True,
    }
    if transferred:
        old_source = custody["prior_native_query_source"]["source_sha256"]
        require(frame["original_native_query_source"]["source_sha256"] == old_source,
                "Original frame/native query source differs from retained custody")
        output["original_native_query_source"] = {
            "source_sha256": old_source,
            "features": custody["native_history_custody"]["old_feature_count"],
            "feature_errors": 0,
            "native_named_views": custody["native_history_custody"]["named_view_count"]}
        output["original_saved_model_transfer"] = deepcopy(output["saved_model_transfer"])
        saved = output["saved_model_transfer"]
        saved.update({"prototype_P08_STEP_sha256": equivalence["final_candidate_STEP_sha256"],
                      "final_P08_STEP_sha256": equivalence["final_candidate_STEP_sha256"],
                      "current_P08_STEP_sha256": equivalence["canonical_native_STEP_sha256"],
                      "current_P08_correspondence_candidate_STEP_sha256": equivalence["final_candidate_STEP_sha256"],
                      "original_P08_proof_source_retained_in_original_saved_model_transfer": True})
        output["final_saved_source_transfer"] = {
            "file": (args.source_transfer or directory / "frame-drive-final-source-transfer.json").name,
            "sha256": bindings["final-native-source-transfer"]["sha256"]}
        output["final_cassette_added_material_transfer"] = {
            "file": (args.added_material_validation or directory / "tie-anchor-drive-transfer-validation.json").name,
            "sha256": bindings["current-added-material-validation"]["sha256"], **added_transfer,
            "retained_and_subtracted_geometry_original_witnesses_preserved": True}
        output["final_added_material_Z_gap_to_nominal_PCB_swept_prisms_mm"] = min(
            board["bounds_xyz_mm"][0][2] - cover["static_bounds_xyz_mm"][1][2]
            for board in boards for cover in added["native_padded_covers"]
            if cover["kind"] == "candidate_material")
        require(output["final_added_material_Z_gap_to_nominal_PCB_swept_prisms_mm"] > 0,
                "New cassette material is not separated from the nominal PCB lift prisms")
        output["final_added_material_Z_gap_basis"] = "Verified native added-material cover union lies below both filled nominal PCB lift prisms; current guards have only native cuts. Original prism witnesses remain unchanged."
    require(source.read_bytes() == source_bytes, "Canonical changed while compiling")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.output), "pairs": 112,
                      "intervals": output["drive_vs_cassette_and_board_references"]["continuous_interval_count"],
                      "full_fixed_chassis_qualified": False}))


if __name__ == "__main__":
    main()
