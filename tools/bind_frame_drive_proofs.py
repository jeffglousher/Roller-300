"""Bind retained native frame/drive witnesses to a reviewed appended saved revision.

This reads native archive metadata and existing native certificates only. It
does not author geometry, launch CAD or change shared/global validation files.
Old query sources stay explicit; subtraction plus native containment of all
new material supplements their exact scopes without expanding qualification.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import zipfile

from validate_service_access import require, separation


GEOMETRY_COLLECTIONS = ("sketches", "extrudes", "revolves", "sweeps", "lofts", "ribs",
                        "fillets", "chamfers", "holes", "datum_planes", "body_features")
BASE_P08 = "d61b3d357263473d63996aed7fe1c89c771fa8c98ab5f45e5caeeb22333091cb"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")


def read_json(path):
    data = path.read_bytes()
    return json.loads(data), {"file": path.name, "sha256": sha(data), "bytes": len(data)}


def read_model(path, expected):
    data = path.read_bytes()
    require(sha(data) == expected, "Native archive source SHA binding changed")
    with zipfile.ZipFile(path) as archive:
        require(archive.testzip() is None, "Native archive CRC failed")
        model_bytes = archive.read("model.json")
    model = json.loads(model_bytes)
    require(all(feature["status"]["state"] == "ok"
                for feature in model["document"]["history"]["features"]),
            "Native model contains feature errors")
    return model, {"source_sha256": expected, "source_bytes": len(data),
                   "native_model_json_sha256": sha(model_bytes)}


def history_transfer(old, new):
    old_features = old["document"]["history"]["features"]
    new_features = new["document"]["history"]["features"]
    require(new_features[:len(old_features)] == old_features,
            "Original native feature history is not an identical prefix")
    appended_ids = {feature["id"] for feature in new_features[len(old_features):]}
    require(appended_ids and old["assembly"] == new["assembly"]
            and old["views"] == new["views"], "Saved assembly or named views changed")
    collections, added_operations = {}, []
    for key in GEOMETRY_COLLECTIONS:
        prior, current = old.get(key, []), new.get(key, [])
        require(current[:len(prior)] == prior, "Original native geometry metadata changed: " + key)
        added = current[len(prior):]
        require(all(operation["feature_id"] in appended_ids for operation in added),
                "New native geometry operation does not belong to appended history")
        collections[key] = {"old_record_count": len(prior), "new_record_count": len(current),
                            "original_records_identical": True,
                            "original_records_sha256": sha(encoded(prior))}
        if key not in ("sketches", "datum_planes"):
            added_operations.extend({"collection": key, **operation} for operation in added)
    actual_targets = set()
    for operation in added_operations:
        if operation["collection"] == "extrudes":
            targets = set(operation["target_body_ids"])
            require(targets and targets <= {505, 558, 575}, "New solid operation targets an unreviewed body")
            require(operation["operation"] == "cut"
                    or (operation["operation"] == "join" and targets == {505}),
                    "New material is not confined to the certified cassette")
        elif operation["collection"] == "body_features":
            targets = set(operation["body_ids"])
            require(operation["type"] == "move_copy" and targets == {827}
                    and operation["copy"] is False
                    and operation["translation"] == {"x": 0, "y": -2, "z": 0}
                    and operation["rotation"] == [0, 0, 0, 1],
                    "New body feature changes reviewed physical geometry")
        else:
            raise ValueError("Unreviewed new native geometry operation: " + operation["collection"])
        actual_targets.update(targets)
    return {"old_feature_count": len(old_features), "final_feature_count": len(new_features),
            "identical_original_native_feature_prefix": True,
            "original_native_feature_prefix_sha256": sha(encoded(old_features)),
            "native_geometry_metadata_prefixes": collections,
            "assembly_identical": True, "assembly_metadata_sha256": sha(encoded(old["assembly"])),
            "all_named_views_identical": True, "named_view_count": len(new["views"]),
            "named_views_metadata_sha256": sha(encoded(old["views"])),
            "appended_native_geometry_operations": added_operations,
            "appended_geometry_target_body_ids": sorted(actual_targets),
            "frame_cap_input_Pi_Pix_and_proxy_geometry_and_occurrences_retained": True,
            "guard_changes_subtractive_only": True,
            "moved_HOLD827_excluded_from_installed_physical_service_scope": True}


def validate_added_proof(proof, equality, moving):
    require(proof["inspection_complete"] is True and proof["native_feature_errors"] == 0
            and proof["actual_candidate_extra_material_contained_in_static_cover_union"] is True
            and proof["base_P08_STEP_sha256"] == BASE_P08
            and proof["continuous_input_translation_Z_mm"] == [0, 140],
            "Added-material native containment or input sweep is incomplete")
    require(equality["canonical_binding_verified"] is True
            and equality["full_body_equivalence"]["passed"] is True
            and equality["final_candidate_STEP_sha256"] == proof["candidate_P08_STEP_sha256"],
            "Final saved cassette correspondence is missing")
    checks = equality["full_body_equivalence"]["checks"]
    hashes = {proof["candidate_P08_STEP_sha256"], equality["canonical_native_STEP_sha256"]}
    require(len(checks) == 2 and {row["direction"] for row in checks}
            == {"candidate_minus_actual", "actual_minus_candidate"}
            and all({row["target_STEP_sha256"], row["tool_STEP_sha256"]} == hashes
                    and row["native_feature_error_count"] == 0
                    and row["empty"] is True
                    and all(count == 0 for count in row["native_result_counts"].values()) for row in checks),
            "Native final cassette full-body differences are not both empty")
    covers = {row["id"]: row for row in proof["native_padded_covers"]}
    containment_checks = proof["native_added_cover_checks"]
    material_covers = [row for row in proof["native_padded_covers"] if row["kind"] == "candidate_material"]
    require(len(containment_checks) == 1 + len(material_covers)
            and [row["check"] for row in containment_checks]
            == ["candidate_minus_original_base"]
            + ["residual_added_material_minus_" + row["id"] for row in material_covers]
            and all(set(row["native_topology_counts"]) == {"faces", "edges"}
                    and all(type(count) is int and count >= 0
                            for count in row["native_topology_counts"].values())
                    for row in containment_checks)
            and all(count == 0 for count in containment_checks[-1]["native_topology_counts"].values()),
            "Native added-material static cover containment is missing or nonempty")
    imports = {row["source_body"]: row["native_body"] for row in proof["native_imports"]}
    require(set(imports) == set().union(*moving.values()) and len(covers) == 6
            and sum(row["kind"] == "candidate_material" for row in covers.values()) == 3,
            "Expected three actual pad covers and three nominal head/play covers")
    expected = {(side, body, region) for side, bodies in moving.items()
                for body in bodies for region in covers}
    rows = proof["native_exact_input_inverse_cover_pairs"]
    require(len(rows) == 168 and {(row["side"], row["moving_source_body"], row["region_id"])
                                for row in rows} == expected, "Added-region native pair coverage differs")
    for row in rows:
        pair = row["native_pair"]
        require({pair["body_a"], pair["body_b"]}
                == {imports[row["moving_source_body"]], covers[row["region_id"]]["inverse_native_body"]},
                "Retained native added-material pair body identity differs")
        distance, collision = separation(pair)
        require(not collision, "Retained native direct pair contains overlap")
        # The final six covers did not need the independently tested anomaly fallback.
        require(row["distance_basis"] == "direct_native_exact", "Unexpected final-cover fallback scope")
        bound = distance - proof["numeric_margin_mm"]
        require(bound > 0 and math.isclose(bound, row["verified_continuous_clearance_lower_bound_mm"], abs_tol=1e-9),
                "Retained native positive clearance bound differs")
    return {"candidate_STEP_sha256": proof["candidate_P08_STEP_sha256"],
            "canonical_STEP_sha256": equality["canonical_native_STEP_sha256"],
            "native_full_body_equivalence_checks": deepcopy(checks),
            "actual_added_material_contained_in_three_native_static_covers": True,
            "continuous_input_lift_Z_mm": [0, 140], "native_exact_pad_pair_count": 84,
            "native_exact_nominal_head_full_slot_play_pair_count": 84,
            "minimum_raw_native_clearance_mm": proof["minimum_native_inverse_cover_input_clearance_mm"],
            "minimum_verified_clearance_lower_bound_mm": proof["minimum_verified_continuous_input_clearance_lower_bound_mm"],
            "fully_plugged_selected_equipment_or_physical_handling_qualified": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--prior-source", type=Path, required=True)
    parser.add_argument("--prior-sha256", required=True)
    parser.add_argument("--expected-sha256", required=True)
    args = parser.parse_args()
    root = args.root.resolve()
    directory = root / "design/interior-refit-2026-10-10"
    source = root / "Roller-300.nbcad"
    old, old_binding = read_model(args.prior_source, args.prior_sha256)
    new, new_binding = read_model(source, args.expected_sha256)
    history = history_transfer(old, new)
    parameters = json.loads((root / "parameters.json").read_text(encoding="utf-8"))
    moving = {side: set(parameters["assembly_parts"][f"input moving bodies {side}"])
              for side in ("L", "R")}
    equality, equality_binding = read_json(directory / "cassette-geometry-equivalence.json")
    require(equality["source_sha256"] == args.expected_sha256, "Equivalence saved-source binding differs")
    added_path = directory / "tie-anchor-drive-transfer-validation.json"
    added, added_binding = read_json(added_path)
    original_added_binding = added.get("original_native_query_record", added_binding)
    added_transfer = validate_added_proof(added, equality, moving)
    custody = {"schema_version": 1, "record_kind": "Native frame/drive witness saved-source custody transfer",
               "checked_at_utc": datetime.now(timezone.utc).isoformat(),
               "prior_native_query_source": old_binding, "final_saved_native_source": new_binding,
               "native_history_custody": history,
               "cassette_geometry_equivalence": equality_binding,
               "cassette_added_material_native_transfer": added_transfer,
               "original_native_added_material_query_record": original_added_binding,
               "physical_fit": False, "shared_desktop_modified": False}
    custody_path = directory / "frame-drive-final-source-transfer.json"
    custody_path.write_text(json.dumps(custody, indent=2) + "\n", encoding="utf-8")
    custody_binding = {"file": custody_path.name, "sha256": sha(custody_path.read_bytes())}
    added.update({"revision": "S29", "source": "Roller-300.nbcad", "source_sha256": args.expected_sha256,
                  "original_native_query_record": original_added_binding,
                  "features": history["final_feature_count"], "feature_errors": 0,
                  "native_named_views": history["named_view_count"], "prototype_only": False,
                  "final_saved_canonical_geometry_binding_required": False,
                  "final_saved_source_transfer": custody_binding,
                  "final_saved_canonical_body505_native_equivalent_to_candidate": True,
                  "final_saved_canonical_body505_STEP_sha256": equality["canonical_native_STEP_sha256"]})
    added_path.write_text(json.dumps(added, indent=2) + "\n", encoding="utf-8")
    final_added_binding = {"file": added_path.name, "sha256": sha(added_path.read_bytes())}
    for filename in ("frame-adjustment-validation.json", "drive-board-service-validation.json",
                     "drive-full-chassis-collision-scout.json"):
        path = directory / filename
        proof, original_binding = read_json(path)
        require(proof["source_sha256"] in {args.prior_sha256, args.expected_sha256},
                "Retained proof query source differs: " + filename)
        if "original_native_query_source" not in proof:
            proof["original_native_query_source"] = {
                key: deepcopy(proof[key]) for key in ("source_sha256", "features", "feature_errors",
                                                       "native_named_views")}
            proof["original_native_query_source"]["retained_record_sha256_before_final_binding"] = original_binding["sha256"]
        proof.update({"source_sha256": args.expected_sha256, "features": history["final_feature_count"],
                      "feature_errors": 0, "native_named_views": history["named_view_count"],
                      "final_saved_source_transfer": custody_binding,
                      "canonical_saved_file_unchanged_by_validation_and_transfer_tools": True})
        if filename != "frame-adjustment-validation.json":
            proof["final_cassette_added_material_transfer"] = {
                **final_added_binding, **added_transfer, "retained_and_subtracted_geometry_original_witnesses_preserved": True}
        if filename == "drive-board-service-validation.json":
            if "native_evidence_bindings_at_original_compilation" not in proof:
                proof["native_evidence_bindings_at_original_compilation"] = deepcopy(proof["native_evidence_bindings"])
            proof["native_evidence_bindings"]["cassette-geometry-equivalence"] = equality_binding
            frame_path = directory / "frame-adjustment-validation.json"
            proof["native_evidence_bindings"]["frame-adjustment-validation"] = {
                "sha256": sha(frame_path.read_bytes()), "bytes": frame_path.stat().st_size}
            model_transfer = proof["saved_model_transfer"]
            if "original_saved_model_transfer" not in proof:
                proof["original_saved_model_transfer"] = deepcopy(model_transfer)
            model_transfer["current_P08_STEP_sha256"] = equality["canonical_native_STEP_sha256"]
            model_transfer["prototype_P08_STEP_sha256"] = equality["final_candidate_STEP_sha256"]
            model_transfer["final_P08_STEP_sha256"] = equality["final_candidate_STEP_sha256"]
            model_transfer["current_P08_correspondence_candidate_STEP_sha256"] = equality["final_candidate_STEP_sha256"]
            model_transfer["full_native_P08_bidirectional_difference_empty"] = True
            model_transfer["original_P08_proof_source_retained_in_original_saved_model_transfer"] = True
            proof["final_added_material_Z_gap_to_nominal_PCB_swept_prisms_mm"] = min(
                board["bounds_xyz_mm"][0][2] - cover["static_bounds_xyz_mm"][1][2]
                for board in proof["individual_nominal_PCB_lifts"]
                for cover in added["native_padded_covers"] if cover["kind"] == "candidate_material")
            proof["final_added_material_Z_gap_basis"] = "Verified native added-material cover union lies below both filled nominal PCB lift prisms; current guards have only native cuts. Original prism witnesses remain unchanged."
        if filename == "drive-full-chassis-collision-scout.json":
            proof["final_saved_scope_transfer"] = "Original exact near-pair waypoint witnesses and native box scout are retained. Guard/P08 subtractions cannot introduce overlap; all actual P08 additions fit three native covers with positive clearance from every input body for Z0..140. Far-pair and inter-waypoint full-chassis qualification remain false."
        path.write_text(json.dumps(proof, indent=2) + "\n", encoding="utf-8")
    require(sha(source.read_bytes()) == args.expected_sha256, "Canonical changed during source transfer")
    print(json.dumps({"source_sha256": args.expected_sha256, "features": history["final_feature_count"],
                      "native_history_prefix_verified": True, "bound_files": 4,
                      "full_fixed_chassis_continuous_qualified": False}))


if __name__ == "__main__":
    main()
