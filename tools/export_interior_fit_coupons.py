"""Export exact native local fit coupons without changing the canonical model.

An owned installed-CAD helper replays the explicitly bound saved project and
exports current source solids. New owned helpers intersect those source BReps
with literal crop boxes, verify closed solids and native export containment,
then place all six coupons on one portable, unsliced X2D 3MF plate. This is a
small receiving/printability gate, not a complete holder or hardware release.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode = True
from native_cad_client import DEFAULT_EXECUTABLE, NativeCadClient, find_base64
from native_stl_payload import payload
from validate_added_material_drive_sweep import native_prism, empty_native_counts
from validate_frame_adjustment import import_one
from validate_service_access import checked, require
from validate_current_native_exports import closed_step, verify_3mf


COUPONS = (
    {"id": "C01", "name": "Pi retained nut cell", "source_body": 505,
     "stem": "C01-Pi-retained-nut-cell", "low": [-8.5, -58.5, 149.9],
     "high": [5, -48.5, 159], "rotation": [0, 0, 0, 1], "bed_min_xy": [20, 20],
     "targets": ["DIN934 M2.5 nut insertion/removal", "0.6 mm arm and keeper survival",
                 "D2.9 screw channel", "short post crown unsupported roof"]},
    {"id": "C02", "name": "Pixracer adaptable retained nut cell", "source_body": 505,
     "stem": "C02-Pixracer-adaptive-nut-cell", "low": [-16.25, 16.75, 149.9],
     "high": [-2.75, 26.75, 158.5], "rotation": [0, 0, 0, 1], "bed_min_xy": [45, 20],
     "targets": ["DIN934 M2.5 nut insertion/removal", "0.6 mm arm and keeper survival",
                 "D3 adaptive screw channel", "deliberate 30/30.5 mm pattern nut centering"]},
    {"id": "C03", "name": "Cassette rotated end tie mouth", "source_body": 505,
     "stem": "C03-cassette-end-tie-mouth", "low": [1.8, 57.2, 149.9],
     "high": [13.2, 62.8, 153.1], "rotation": [0, 0, 0, 1], "bed_min_xy": [70, 20],
     "targets": ["A04 8x3.5 mm mouth", "tie threading and head seating",
                 "3 mm floor and 0.95 mm edge rails"]},
    {"id": "C04", "name": "Fixed power loom keeper mouth", "source_body": 32,
     "stem": "C04-fixed-power-loom-mouth", "low": [-66.1, 42, 94.7],
     "high": [-57.9, 57.1, 99.1], "rotation": [0, 0, 0, 1], "bed_min_xy": [95, 20],
     "targets": ["B01 3.5x8 mm mouth", "tie threading and head seating",
                 "keeper root and 4.2 mm depth"]},
    {"id": "C05", "name": "Fixed guard nut tab", "source_body": 32,
     "stem": "C05-fixed-guard-nut-tab", "low": [-22.2, 62.8, 151.5],
     "high": [-4.8, 71.2, 156.2], "rotation": [0, 0, 0, 1], "bed_min_xy": [20, 45],
     "targets": ["L67 AF6 M3 nut cavity", "2.8 mm nut channel roof and 0.7 mm floor",
                 "C06 mating tab and M3x10 screw trial"]},
    {"id": "C06", "name": "Guard head seat and keeper lip", "source_body": 558,
     "stem": "C06-guard-head-seat-keeper", "low": [-22.2, 62.8, 151.5],
     "high": [-4.8, 71.2, 164], "rotation": [1, 0, 0, 0], "bed_min_xy": [50, 45],
     "targets": ["D6.2 head seat", "0.6 mm removable-guard nut keeper lip",
                 "TOP DOWN orientation matching saved guard layout", "C05 mating tab"]},
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def native_bytes(client, operation, arguments):
    return find_base64(checked(client, operation, arguments))[1]


def new_neutral_occurrence(client, body):
    structure = checked(client, "assembly_document")["component_structure"]
    definitions = {row["id"]: row for row in structure["definitions"]}
    matches = [row for row in structure["occurrences"]
               if body in definitions[row["component_id"]]["body_ids"]]
    require(len(matches) == 1, "Coupon has no unique native print occurrence")
    occurrence = matches[0]
    neutral = {"translation": [0,0,0], "rotation": [0,0,0,1]}
    require(occurrence["local_pose"] == neutral
            and definitions[occurrence["component_id"]]["local_coordinate_system"] == neutral,
            "Newly imported coupon is not at its neutral source datum")
    return occurrence["id"]


def native_box_crop(client, source_step, spec):
    body = import_one(client, source_step)
    crop, calls, _ = native_prism(client, spec["stem"] + " crop", spec["low"], spec["high"])
    arguments = {"target_body_id": body, "tool_body_ids": [crop],
                 "operation": "intersect", "keep_tools": False}
    checked(client, "solid_combine", arguments)
    calls.append({"tool": "solid_combine", "arguments": arguments})
    compare = checked(client, "cad_compare_solids")
    require(compare["error_count"] == 0, "Native crop contains errors")
    metrics = next(row for row in compare["bodies"] if row["id"] == body)
    require(metrics["bbox_min"] is not None and metrics["bbox_max"] is not None,
            "Native crop is empty")
    return body, metrics, calls


def verify_exported_crop(client, source_step, exported_step, spec):
    witness, _, _ = native_box_crop(client, source_step, spec)
    exported = import_one(client, exported_step)
    reply = checked(client, "solid_combine", {"target_body_id": witness,
        "tool_body_ids": [exported], "operation": "cut", "keep_tools": True})
    missing = empty_native_counts(reply, witness)
    # The reverse direction checks zero added material independently against an
    # uncropped source. The exported solid already lies within the crop box by
    # construction; its native bounding box is checked by the caller.
    source = import_one(client, source_step)
    reply = checked(client, "solid_combine", {"target_body_id": exported,
        "tool_body_ids": [source], "operation": "cut", "keep_tools": True})
    added = empty_native_counts(reply, exported)
    require(checked(client, "cad_compare_solids")["error_count"] == 0,
            "Native exported-crop verification contains errors")
    return {"source_intersect_crop_minus_exported_counts": missing,
            "exported_minus_current_source_counts": added,
            "exported_has_no_missing_or_added_material_in_crop": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--revision", required=True)
    parser.add_argument("--expected-source-sha256", required=True)
    parser.add_argument("--expected-features", type=int, required=True)
    parser.add_argument("--output-directory", type=Path,
                        default=Path("first-prints/interior-fit-gate-2026-10-12"))
    parser.add_argument("--timeout-seconds", type=float, default=180)
    args = parser.parse_args()
    root = args.root.resolve()
    output = (root / args.output_directory).resolve()
    require(output.is_relative_to(root / "first-prints"), "Coupon outputs escape first-prints")
    source = root / "Roller-300.nbcad"
    original = source.read_bytes()
    require(digest(original) == args.expected_source_sha256, "Canonical binding changed")
    with zipfile.ZipFile(io.BytesIO(original)) as archive:
        require(archive.testzip() is None, "Canonical native ZIP CRC failed")
        manifest = json.loads(archive.read("manifest.json"))
        raw = archive.read(manifest["model"]).decode("utf-8")
    saved = json.loads(raw)
    require(len(saved["document"]["history"]["features"]) == args.expected_features,
            "Saved feature count differs")
    registry = json.loads((root / "design/interior-refit-2026-10-10/native-exports.json").read_text())
    print_bed = registry[5]["arguments"]["print_bed"]
    output.mkdir(parents=True, exist_ok=True)
    native_sources = output / "native-source"
    native_sources.mkdir(exist_ok=True)
    source_steps, source_records, coupon_records = {}, [], []
    with NativeCadClient(DEFAULT_EXECUTABLE, timeout_seconds=args.timeout_seconds) as client:
        loaded = checked(client, "cad_load_project_model", {"model_json": raw})
        require(len(loaded["document"]["features"]) == args.expected_features
                and all(row["status"]["state"] == "ok" for row in loaded["document"]["features"]),
                "Current native replay failed")
        compare = checked(client, "cad_compare_solids")
        require(compare["error_count"] == 0, "Current native scene has errors")
        for body in sorted({spec["source_body"] for spec in COUPONS}):
            data = native_bytes(client, "solid_export_step", {"body_ids": [body]})
            closed = closed_step(data, body)
            path = native_sources / f"S29-body-{body}.step"
            path.write_bytes(data)
            source_steps[body] = path
            source_records.append({"source_body": body, "path": path.relative_to(root).as_posix(),
                                   "sha256": digest(data), **closed})
            print(json.dumps({"native_source_exported": body, "bytes": len(data)}), flush=True)
    for spec in COUPONS:
        with NativeCadClient(DEFAULT_EXECUTABLE, timeout_seconds=args.timeout_seconds) as client:
            body, metrics, calls = native_box_crop(client, source_steps[spec["source_body"]], spec)
            low, high = metrics["bbox_min"], metrics["bbox_max"]
            require(all(a - 1e-7 <= b <= c + 1e-7 for a,b,c in zip(spec["low"],low,spec["high"]))
                    and all(a - 1e-7 <= b <= c + 1e-7 for a,b,c in zip(spec["low"],high,spec["high"])),
                    "Native coupon escaped its declared crop")
            step = native_bytes(client, "solid_export_step", {"body_ids": [body]})
            closed = closed_step(step, body)
            step_path = output / (spec["stem"] + ".step")
            step_path.write_bytes(step)
            stl = native_bytes(client, "solid_export_stl", {"body_ids": [body], "scope": "definition",
                              "linear_deflection": 0.05, "angular_deflection": 0.15})
            stl_path = output / (spec["stem"] + ".stl")
            stl_path.write_bytes(stl)
            mesh = payload(stl)
            record = {"id": spec["id"], "name": spec["name"], "source_body": spec["source_body"],
                      "source_STEP_sha256": digest(source_steps[spec["source_body"]].read_bytes()),
                      "crop_bounds_world_xyz_mm": [spec["low"],spec["high"]],
                      "native_literal_crop_operations": calls, "native_crop_body_id": body,
                      "native_metrics": metrics, "native_closed_solid": closed,
                      "STEP": {"path": step_path.relative_to(root).as_posix(), "sha256": digest(step)},
                      "STL": {"path": stl_path.relative_to(root).as_posix(), "sha256": digest(stl),
                              "triangle_count": mesh["triangle_count"],
                              "ordered_float32_vertex_payload_sha256": digest(mesh["vertex_bytes"])},
                      "fit_targets": spec["targets"], "physical_fit_qualified": False}
        with NativeCadClient(DEFAULT_EXECUTABLE, timeout_seconds=args.timeout_seconds) as client:
            record["native_export_geometry_proof"] = verify_exported_crop(
                client, source_steps[spec["source_body"]], step_path, spec)
        coupon_records.append(record)
        print(json.dumps({"coupon_exported_and_verified": spec["id"], "triangles": mesh["triangle_count"],
                          "native_size_mm": [b-a for a,b in zip(low,high)]}), flush=True)
    with NativeCadClient(DEFAULT_EXECUTABLE, timeout_seconds=args.timeout_seconds) as client:
        ids = []
        for spec,record in zip(COUPONS, coupon_records):
            body = import_one(client, root / record["STEP"]["path"])
            metrics = next(row for row in checked(client,"cad_compare_solids")["bodies"] if row["id"] == body)
            low,high = metrics["bbox_min"],metrics["bbox_max"]
            rotated_low = [low[0],-high[1],-high[2]] if spec["rotation"] == [1,0,0,0] else low
            translation = [spec["bed_min_xy"][0]-rotated_low[0],
                           spec["bed_min_xy"][1]-rotated_low[1], -rotated_low[2]]
            occurrence = new_neutral_occurrence(client, body)
            pose = {"translation": translation, "rotation": spec["rotation"]}
            changed = checked(client,"assembly_set_occurrence_pose",{"occurrence_id":occurrence,"local_pose":pose})
            require(next(row for row in changed["component_structure"]["occurrences"] if row["id"] == occurrence)["local_pose"] == pose,
                    "Native print placement differs")
            record["print_placement"] = {"native_body":body,"native_occurrence":occurrence, **pose}
            ids.append(body)
        plate = native_bytes(client,"solid_export_3mf",{"body_ids":ids,"scope":"assembly",
                    "slicer_target":"standard","print_bed":print_bed,
                    "linear_deflection":0.05,"angular_deflection":0.15})
        verify_3mf(plate)
        plate_path = output / "Roller-300-interior-fit-gate-unsliced.3mf"
        plate_path.write_bytes(plate)
        require(checked(client,"cad_compare_solids")["error_count"] == 0, "Native print scene contains errors")
    require(source.read_bytes() == original, "Canonical changed during isolated coupon generation")
    result = {"schema_version":1,"revision":args.revision,"source":"Roller-300.nbcad",
              "source_sha256":args.expected_source_sha256,"source_features":args.expected_features,
              "source_feature_errors":0,"source_named_views":len(saved["views"]),
              "created_at_utc":datetime.now(timezone.utc).isoformat(),
              "native_executable_sha256":digest(DEFAULT_EXECUTABLE.read_bytes()),
              "source_solids":source_records,"coupons":coupon_records,
              "native_plate":{"path":plate_path.relative_to(root).as_posix(),"sha256":digest(plate),
                              "zip_crc_verified":True,"print_bed":print_bed},
              "status":"NATIVE EXACT-CROP FIT GATE; UNSLICED; PHYSICAL FIT OPEN",
              "canonical_saved_file_unchanged":True,"shared_desktop_modified":False,
              "supports_or_toolpaths_qualified":False,"physical_print":False,
              "full_holder_geometry_or_service_release":False,
              "scope":"Local current native interfaces only. Crop boundaries shorten surrounding structure and do not qualify full-holder strength, supports, installed access, complete board patterns or physical fit. C05/C06 are mating fixed-frame/guard crops; C06 is top-down matching guard print orientation. C01/C02/C03 are floor-down matching P08. C04/C05 floor-down are local trials, not a full-frame orientation qualification."}
    (output/"native-coupon-validation.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"plate":str(plate_path),"coupons":len(coupon_records),"canonical_unchanged":True}),flush=True)


if __name__ == "__main__":
    main()
