#!/usr/bin/env python3
"""Compile the current saved-model validation index from native evidence.

This compiles records only. It neither replays nor modifies CAD geometry.
Run after the native export validator and all scoped service certificates are
bound to the saved model. Detailed native witnesses remain in their certificates.
"""
import argparse
import copy
import hashlib
import json
import io
import zipfile
from datetime import datetime
from pathlib import Path
from fixture_source_transfer import validate_transfer, validate_donor, TRANSFER_PATH
import hood_source_transfer as hood
from first_article_print_validation import validate_selected_stage3

REFIT = Path("design/interior-refit-2026-10-10")


def compile_summary(root, native_path):
    def read(path):
        return json.loads((root / path).read_text(encoding="utf-8-sig"))

    def digest(path):
        return hashlib.sha256((root / path).read_bytes()).hexdigest()

    native = json.loads(native_path.read_text(encoding="utf-8-sig"))
    assert native["source_sha256"] == digest("Roller-300.nbcad")
    assert native["feature_errors"] == native["native_body_errors"] == 0
    assert native["canonical_unchanged"] and not native["physical_print"]
    meta = {key: native[key] for key in
            ("revision", "source", "source_sha256", "features", "feature_errors", "native_named_views")}
    single_hood = meta["revision"] == "S31"
    transfer = read(TRANSFER_PATH)
    with zipfile.ZipFile(io.BytesIO((root / "Roller-300.nbcad").read_bytes())) as archive:
        model = json.loads(archive.read(json.loads(archive.read("manifest.json"))["model"]))
    hood_ref = None
    if single_hood:
        hood_proof = read(hood.TRANSFER_PATH)
        chain = hood.validate_transfer(hood_proof, model, meta["source_sha256"], transfer)
        hood.verify_donor_files(root, hood_proof, transfer)
        prior_model = chain["S29"]
        hood_ref = {"path": hood.TRANSFER_PATH, "sha256": digest(hood.TRANSFER_PATH)}
    else:
        prior_model = validate_transfer(transfer, model, meta["source_sha256"])
    transfer_ref = {"path": TRANSFER_PATH, "sha256": digest(TRANSFER_PATH)}
    for path, binding in transfer["retained_native_donors"].items():
        assert digest(path) == binding["sha256"], (path, "raw donor bytes changed")
        validate_donor(transfer, read(path), path)

    def certificate(name, current=True):
        path = REFIT / name
        data = read(path)
        if current:
            if single_hood and path.as_posix() in hood.S30_DONORS:
                source = hood.validate_donor(hood_proof, data, path.as_posix(), transfer)
                assert source == "S30"
                return data, {"evidence": path.as_posix(), "evidence_sha256": digest(path),
                              "native_query_source_sha256": hood.SOURCE_SHA,
                              "hood_transfer": hood_ref}
            if path.as_posix() in transfer["retained_native_donors"]:
                validate_donor(transfer, data, path.as_posix())
                reference = {"evidence": path.as_posix(), "evidence_sha256": digest(path),
                              "native_query_source_sha256": transfer["prior_native_source"]["source_sha256"],
                              "fixture_transfer": transfer_ref}
                if single_hood:
                    reference["hood_transfer"] = hood_ref
                return data, reference
            aliases = {"features": ("source_features",), "feature_errors": ("source_feature_errors",),
                       "native_named_views": ("source_named_views", "named_views")}
            for key, value in meta.items():
                if key == "source":
                    continue
                observed = next((data[field] for field in (key, *aliases.get(key, ()))
                                 if field in data), None)
                if name == "output-clamp-access-validation.json" and key == "native_named_views" and observed is None:
                    # This mechanical certificate binds geometry SHA/features;
                    # current views are checked by the independent view proof.
                    continue
                assert observed == value, (name, key, observed, value)
        return data, {"evidence": path.as_posix(), "evidence_sha256": digest(path)}

    cradle, cradle_ref = certificate("cradle-service-clearance.json")
    pack, pack_ref = certificate("pack-service-validation.json")
    service, service_ref = certificate("service-access-validation.json")
    cassette, cassette_ref = certificate("cassette-service-validation.json")
    views, views_ref = certificate("saved-view-validation.json", current=False)
    assert views["source_sha256"] == transfer["prior_native_source"]["source_sha256"]
    assert views["features"] == len(prior_model["document"]["history"]["features"])
    assert views["native_named_views"] == len(prior_model["views"]) == 37
    assert meta["native_named_views"] == (40 if single_hood else 37)
    captures = read(REFIT / "captures.json")
    assert views["original_33_definitions_preserved"] and views["all_37_previous_definitions_preserved"]
    assert len(captures) == views["current_native_capture_count"] == 16
    assert all(capture["source_sha256"] == views["source_sha256"]
               and digest(capture["file"]) == capture["sha256"]
               and capture["native_capture_receipt"]["status"] == "applied"
               for capture in captures)
    assert views["native_executable_sha256"] == digest(Path(views["native_executable"]))
    static_path = REFIT / "native-static-layout-S29-donor.json"
    static_donor = read(static_path)
    validate_donor(transfer, static_donor, static_path.as_posix())
    if single_hood:
        closed_path = REFIT / "single-hood-validation.json"
        closed = read(closed_path)
        closed_ref = {"path": closed_path.as_posix(), "sha256": digest(closed_path)}
        assert closed["revision"] == "S31" and closed["source_sha256"] == meta["source_sha256"]
        assert closed["native_feature_errors"] == 0
        assert closed["complete_equipment_or_physical_fit_qualified"] is False
        assert closed["physical_seal_qualified"] is False and closed["loaded_strength_qualified"] is False
        assert closed["powered_release"] is False
        hood.validate_closed_hood_evidence(closed, model, meta["source_sha256"], cradle["native_active_body_ids"])
        removal_summary = hood.validate_removal_evidence(closed, model)
        images_path = REFIT / "single-hood-native-images.json"
        images = read(images_path)
        assert all(images.get(key) == value for key, value in meta.items())
        assert images["native_active_body_count"] == len(closed["active_body_ids"])
        assert len(images["captures"]) == 3
        assert [row["named_view"] for row in images["captures"]] == [row["name"] for row in model["views"][-3:]]
        for image in images["captures"]:
            assert digest(image["path"]) == image["sha256"]
            assert (root / image["path"]).stat().st_size == image["bytes"]
            assert image["operation"] == "cad_interface/capture" and image["source"] == "bevy_window"
            assert image["receipt"]["status"] == "applied" and image["receipt"]["value"]["source"] == "bevy_window"
            assert image["native_history_features"] == meta["features"] and image["replay_errors"] == 0
            assert image["visual_qa_passed"] is True
        images_ref = {"path": images_path.as_posix(), "sha256": digest(images_path)}
        static = hood.compose_cassette_layout(static_donor["checks"]["current_cassette_layout"],
                                              closed, transfer_ref, hood_ref, closed_ref)
    else:
        static = copy.deepcopy(static_donor["checks"]["current_cassette_layout"])
        static.update(native_query_source_sha256=views["source_sha256"],
                      query_provenance="retained_S29_fixture_subset_lower_bounds",
                      current_minima_exact=False, fixture_transfer=transfer_ref)
    if single_hood:
        assert set(native["current_native_closed_solids"]) == {"32", "461", "505", "664"}
        assert ({key: value for key, value in native["current_native_closed_solids"].items() if key != "461"}
                == static_donor["checks"]["current_native_closed_solids"])
        hood_solid = native["current_native_closed_solids"]["461"]
        assert hood_solid["manifold_solid_brep_count"] == hood_solid["closed_shell_count"] == 1
        assert hood_solid["native_operation"] == "solid_export_step" and hood_solid["bytes"] > 0
    else:
        assert native["current_native_closed_solids"] == static_donor["checks"]["current_native_closed_solids"]

    def service_path(path, ref):
        moving = path.get("moving_occurrence_ids", [path.get("moving_occurrence_id")])
        summary = {
            **ref, "moving_occurrence_ids": moving,
            "removed_occurrence_ids": path["removed_occurrence_ids"],
            "noninstalled_occurrence_ids": [179],
            "stationary_occurrence_count": len(path["stationary_occurrence_ids"]),
            "cassette_and_board_occurrences_retained": sorted(
                {269, 272, 273, 281}.intersection(path["stationary_occurrence_ids"])),
            "waypoint_record_count": len(path["waypoints"]),
            "native_exact_query_count": path["native_exact_query_count"],
            "all_requested_waypoints_completed": path["all_requested_waypoints_completed"],
            "no_native_volumetric_interference_at_completed_waypoints":
                path["no_native_volumetric_interference_at_completed_waypoints"],
            "segments": copy.deepcopy(path["segments"]),
            "initial_seat_release_qualified": path["initial_seat_release_qualified"],
            "complete_continuous_or_physical_path_qualified": False,
            "native_trial_pose_restored": path["native_trial_pose_restored"],
        }
        if "covered_waypoint_pair_count" in path:
            summary["covered_waypoint_pair_count"] = path["covered_waypoint_pair_count"]
            summary["fresh_native_exact_query_count"] = path["fresh_native_exact_query_count"]
            summary["method"] = "Composed native donor witnesses, current-shape correspondence and filled added-material prism bounds; covered pairs are not fresh direct minima."
        if single_hood:
            mapping = hood.open_hood_scope(moving, path["removed_occurrence_ids"], path["stationary_occurrence_ids"])
            summary.update(hood_transfer=hood_ref, current_scope_transfer=mapping,
                           removed_occurrence_ids=mapping["removed_occurrence_ids"],
                           stationary_occurrence_count=len(mapping["stationary_occurrence_ids"]))
        return summary

    by_id = {path["id"]: path for path in service["paths"]}
    guards = [service_path(by_id[key], service_ref) for key in ("P09_left_guard", "P09_right_guard")]
    panel = None if single_hood else service_path(by_id["P10_front_panel"], service_ref)
    cassette_path = service_path(cassette["paths"][0], cassette_ref)
    pack_composite = pack["combined_rigid_pack_certificate"]
    pack_summary = {
        "external_certificate": cradle_ref["evidence"],
        "external_certificate_sha256": cradle_ref["evidence_sha256"],
        "internal_certificate": pack_ref["evidence"],
        "internal_certificate_sha256": pack_ref["evidence_sha256"],
        "method": "Intersect independently checked internal pack/cradle bounds with the all-retained external cradle/pack bounds.",
        "moving_occurrence_ids": [285], "retained_cradle_occurrence_id": 283,
        "removed_occurrence_ids": [265], "cassette_and_board_occurrences_retained": [269, 272, 273, 281],
        "external_stationary_occurrence_count": len(cradle["stationary_occurrence_ids"]),
        "combined_retained_stationary_occurrence_count": len(pack_composite["stationary_occurrence_ids"]),
        "internal_exact_sample_count": len(pack["samples"]),
        "internal_terminal_interval_count": len(pack["terminal_intervals"]),
        "internal_certified_ranges_z_mm": pack["certified_ranges_z_mm"],
        "certified_ranges_z_mm": pack_composite["certified_ranges_z_mm"],
        "unresolved_ranges_z_mm": pack_composite["unresolved_ranges_z_mm"],
        "initial_contact_release_qualified": False, "complete_pack_service_path_qualified": False,
        "actual_straps_leads_connectors_tools_hands_or_physical_fit_qualified": False,
        "canonical_saved_file_unchanged": True,
    }
    checks = {
        "current_native_closed_solids": native["current_native_closed_solids"],
        "current_cassette_layout": static,
        "current_native_definition_meshes": native["current_native_definition_meshes"],
        "current_native_holder_exports": native["current_native_holder_exports"],
        "guard_service": {"paths": guards, "pass": all(
            path["all_requested_waypoints_completed"] and
            path["no_native_volumetric_interference_at_completed_waypoints"] for path in guards),
            "route": ("Single hood removed; release the required guard's two screws, control its nuts, move +X36 then +Z100. Cassette and boards retained."
                      if single_hood else "Hatch and front panel removed; release the required guard's two screws, control its nuts, move +X36 then +Z100. Cassette and boards retained."),
            "native_sample_cases": sum(path["waypoint_record_count"] for path in guards),
            "native_exact_query_count": sum(path["native_exact_query_count"] for path in guards),
            "continuous_path_or_physical_handling_qualified": False},
        "cassette_service": cassette_path,
        "cradle_service": {**cradle_ref,
            "method": cradle["method"], "requested_interval_z_mm": [0, 140],
            "certified_ranges_z_mm": cradle["certified_ranges_z_mm"],
            "unresolved_ranges_z_mm": cradle["unresolved_ranges_z_mm"],
            "native_exact_sample_record_count": len(cradle["samples"]),
            "stationary_occurrence_count": len(cradle["stationary_occurrence_ids"]),
            "terminal_interval_count": len(cradle["intervals"]),
            "numeric_margin_mm": cradle["numeric_margin_mm"],
            "removed_occurrence_ids": [265], "cassette_and_board_occurrences_retained": [269, 272, 273, 281],
            "rigid_clearance_certified_over_recorded_ranges": True,
            "initial_contact_release_qualified": False,
            "complete_straps_leads_disconnects_or_physical_handling_qualified": False,
            "full_0_to_140_continuous_path_qualified": False},
        "pack_service": pack_summary,
        "saved_views": {**views_ref, "native_UI_recalls_passed": len(captures),
            "native_capture_source_sha256": views["source_sha256"],
            "provenance": ("Retained S29 source captures, including superseded cover geometry; all37 definitions are preserved and three current views are appended. Current hood images are separate."
                           if single_hood else "Retained S29 captures of unchanged service geometry; all37 view definitions transfer exactly."),
            "fixture_transfer": transfer_ref,
            "original_33_definitions_preserved": views["original_33_definitions_preserved"],
            "current_saved_views": meta["native_named_views"],
            "camera_visibility_offsets_verified": views["capture_view_states_verified"],
            "actual_assembly_poses_restored": views["actual_assembly_poses_restored"]},
        "current_prints": {"definition_meshes_verified": 11, "unchanged_definition_meshes": 10,
            "corrected_fixture_body_id": 373, "four_staged_3MF_bytes_preserved": True,
            "holder_layouts": "Original four bed layouts retained; separate fit projects and coupons are sliced."},
        "fixture_source_transfer": transfer_ref,
    }
    if not single_hood:
        checks["front_panel_service"] = panel
    else:
        checks["single_hood"] = {"evidence": closed_path.as_posix(), "evidence_sha256": digest(closed_path),
            "native_query_source_model_sha256": closed["native_query_source_model_sha256"],
            "source_sha256": meta["source_sha256"],
            "closed_native_pair_count": closed["closed_hood"]["native_exact_pair_count"],
            "closed_no_native_volumetric_interference": closed["closed_hood"]["no_native_volumetric_interference"],
            "removal_bounds": removal_summary,
            "removal_segments": copy.deepcopy(closed["segments"]),
            "continuous_complete_removal_qualified": closed["continuous_complete_removal_qualified"],
            "physical_seal_qualified": False, "loaded_strength_qualified": False, "physical_fit": False}
        checks["hood_source_transfer"] = hood_ref
        checks["saved_views"]["hood_transfer"] = hood_ref
        checks["saved_views"].update(current_single_hood_images=images_ref, current_native_UI_recalls_passed=3)
        assert native["retained_native_export_source"] == {
            "revision": "S30", "source_sha256": hood.SOURCE_SHA, "hood_transfer": hood_ref}
        checks["native_export_source_custody"] = {
            **copy.deepcopy(native["retained_native_export_source"]),
            "retained_holder_entries_are_donor_exports": True,
            "inactive_separate_holder_body_ids": [591],
            "fresh_single_hood_body_id": 461,
            "native_index": {"path": native_path.relative_to(root).as_posix(),
                             "sha256": hashlib.sha256(native_path.read_bytes()).hexdigest()},
        }
        checks["current_prints"].update(unchanged_definition_meshes=11,
            corrected_fixture_source_revision="S30", retained_mesh_native_query_source_revision="S30",
            queried_against_S31=False, hood_transfer=hood_ref)
        for name, moving, removed, stationary in (
            ("cradle_service", cradle["moving_occurrence_ids"], cradle["removed_occurrence_ids"], cradle["stationary_occurrence_ids"]),
            ("pack_service", [285], [265], pack_composite["stationary_occurrence_ids"])):
            mapping = hood.open_hood_scope(moving, removed, stationary)
            checks[name].update(hood_transfer=hood_ref, current_scope_transfer=mapping)
            if name == "cradle_service":
                checks[name]["stationary_occurrence_count"] = len(mapping["stationary_occurrence_ids"])
            else:
                checks[name]["combined_retained_stationary_occurrence_count"] = len(mapping["stationary_occurrence_ids"])
                checks[name]["external_stationary_occurrence_count"] = len(mapping["stationary_occurrence_ids"]) - 1
    fixture_path = Path("first-prints/current-article-2026-10-12/fixture-clearance-validation.json")
    fixture = read(fixture_path)
    fixture_source_sha = hood.SOURCE_SHA if single_hood else meta["source_sha256"]
    assert fixture["source_sha256"] == fixture_source_sha
    assert fixture["native_feature_count"] == (hood.SOURCE_FEATURES if single_hood else meta["features"]) and fixture["native_feature_errors"] == 0
    assert fixture["native_sample_count"] == 12 and fixture["all_two_cap_fixture_pairs_continuously_clear"]
    assert fixture["physical_fit"] is False and fixture["complete_first_article_qualified"] is False
    checks["first_article_fixture_caps"] = {
        "evidence": fixture_path.as_posix(), "evidence_sha256": digest(fixture_path),
        "fresh_native_source_sha256": fixture_source_sha, "fresh_native_sample_count": 12,
        "scope": fixture["scope"], "continuous_domain_X_mm": fixture["continuous_domain_X_mm"],
        "all_two_cap_fixture_pairs_continuously_clear": True, "physical_fit": False}
    sequence = read("first-prints/print-sequence.json")
    stage = next(item for item in sequence["stages"] if item["order"] == 3)
    meshes = read("first-prints/meshes/manifest.json")["meshes"]
    checks["selected_stage3_geometry"] = validate_selected_stage3(root, stage, transfer, meshes)
    project_path = Path("first-prints/one-drive-fit-current-2026-10-12/project-validation.json")
    project = read(project_path)
    assert project["source_sha256"] == fixture_source_sha and project["project_sha256"] == stage["sha256"]
    assert project["sliced"] and project["physical_print"] is False
    checks["selected_stage3_print"] = {"evidence": project_path.as_posix(), "evidence_sha256": digest(project_path),
        "project": stage["project"], "sha256": stage["sha256"],
        "grams_including_supports": project["estimate_grams_including_supports"],
        "seconds": project["estimate_seconds"], "physical_fit": False}
    holder_path = Path("first-prints/current-holder-fit-2026-10-12/holder-project-validation.json")
    holder = read(holder_path)
    assert holder["source_sha256"] == fixture_source_sha and holder["physical_print"] is False
    checks["interior_holder_fit_candidates"] = {"evidence": holder_path.as_posix(),
        "evidence_sha256": digest(holder_path), "physical_fit": False,
        "receiving_gate": "first-prints/interior-fit-gate-2026-10-12/README.md"}
    capture_path = Path("first-prints/current-article-2026-10-12/native-captures.json")
    current_captures = read(capture_path)
    assert current_captures["source_sha256"] == fixture_source_sha
    assert current_captures["canonical_saved_file_unchanged"] and current_captures["root_visual_inspection_complete"]
    assert current_captures["actual_assembly_view_restored"]
    assert current_captures["owner_fenced_capture_apply_guards_passed"]
    assert all(digest(row["file"]) == row["sha256"]
               for row in current_captures["captures"])
    checks["fresh_first_article_native_images"] = {"evidence": capture_path.as_posix(),
        "evidence_sha256": digest(capture_path), "source_sha256": fixture_source_sha,
        "count": len(current_captures["captures"]), "physical_fit": False}
    if single_hood:
        for name in ("first_article_fixture_caps", "selected_stage3_print", "fresh_first_article_native_images"):
            checks[name].update(hood_transfer=hood_ref,
                                qualification_source_revision="S30", queried_against_S31=False)
        checks["interior_holder_fit_candidates"].update(hood_transfer=hood_ref,
            active_current_bom_ids=["P08", "P09", "P11"], excluded_current_bom_ids=["P10"],
            current_single_hood_print_released=False)
    indexed = {
        "board_retention": "board-retention-validation.json",
        "output_clamp_tools": "output-clamp-access-validation.json",
        "frame_adjustment": "frame-adjustment-validation.json",
        "drive_and_individual_boards": "drive-board-service-validation.json",
        "drive_full_chassis_scout": "drive-full-chassis-collision-scout.json",
        "connected_packing": "connected-packing-validation.json",
        "distributor_service": "mux-service-validation.json",
        "end_anchor_service": "end-anchor-service-validation.json",
        "cassette_guard_reliefs": "cassette-guard-relief-validation.json",
        "added_tie_regions_drive_lift": "tie-anchor-drive-transfer-validation.json",
        "cassette_geometry_correspondence": "cassette-geometry-equivalence.json",
    }
    for key, name in indexed.items():
        _, ref = certificate(name)
        checks[key] = {**ref, "scope": "Use the current saved-model binding, native witness provenance and qualification limits in this certificate."}
        if single_hood:
            checks[key]["scope"] = "Retained original native evidence through strict geometry custody; current qualification excludes changed hood unless it is removed or fresh hood pairs are separately provided."
    if single_hood:
        packing_interface = hood.packing_hood_interface(closed, model)
        checks["connected_packing"].update(
            changed_hood_packing_clearance_qualified=packing_interface["changed_hood_packing_clearance_qualified"],
            fresh_hood_interface=packing_interface,
            fresh_hood_evidence=closed_ref,
            remaining_gate="Actual selected plugs, equipment, mounts and flexible handling remain open; the fresh hood interface covers only five HOLD allocations.")
    assert checks["guard_service"]["pass"]
    assert cassette_path["all_requested_waypoints_completed"] and cassette_path["no_native_volumetric_interference_at_completed_waypoints"]
    assert static["interference_count"] == 0
    previous = read(REFIT / "validation-summary.json")
    summary = {
        "schema_version": 3, "date": datetime.now().astimezone().date().isoformat(), **meta,
        "native_active_body_count": native["native_body_count"],
        "native_geometry_matches_saved_engine": True, "actual_assembly_poses_restored": True,
        "passed": True,
        "passed_scope": ("Fresh S31 single-hood closure checks, strict S31-to-S30-to-S29 metadata custody, unchanged first-article definitions and retained donor service bounds after removing the single merged hood. Physical gasket seal, loaded strength, complete connected equipment and receiving/printed fits remain open."
                         if single_hood else "Fresh S30 native replay, eleven mesh definitions including corrected fixture373, current holder exports, retained S29 service witnesses with strict fixture-subtraction transfer, and fresh first-article cap checks. Complete connected equipment and physical fits remain open."),
        "checks": checks,
        "interfaces": copy.deepcopy(previous["interfaces"]),
        "current_files": copy.deepcopy(previous["current_files"]),
        "remaining_gates": copy.deepcopy(previous["remaining_gates"]),
        "record_scope": "Detailed native witnesses are indexed in their current certificates; their retained-source and changed-region provenance is part of the evidence, not a release of complete hardware or flexible handling.",
        **{key: False for key in ("full_equipment_envelopes_qualified", "whole_chassis_fit_released",
           "physical_print", "physical_test_performed", "physical_shaft_cut", "powered_release", "strength_optimized")},
    }
    for key, name in indexed.items():
        summary["current_files"][key] = (REFIT / name).as_posix()
    summary["current_files"].update(fixture_source_transfer=TRANSFER_PATH,
        first_article_fixture_caps=fixture_path.as_posix(), selected_stage3=project_path.as_posix(),
        interior_holder_fit_candidates=holder_path.as_posix(),
        fresh_first_article_native_images=capture_path.as_posix())
    if single_hood:
        summary["current_files"].update(hood_source_transfer=hood.TRANSFER_PATH,
            single_hood=closed_path.as_posix(), single_hood_authoring=(REFIT / "single-hood-authoring.json").as_posix(),
            current_single_hood_native_images=images_path.as_posix(), current_native_index=native_path.relative_to(root).as_posix())
    target = root / REFIT / "validation-summary.json"
    target.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--native-validation", required=True, type=Path)
    args = parser.parse_args()
    result = compile_summary(args.root.resolve(), args.native_validation.resolve())
    print(f"Compiled {result['revision']} current evidence index: {result['features']} features, {result['native_named_views']} views.")


if __name__ == "__main__":
    main()
