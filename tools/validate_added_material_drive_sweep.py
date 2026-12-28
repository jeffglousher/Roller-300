"""Prove prototype added material clears unchanged drives during vertical lift.

Only an owned installed-native helper imports, cuts and creates geometry. A
native candidate-minus-base cut must fit inside a declared static cover; the
corresponding inverse-lift prism is checked against all 28 rigid input bodies.
This supplements existing proofs for retained/subtracted material and never
qualifies complete equipment, handling or all other stationary interfaces.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from native_cad_client import NativeCadClient
from validate_frame_adjustment import geometry_record, import_one
from validate_service_access import checked, require, separation


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def occurrence_map(client):
    structure = checked(client, "assembly_document")["component_structure"]
    definitions = {definition["id"]: definition for definition in structure["definitions"]}
    result = {}
    for occurrence in structure["occurrences"]:
        require(occurrence["local_pose"] == {"translation": [0, 0, 0], "rotation": [0, 0, 0, 1]}
                and definitions[occurrence["component_id"]]["local_coordinate_system"]
                == {"translation": [0, 0, 0], "rotation": [0, 0, 0, 1]},
                "Native imported-body/prism instance is not at its neutral world datum")
        for body in definitions[occurrence["component_id"]]["body_ids"]:
            require(body not in result, "Imported native scene has duplicate body instances")
            result[body] = occurrence["id"]
    return result


def native_prism(client, name, low, high):
    calls = []

    def apply(tool, arguments):
        calls.append({"tool": tool, "arguments": arguments})
        return checked(client, tool, arguments)

    datum = apply("construction_plane_offset", {
        "reference": {"type": "origin_plane", "plane": "xy"},
        "distance": low[2], "name": name + " floor"})["planes"][-1]["datum_id"]
    apply("sketch_begin", {"plane": {"type": "datum_plane", "datum_id": datum}, "name": name})
    apply("sketch_set_grid_snap", {"enabled": False})
    apply("sketch_add_rectangle_locked", {
        "mode": "two_point", "anchor": {"x": low[0], "y": low[1]},
        "corner_hint": {"x": high[0], "y": high[1]},
        "width_mm": high[0] - low[0], "height_mm": high[1] - low[1], "ctrl_held": True})
    apply("sketch_finish", {})
    before = {body["id"] for body in checked(client, "cad_compare_solids")["bodies"]}
    apply("solid_extrude", {"sketch_name": name, "profile_indices": [0],
                           "operation": "new_body", "extent": {
                               "type": "distance", "distance": high[2] - low[2]},
                           "taper_angle_deg": 0, "flip": False, "target_body_ids": []})
    compare = checked(client, "cad_compare_solids")
    new = {body["id"] for body in compare["bodies"]} - before
    require(len(new) == 1 and compare["error_count"] == 0, "Native cover prism creation failed")
    body = new.pop()
    return body, calls, next(record for record in compare["bodies"] if record["id"] == body)


def exact_native_pair(client, body_a, body_b):
    occurrences = occurrence_map(client)
    require(body_a in occurrences and body_b in occurrences,
            "Native pair body has no unique neutral instance")
    reply = checked(client, "assembly_interference_check", {
        "occurrence_ids": [occurrences[body_a], occurrences[body_b]],
        "clearance_threshold_mm": 1000})
    require(reply.get("exact") is True and len(reply.get("pairs", [])) == 1,
            "Native exact pair omitted or duplicated")
    pair = reply["pairs"][0]
    actual = {(pair.get("body_a"), pair.get("occurrence_a")),
              (pair.get("body_b"), pair.get("occurrence_b"))}
    require(actual == {(body_a, occurrences[body_a]), (body_b, occurrences[body_b])},
            "Native exact pair identity differs from requested bodies and occurrences")
    separation(pair)
    return pair


def empty_native_counts(reply, body):
    geometry = geometry_record(reply, body)
    require(geometry is not None, "Native enclosure containment lacks BRep topology")
    counts = {key: len(geometry[key]) for key in ("faces", "edges")}
    mesh = geometry["mesh"]
    require(isinstance(mesh, dict), "Native residual lacks valid mesh representation")
    for key in ("positions", "indices", "vertices", "triangles"):
        if key in mesh:
            counts["mesh_" + key] = len(mesh[key])
    require(all(count == 0 for count in counts.values()),
            "Display-derived enclosure did not contain the actual native source BRep")
    return counts


class VerifiedNativeSourceEnclosures:
    """Reuse a native containment witness only while its source binding stays valid."""

    def __init__(self, client, exports, native, padding_mm, records):
        require(math.isfinite(padding_mm) and padding_mm > 0, "Invalid enclosure padding")
        self.client, self.exports, self.native = client, exports, native
        self.padding, self.records, self.cache = padding_mm, records, {}

    def get(self, body):
        source = self.exports[body]
        source_path = Path(source["path"])
        require(digest(source_path) == source["sha256"], "Fallback source STEP binding changed")
        occurrences = occurrence_map(self.client)
        require(self.native[body] in occurrences, "Fallback source has no neutral instance")
        metrics = next(record for record in checked(self.client, "cad_compare_solids")["bodies"]
                       if record["id"] == self.native[body])
        if body in self.cache:
            record = self.cache[body]
            require(record["source_STEP_sha256"] == source["sha256"]
                    and record["source_native_body"] == self.native[body]
                    and record["source_native_occurrence"] == occurrences[self.native[body]]
                    and record["source_native_metrics"] == metrics,
                    "Cached enclosure source identity or native geometry changed")
            enclosure = record["native_enclosure_body"]
            require(occurrences.get(enclosure) == record["native_enclosure_occurrence"],
                    "Cached native enclosure identity changed")
            retained = next(row for row in checked(self.client, "cad_compare_solids")["bodies"]
                            if row["id"] == enclosure)
            require(retained == record["native_enclosure_metrics"],
                    "Cached native enclosure geometry changed")
            record["validated_cache_reuse_count"] += 1
            return enclosure
        low, high = metrics["bbox_min"], metrics["bbox_max"]
        require(low is not None and high is not None and len(low) == len(high) == 3
                and all(type(v) in (int, float) and math.isfinite(v) for v in low + high)
                and all(a < b for a, b in zip(low, high)),
                "Native source lacks finite enclosure candidates")
        low = [value - self.padding for value in low]
        high = [value + self.padding for value in high]
        clone = import_one(self.client, source_path)
        require(digest(source_path) == source["sha256"], "Fallback STEP changed during clone import")
        enclosure, calls, enclosure_metrics = native_prism(
            self.client, f"Native verified source body {body} enclosure", low, high)
        reply = checked(self.client, "solid_combine", {
            "target_body_id": clone, "tool_body_ids": [enclosure],
            "operation": "cut", "keep_tools": True})
        counts = empty_native_counts(reply, clone)
        retained = next(row for row in checked(self.client, "cad_compare_solids")["bodies"]
                        if row["id"] == self.native[body])
        require(retained == metrics, "Original input geometry changed during enclosure verification")
        occurrences = occurrence_map(self.client)
        record = {"source_body": body, "source_STEP_sha256": source["sha256"],
                  "source_native_body": self.native[body],
                  "source_native_occurrence": occurrences[self.native[body]],
                  "source_native_metrics": metrics, "native_enclosure_bounds_xyz_mm": [low, high],
                  "native_enclosure_body": enclosure,
                  "native_enclosure_occurrence": occurrences[enclosure],
                  "native_enclosure_metrics": enclosure_metrics,
                  "native_literal_enclosure_operations": calls,
                  "native_source_clone_minus_enclosure_topology_counts": counts,
                  "native_source_containment_verified": True, "source_geometry_retained": True,
                  "native_source_pose_neutral": True, "validated_cache_reuse_count": 0}
        self.records.append(record)
        self.cache[body] = record
        return enclosure


def clearance_basis(client, source_body, cover_body, enclosures, numeric_margin_mm):
    require(math.isfinite(numeric_margin_mm) and numeric_margin_mm > 0,
            "Invalid native clearance margin")
    pair = exact_native_pair(client, enclosures.native[source_body], cover_body)
    distance, collision = separation(pair)
    record = {"native_pair": pair, "distance_basis": "direct_native_exact"}
    if collision:
        record["native_volumetric_interference"] = True
        return record
    if distance <= numeric_margin_mm:
        enclosure = enclosures.get(source_body)
        witness = exact_native_pair(client, enclosure, cover_body)
        distance, collision = separation(witness)
        record.update({"distance_basis": "verified_native_enclosure",
                       "native_enclosure_inverse_cover_pair": witness,
                       "direct_native_distance_requires_anomaly_review": True})
    record["verified_continuous_clearance_lower_bound_mm"] = distance - numeric_margin_mm
    record["verified_positive_clearance"] = not collision and distance > numeric_margin_mm
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--base-step", type=Path, required=True)
    parser.add_argument("--base-sha256", required=True)
    parser.add_argument("--candidate-step", type=Path, required=True)
    parser.add_argument("--candidate-sha256", required=True)
    parser.add_argument("--regions", type=Path, required=True,
                        help="JSON object with regions[{id, bounds_xyz_mm:[min,max]}]; actual candidate additions only")
    parser.add_argument("--lift-mm", type=float, default=140)
    parser.add_argument("--padding-mm", type=float, default=0.1)
    parser.add_argument("--numeric-margin-mm", type=float, default=0.01)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(all(math.isfinite(value) and value > 0 for value in
                (args.lift_mm, args.padding_mm, args.numeric_margin_mm)),
            "Invalid lift or margin")
    declared = json.loads(args.regions.read_text(encoding="utf-8"))["regions"]
    require(declared and len({region["id"] for region in declared}) == len(declared),
            "Added-region identifiers are absent or duplicated")
    covers = []
    for region in declared:
        kind = region.get("kind", "candidate_material")
        require(kind in {"candidate_material", "nominal_head_slot_play"}, "Unknown added-region scope")
        low, high = region["bounds_xyz_mm"]
        require(len(low) == len(high) == 3
                and all(type(value) in (int, float) and math.isfinite(value) for value in low + high)
                and all(a < b for a, b in zip(low, high)),
                "Invalid declared region bounds")
        static_low = [value - args.padding_mm for value in low]
        static_high = [value + args.padding_mm for value in high]
        inverse_low = list(static_low)
        inverse_low[2] -= args.lift_mm
        covers.append({"id": region["id"], "kind": kind, "static_bounds_xyz_mm": [static_low, static_high],
                       "inverse_lift_bounds_xyz_mm": [inverse_low, static_high]})
    require(any(cover["kind"] == "candidate_material" for cover in covers),
            "Candidate material must have a native static containment cover")
    source = args.root.resolve() / "Roller-300.nbcad"
    original = source.read_bytes()
    require(args.output.resolve() != source, "Evidence cannot replace the canonical native project")
    require(digest(args.base_step) == args.base_sha256
            and digest(args.candidate_step) == args.candidate_sha256, "Prototype STEP binding changed")
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    exports = {record["body_id"]: record for record in manifest["exports"]}
    parameters = json.loads((args.root / "parameters.json").read_text(encoding="utf-8"))
    by_side = {side: parameters["assembly_parts"][f"input moving bodies {side}"] for side in ("L", "R")}
    moving = by_side["L"] + by_side["R"]
    require(len(moving) == len(set(moving)) == 28 and all(len(value) == 14 for value in by_side.values()),
            "Expected 28 distinct rigid input bodies")
    output = {"schema_version": 1, "record_kind": "Native prototype added-material transfer proof",
              "checked_at_utc": datetime.now(timezone.utc).isoformat(),
              "base_P08_STEP_sha256": args.base_sha256,
              "candidate_P08_STEP_sha256": args.candidate_sha256,
              "input_native_manifest_source_sha256": manifest["source_sha256"],
              "observed_saved_source_sha256_at_start": hashlib.sha256(original).hexdigest(),
              "native_geometry_source": "Native STEP imports from the input manifest; candidate and original P08 STEP exports. Saved project bytes are observed for custody only and are never loaded or changed.",
              "declared_added_material_regions": declared,
              "region_definition_sha256": digest(args.regions),
              "native_padded_covers": covers,
              "continuous_input_translation_Z_mm": [0, args.lift_mm],
              "native_cover_padding_mm": args.padding_mm, "numeric_margin_mm": args.numeric_margin_mm,
              "method": "Candidate minus base must be contained in the union of actual native static covers. At every drive translation Z=t, relative added material lies in those covers extended downward by the whole lift. Exact native separation of each unchanged input body from every inverse cover proves every translation.",
              "native_imports": [], "native_added_cover_checks": [],
              "native_exact_input_inverse_cover_pairs": [],
              "verified_native_source_enclosures": [],
              "complete_full_chassis_drive_or_equipment_service_qualified": False,
              "prototype_only": True,
              "final_saved_canonical_geometry_binding_required": True,
              "selected_tie_hardware_or_flexible_harness_qualified": False,
              "physical_fit": False, "shared_desktop_modified": False,
              "canonical_saved_file_modified_by_this_tool": False}

    def checkpoint():
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")

    with NativeCadClient(timeout_seconds=300) as client:
        output["native_executable_sha256"] = digest(Path(client._process.args[0]))
        native = {}
        for body in moving:
            record = exports[body]
            path = Path(record["path"])
            require(digest(path) == record["sha256"], "Unchanged input STEP binding differs")
            native[body] = import_one(client, path)
            output["native_imports"].append({"source_body": body, "native_body": native[body],
                                              "STEP_sha256": record["sha256"]})
            print(f"Imported unchanged input {body}", flush=True)
        output["native_literal_cover_operations"], output["native_cover_metrics"] = [], []
        for cover in covers:
            cover["static_native_body"], static_calls, static_metrics = native_prism(
                client, "Prototype added material " + cover["id"] + " static cover",
                *cover["static_bounds_xyz_mm"])
            cover["inverse_native_body"], inverse_calls, inverse_metrics = native_prism(
                client, "Prototype added material " + cover["id"] + " inverse input lift cover",
                *cover["inverse_lift_bounds_xyz_mm"])
            output["native_literal_cover_operations"].extend(static_calls + inverse_calls)
            output["native_cover_metrics"].append({"region_id": cover["id"],
                                                     "static": static_metrics, "inverse": inverse_metrics})
        candidate, base = import_one(client, args.candidate_step), import_one(client, args.base_step)
        cuts = [(base, "candidate_minus_original_base")]
        cuts.extend((cover["static_native_body"], "residual_added_material_minus_" + cover["id"])
                    for cover in covers if cover["kind"] == "candidate_material")
        for tool, label in cuts:
            reply = checked(client, "solid_combine", {
                "target_body_id": candidate, "tool_body_ids": [tool],
                "operation": "cut", "keep_tools": True})
            geometry = geometry_record(reply, candidate)
            require(geometry is not None, "Native difference result lacks target BRep topology")
            counts = {"faces": len(geometry["faces"]), "edges": len(geometry["edges"])}
            output["native_added_cover_checks"].append({"check": label, "operation": "cut",
                                                         "keep_tools": True,
                                                         "native_topology_counts": counts})
            print(json.dumps(output["native_added_cover_checks"][-1]), flush=True)
            if all(count == 0 for count in counts.values()):
                break
        require(all(count == 0 for count in counts.values()), "Candidate adds material outside declared static cover union")
        output["actual_candidate_extra_material_contained_in_static_cover_union"] = True
        enclosures = VerifiedNativeSourceEnclosures(
            client, exports, native, args.padding_mm, output["verified_native_source_enclosures"])

        # Test the largest forward pad first, so a material interference is
        # rejected before checking more distant added regions.
        for cover in sorted(covers, key=lambda item: item["static_bounds_xyz_mm"][1][0], reverse=True):
            for side, bodies in by_side.items():
                for body in bodies:
                    record = {
                        "region_id": cover["id"], "region_kind": cover["kind"], "side": side,
                        "moving_source_body": body,
                        **clearance_basis(client, body, cover["inverse_native_body"],
                                          enclosures, args.numeric_margin_mm)}
                    output["native_exact_input_inverse_cover_pairs"].append(record)
                    if not record.get("verified_positive_clearance", False):
                        output["inspection_complete"] = False
                    checkpoint()
                    print(f"Added-region {cover['id']} inverse cover/input {body}: "
                          f"direct distance {record['native_pair']['minimum_clearance_mm']}, "
                          f"basis {record['distance_basis']}",
                          flush=True)
                    require(record.get("verified_positive_clearance", False),
                            "Added material inverse-cover/input route is not positively clear")
        require(checked(client, "cad_compare_solids")["error_count"] == 0,
                "Native helper contains body errors")
        features = checked(client, "cad_document")["features"]
        require(all(feature["status"]["state"] == "ok" for feature in features),
                "Native helper contains a feature error")
        output["native_feature_errors"] = 0
    output["saved_source_bytes_unchanged_during_inspection"] = source.read_bytes() == original
    output["native_exact_pair_count"] = len(output["native_exact_input_inverse_cover_pairs"])
    output["native_exact_pair_counts_by_region_kind"] = {
        kind: sum(record["region_kind"] == kind for record in output["native_exact_input_inverse_cover_pairs"])
        for kind in {cover["kind"] for cover in covers}}
    output["minimum_native_inverse_cover_input_clearance_mm"] = min(
        record["native_pair"]["minimum_clearance_mm"] for record in output["native_exact_input_inverse_cover_pairs"])
    output["minimum_verified_continuous_input_clearance_lower_bound_mm"] = min(
        record["verified_continuous_clearance_lower_bound_mm"] for record in output["native_exact_input_inverse_cover_pairs"])
    require(output["native_exact_pair_count"] == 28 * len(covers), "An added-region/input pair is missing")
    output["all_28_input_bodies_clear_of_every_added_region_for_continuous_lift"] = True
    output["inspection_complete"] = True
    output["owned_native_helper_closed"] = True
    checkpoint()
    print(json.dumps({"output": str(args.output), "exact_pairs": output["native_exact_pair_count"],
                      "minimum_continuous_bound_mm": output["minimum_verified_continuous_input_clearance_lower_bound_mm"]}), flush=True)


if __name__ == "__main__":
    main()
