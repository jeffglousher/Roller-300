"""Estimate partial chassis occupancy with the installed CAD kernel.

Loads the saved project into an owned headless application. Temporary cylinder,
cover box exist only in that process; the source is never saved. Volumes come
from exact native intersection queries, not mesh integration. A bounded overlap
calculation avoids a costly full-assembly boolean and reports an interval.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode = True
from native_cad_client import NativeCadClient


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cylinder(client):
    name = "Temporary nominal chassis interior - volume review"
    client.call("sketch_begin", {"name": name, "plane": {"type": "origin_plane", "plane": "xz"}})
    client.call("sketch_add_circle_locked", {
        "mode": "center_diameter", "anchor": {"x": 0, "y": 123},
        "edge_hint": {"x": 76, "y": 123}, "diameter_mm": 152,
    })
    client.call("sketch_finish", {})
    result = client.call("solid_extrude", {
        "sketch_name": name, "profile_indices": [0], "operation": "new_body",
        "extent": {"type": "symmetric", "distance": 210},
        "taper_angle_deg": 0, "flip": False, "target_body_ids": [],
    })
    return result


def occurrences(client):
    structure = client.call("assembly_document", {})["component_structure"]
    definitions = {x["id"]: x for x in structure["definitions"]}
    records = []
    for item in structure["occurrences"]:
        pose = item["local_pose"]
        datum = definitions[item["component_id"]]["local_coordinate_system"]
        if any(pose[k] != v or datum[k] != v for k, v in
               [("translation", [0, 0, 0]), ("rotation", [0, 0, 0, 1])]):
            raise RuntimeError("This estimate requires the current identity occurrence poses")
        for body in definitions[item["component_id"]]["body_ids"]:
            records.append({"body_id": body, "occurrence_id": item["id"], "name": item["name"]})
    return records


def overlap(client, first, second):
    result = client.call("assembly_interference_check", {
        "occurrence_ids": [first, second], "clearance_threshold_mm": 0,
    })
    if not result.get("exact"):
        raise RuntimeError("Native query did not report exact geometry")
    return result


def volume(result):
    return sum(pair["overlap_volume_mm3"] for pair in result["pairs"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tighten-overlap-bound", action="store_true",
                        help="Optionally attempt the expensive all-pairs native overlap query")
    args = parser.parse_args()
    root = args.root.resolve()
    source = root / "Roller-300.nbcad"
    before = digest(source)
    with zipfile.ZipFile(source) as archive:
        model = archive.read("model.json").decode("utf-8")
    excluded = {
        373: "Alternative one-drive fixture, not installed in full chassis",
        540: "Pi datum sheet inside conservative Pi663 allocation; avoid duplicate counting",
        825: "Retired UART packing proposal, superseded by grouped GPIO interface",
        826: "Unselected I2C connector reservation; separate planning allowance",
        827: "Unselected distributor reservation; separate planning allowance",
        828: "Unselected USB data reservation; separate planning allowance",
        829: "Unselected USB power reservation; separate planning allowance",
    }
    with NativeCadClient(timeout_seconds=180) as client:
        print(f"Owned native helper {client._process.pid}: loading saved source", flush=True)
        loaded = client.call("cad_load_project_model", {"model_json": model})
        features = loaded["document"]["features"]
        errors = loaded["scene"]["errors"]
        if errors or any(x["status"].get("state") != "ok" for x in features):
            raise RuntimeError("Source native replay has errors")
        metrics = client.call("cad_compare_solids", {})
        active = {x["id"] for x in metrics["bodies"]}
        baseline = [x for x in occurrences(client) if x["body_id"] in active]
        client.call("project_set_visibility", {
            "hidden_body_ids": [], "hidden_datum_plane_ids": [], "hidden_sketch_names": [],
        })
        print(f"Source replay: {len(features)} features, {len(active)} active bodies, no errors", flush=True)
        result = cylinder(client)
        temporary_ids = {x["id"] for x in result["scene"]["bodies"]} - active
        if len(temporary_ids) != 1:
            raise RuntimeError("Expected one temporary cylinder")
        interior_body = temporary_ids.pop()
        interior_occ = next(x["occurrence_id"] for x in occurrences(client) if x["body_id"] == interior_body)
        rows = []
        for item in baseline:
            query = overlap(client, interior_occ, item["occurrence_id"])
            rows.append({**item, "inside_nominal_cylinder_mm3": volume(query),
                         "included": item["body_id"] not in excluded,
                         "exclusion": excluded.get(item["body_id"]), "native_query": query})
            print(f"body {item['body_id']}: {volume(query)/1000:.3f} cm3", flush=True)
        chosen = sorted({x["body_id"] for x in rows if x["included"] and x["inside_nominal_cylinder_mm3"] > 1e-7})
        cover = client.call("cad_interface", {"action": "execute", "group": "solid/primitives",
            "operation": "solid_box", "arguments": {"name": "Temporary volume containment box",
            "origin": [-100, -150, 0], "size": [200, 300, 250]}})
        cover_body = cover["body_ids"][0]
        cover_occ = next(x["occurrence_id"] for x in occurrences(client) if x["body_id"] == cover_body)
        gross_query = overlap(client, interior_occ, cover_occ)
        gross = volume(gross_query)
        summed = sum(x["inside_nominal_cylinder_mm3"] for x in rows if x["included"])
        record = {
            "schema_version": 1, "record_kind": "Partial native chassis occupancy estimate",
            "checked_at_utc": datetime.now(timezone.utc).isoformat(), "revision": "S31",
            "source": "Roller-300.nbcad", "source_sha256": before,
            "application_executable": str(client._process.args[0]),
            "application_sha256": digest(Path(client._process.args[0])),
            "source_features": len(features), "source_errors": len(errors),
            "source_active_bodies": len(active),
            "nominal_region": {"diameter_mm": 152, "length_Y_mm": 210,
                "center_XZ_mm": [0, 123], "Y_bounds_mm": [-105, 105],
                "definition": "Nominal cylindrical reference region. End walls and intruding structure are subtracted natively; outer skin outside the region is not counted twice."},
            "method": "Exact native B-rep cylinder intersections. The sum is an upper bound on occupied union volume. Sum minus full-body pairwise overlaps is a conservative lower bound; full-body overlaps can extend beyond the cylinder. Bounds handle triple overlaps without assuming the sum is a union.",
            "gross_volume_mm3": gross, "summed_clipped_volume_mm3": summed,
            "partial_occupied_upper_bound_mm3": min(gross, summed),
            "partial_free_lower_bound_mm3": max(0, gross-summed),
            "partial_occupied_lower_bound_mm3": max(x["inside_nominal_cylinder_mm3"] for x in rows if x["included"]),
            "pairwise_overlap_bound_complete": False,
            "included_positive_volume_body_ids": chosen, "excluded_body_ids": excluded,
            "per_occurrence": rows, "gross_native_query": gross_query,
            "temporary_analysis_bodies_saved": False, "canonical_unchanged": False,
            "complete_cabling_included": False, "complete_populated_equipment_included": False,
            "physical_fit_qualified": False,
        }
        # Keep completed exact per-body measurements if the optional all-pairs
        # tightening query hits its deadline. No native geometry is persisted.
        record["canonical_unchanged"] = digest(source) == before
        args.output.write_text(json.dumps(record, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
        selected_occurrences = [x["occurrence_id"] for x in rows if x["included"] and x["body_id"] in chosen]
        if args.tighten_overlap_bound:
            print("Checking native pair overlaps to bound double counting", flush=True)
            try:
                client.timeout_seconds = 90
                pair_query = client.call("assembly_interference_check", {"occurrence_ids": selected_occurrences, "clearance_threshold_mm": 0})
                if not pair_query.get("exact"):
                    raise RuntimeError("Pair overlap query did not report exact geometry")
                pair_sum = volume(pair_query)
                record.update({"pairwise_overlap_bound_complete": True,
                    "full_body_pair_overlap_sum_mm3": pair_sum, "pairwise_native_query": pair_query,
                    "partial_occupied_lower_bound_mm3": max(0, summed-pair_sum)})
            except Exception as error:
                record["pairwise_bound_limitation"] = str(error).splitlines()[0][:500]
        record["partial_free_upper_bound_mm3"] = gross-record["partial_occupied_lower_bound_mm3"]
        record["partial_free_percent_bounds"] = [record["partial_free_lower_bound_mm3"]/gross*100,
            record["partial_free_upper_bound_mm3"]/gross*100]
    record["canonical_unchanged"] = digest(source) == before
    if not record["canonical_unchanged"]:
        raise RuntimeError("Canonical file changed during the review; result needs a new source binding")
    args.output.write_text(json.dumps(record, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    print(json.dumps({key: record[key] for key in ["gross_volume_mm3", "partial_occupied_lower_bound_mm3",
        "partial_occupied_upper_bound_mm3", "partial_free_lower_bound_mm3", "partial_free_upper_bound_mm3",
        "partial_free_percent_bounds", "pairwise_overlap_bound_complete", "canonical_unchanged"]}), flush=True)


if __name__ == "__main__":
    main()
