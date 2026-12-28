"""Read-only NIW3 artifact, coverage and reporting gate; no CAD replay or slicing.

An honest HOLD/finding is valid evidence. Missing coverage, changed sources and
false physical-release claims are failures. This gate cannot establish real fit.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import math
from pathlib import Path
import struct
import xml.etree.ElementTree as ET
import zipfile

from prepare_holder_projects import placed_normal_meshes, verify_sliced_geometry
from native_stl_payload import payload
from validate_indoor_wheel_matrix import validate_matrix


STUDY = Path("design/indoor-wheel-2026-10-17")
S31_SHA = "36d1d909325a91d280ef30f454e5e84f53d507e59b0661adcdc77852c77a1f36"
PARTS = {"wheel-core", "tread", "retaining-ring", "fixed-spindle",
         "inner-spacer", "fixed-end-cap", "bearing-retainer"}
COUPONS = {"C01-PETG-key-seat": ("wheel-core", "PETG", -90),
           "C02-TPU-key": ("tread", "TPU for AMS", 90),
           "C03-outboard-6805-seat": ("wheel-core", "PETG", -90),
           "C04-journal-and-ties": ("fixed-spindle", "PETG", 90),
           "C05-flange-M3-nut": ("wheel-core", "PETG", -90)}
R1_RELIEFS = ([21, 51.9, 98], [-24, 51.9, 98])
R1_RELIEF_SIZE = [3, 9.2, 50]
GEOMETRY_TABLES = ("sketches", "extrudes", "revolves", "sweeps", "lofts", "ribs",
                   "fillets", "chamfers", "holes", "datum_planes", "body_features")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(root, path):
    return json.loads((root/path).read_text(encoding="utf-8"))


def bound(root, path, expected):
    relative = Path(str(path).replace("\\", "/"))
    resolved = (root/relative).resolve()
    need(resolved.is_relative_to(root.resolve()), f"NIW3 path escapes repository: {path}")
    need(resolved.is_file() and digest(resolved) == expected, f"NIW3 source SHA differs: {path}")
    return resolved


def native_model(path):
    with zipfile.ZipFile(path) as archive:
        need(archive.testzip() is None, f"NIW3 archive CRC failed: {path.name}")
        return json.loads(archive.read("model.json"))


def near(actual, expected, label, tolerance=0.00051):
    need(isinstance(actual, (int, float)) and not isinstance(actual, bool)
         and math.isfinite(actual) and abs(actual-expected) <= tolerance,
         f"NIW3 {label} differs")


def vector(actual, expected, label):
    need(isinstance(actual, list) and len(actual) == len(expected), f"R1 {label} dimensions differ")
    for a, b in zip(actual, expected):
        near(a, b, "R1 "+label, 1e-8)


def native_subtractions(donor, candidate, cuts, *, label, added_views=2):
    """Bind a subset claim to the actual saved native rectangles/extrusions/cuts.

    This reads native history, not a reported 'subtractive' Boolean. Existing
    geometry and occurrence poses must be identical; every added feature must
    belong to one declared, axis-aligned box cutter consumed by a cut.
    """
    count = len(cuts)
    need(count > 0, f"R1 {label} has no native reliefs")
    need(candidate["format"] == donor["format"] and candidate["schema_version"] == donor["schema_version"],
         f"R1 {label} changed native model schema")
    expected_counts = {"sketches": count, "extrudes": count, "body_features": 2*count}
    extra = {}
    for key in GEOMETRY_TABLES:
        original, revised = donor.get(key, []), candidate.get(key, [])
        need(revised[:len(original)] == original, f"R1 {label} changed donor native history: {key}")
        extra[key] = revised[len(original):]
        need(len(extra[key]) == expected_counts.get(key, 0), f"R1 {label} has unbound new geometry: {key}")
    need(candidate["document"]["settings"] == donor["document"]["settings"],
         f"R1 {label} changed document geometry settings")
    old_history = donor["document"]["history"]
    history = candidate["document"]["history"]
    need({k:v for k,v in history.items() if k not in {"features","rollback_index"}} ==
         {k:v for k,v in old_history.items() if k not in {"features","rollback_index"}},
         f"R1 {label} changed history settings")
    original_features, features = old_history["features"], history["features"]
    need(features[:len(original_features)] == original_features and len(features) == len(original_features)+4*count,
         f"R1 {label} document feature prefix/count differs")
    need(old_history["rollback_index"] == len(original_features) and history["rollback_index"] == len(features),
         f"R1 {label} leaves appended native cuts rolled back")
    suffix = features[len(original_features):]
    need([f["kind"] for f in suffix] == ["sketch", "extrude", "move_copy", "combine"]*count
         and all(f["suppressed"] is False and f["status"] == {"state":"ok"} for f in suffix),
         f"R1 {label} appended native features are suppressed/failed/unexpected")
    ids = [f["id"] for f in features]
    need(len(ids) == len(set(ids)), f"R1 {label} reuses a feature identity")
    need(candidate["views"][:len(donor["views"])] == donor["views"]
         and len(candidate["views"]) == len(donor["views"])+added_views,
         f"R1 {label} changed donor named views")
    old_assembly, revised_assembly = donor["assembly"], candidate["assembly"]
    need({k:v for k,v in old_assembly.items() if k != "component_structure"} ==
         {k:v for k,v in revised_assembly.items() if k != "component_structure"},
         f"R1 {label} changed donor assembly state")
    for key in ("definitions", "occurrences"):
        need(old_assembly["component_structure"][key] == revised_assembly["component_structure"][key],
             f"R1 {label} changed source occurrence geometry/poses")
    original_bodies = set()
    def body_ids(value):
        if isinstance(value, dict):
            for key, item in value.items():
                if key in {"body_id","target_body_id"} and isinstance(item, int):
                    original_bodies.add(item)
                elif key in {"body_ids","new_body_ids","result_body_ids","target_body_ids","tool_body_ids"}:
                    original_bodies.update(item)
                else:
                    body_ids(item)
        elif isinstance(value, list):
            for item in value:
                body_ids(item)
    for key in GEOMETRY_TABLES:
        body_ids(donor.get(key, []))
    used_tools = set()
    for i, cut in enumerate(cuts):
        tool, target = cut["tool_body_id"], cut["target_body_id"]
        need(isinstance(tool, int) and not isinstance(tool, bool) and tool > 0
             and tool not in used_tools and tool not in original_bodies,
             f"R1 {label} cutter identity differs")
        used_tools.add(tool)
        origin, size = cut["origin_mm"], cut["size_mm"]
        need(len(origin) == len(size) == 3 and all(v > 0 for v in size), f"R1 {label} cutter extents differ")
        sketch, extrusion = extra["sketches"][i], extra["extrudes"][i]
        move, combine = extra["body_features"][2*i:2*i+2]
        expected_ids = [sketch["feature_id"], extrusion["feature_id"], move["feature_id"], combine["feature_id"]]
        need([f["id"] for f in suffix[4*i:4*i+4]] == expected_ids,
             f"R1 {label} native feature references differ")
        need(sketch["plane"] == {"type":"origin_plane", "plane":"xy"}
             and sketch["basis"] == {"origin":[0,0,0], "u":[1,0,0], "v":[0,1,0], "normal":[0,0,1]},
             f"R1 {label} cutter sketch frame differs")
        points = [[0,0], [size[0],0], [size[0],size[1]], [0,size[1]]]
        entities = [[j+1, {"type":"point", "position":dict(zip("xy", p))}] for j,p in enumerate(points)]
        entities += [[j+5, {"type":"line", "start":j+1, "end":(j+1)%4+1}] for j in range(4)]
        snapshot = sketch["snapshot"]
        need(snapshot["entities"] == entities and snapshot["reference_edges"] == []
             and snapshot["offset_sides"] == {} and snapshot["generated_points"] == [1,2,3,4],
             f"R1 {label} cutter rectangle geometry differs")
        expected_constraints = [[1,{"type":"horizontal","entity":5}], [2,{"type":"horizontal","entity":7}],
          [3,{"type":"vertical","entity":6}], [4,{"type":"vertical","entity":8}],
          [5,{"type":"distance","from":1,"to":2,"value":size[0]}],
          [6,{"type":"distance","from":1,"to":4,"value":size[1]}], [7,{"type":"fix","entity":1}]]
        need(snapshot["constraints"] == expected_constraints and snapshot["fix_targets"] == {"7":[0,0]}
             and snapshot["dim_params"] == {"5":1,"6":2}
             and snapshot["dim_modes"] == {"5":"driving","6":"driving"}
             and snapshot["params"]["params"] == [
                 {"id":1,"name":"d1","kind":"length","expression":None,"value":size[0]},
                 {"id":2,"name":"d2","kind":"length","expression":None,"value":size[1]}],
             f"R1 {label} cutter driving dimensions differ")
        profiles = sketch["profile_identities"]
        need(profiles["next"] == 1 and len(profiles["records"]) == 1
             and profiles["records"][0]["id"] == 0
             and profiles["records"][0]["key"] == [[[ {"entity":j}],1] for j in range(5,9)]
             and profiles["records"][0]["shape"] == [[round(v*1e6) for v in p] for p in points],
             f"R1 {label} cutter profile differs")
        expected_extrusion = {"source_face":None,"source_face_key":None,"source_face_signature":None,
            "source_face_basis":None,"sketch_name":sketch["name"],"profile_indices":[0],"operation":"new_body",
            "extent":{"type":"distance","distance":size[2]},"taper_angle_deg":0,"flip":False,
            "target_body_ids":[],"to_face_basis":None,"new_body_ids":[tool]}
        need({k:v for k,v in extrusion.items() if k not in {"feature_id","name"}} == expected_extrusion,
             f"R1 {label} cutter extrusion differs")
        need({k:v for k,v in move.items() if k not in {"feature_id","name"}} == {
            "type":"move_copy","body_ids":[tool],"translation":dict(zip("xyz",origin)),
            "rotation":[0,0,0,1],"pivot":{"x":0,"y":0,"z":123},"copy":False,"result_body_ids":[tool]},
             f"R1 {label} cutter placement differs")
        need({k:v for k,v in combine.items() if k not in {"feature_id","name"}} == {
            "type":"combine","target_body_id":target,"tool_body_ids":[tool],"operation":"cut","keep_tools":False},
             f"R1 {label} requires an exact subtractive Boolean")


def validate_root_relief(root, donor_proof, coupons):
    record = load(root, STUDY/"native-root-relief.json")
    need(record["revision"] == "NIW3-R1" and record["native_error_count"] == 0
         and record["physical_fit_or_sound_qualified"] is False and record["canonical_saved_file_unchanged"] is True,
         "R1 standalone native/physical status differs")
    for key in ("authoring_tool", "donor_project", "donor_validation", "project"):
        bound(root, record[key], record[key+"_sha256"])
    need(Path(record["donor_project"]) == Path(donor_proof["project"])
         and record["donor_project_sha256"] == donor_proof["project_sha256"]
         and Path(record["donor_validation"]) == STUDY/"native-validation.json"
         and record["parts"] == donor_proof["parts"]
         and record["candidate_frame_body_id"] == donor_proof["candidate_frame_body_id"],
         "R1 standalone donor/source parts differ")
    spindle = donor_proof["parts"]["fixed-spindle"]
    need(len(record["cuts"]) == 2, "R1 standalone must contain two symmetric root flats")
    for cut, origin in zip(record["cuts"], R1_RELIEFS):
        need(cut["target_body_id"] == spindle, "R1 relief changes an undeclared part")
        vector(cut["origin_mm"], origin, "root flat origin")
        vector(cut["size_mm"], R1_RELIEF_SIZE, "root flat size")
    donor = native_model(root/record["donor_project"])
    candidate = native_model(root/record["project"])
    native_subtractions(donor, candidate, record["cuts"], label="standalone")
    need(record["preserved_donor_named_views"] == len(donor["views"]), "R1 standalone view count differs")
    before = {r["id"]:r for r in record["native_body_metrics_before"]}
    after = {r["id"]:r for r in record["native_body_metrics_after"]}
    need(before == {r["id"]:r for r in donor_proof["native_body_metrics"]}
         and set(before) == set(after) and len(before) == len(record["parts"])+1,
         "R1 standalone active-body scope differs")
    need(all(after[b] == row for b,row in before.items() if b != spindle), "R1 changed an unrelated body metric")
    for kind in ("stl", "step"):
        export = record["exports"][kind]
        need(Path(export["path"]) == STUDY/"native/niw3-r1"/("fixed-spindle."+kind), "R1 stator export path differs")
        path = bound(root, export["path"], export["sha256"])
        need(path.stat().st_size == export["bytes"], "R1 stator export size differs")
    # The sole changed source coupon is C04. Its native crop is disjoint in Y;
    # every other coupon's parent is unchanged by the checked target-only cuts.
    journal = next(c for c in coupons["coupons"] if c["id"] == "C04-journal-and-ties")
    need(journal["source_body_id"] == spindle and journal["y_range"] == [124,134]
         and all(c["origin_mm"][1]+c["size_mm"][1] < journal["y_range"][0] for c in record["cuts"]),
         "R1 root relief reaches the retained journal coupon")
    return record


def slice_metadata(project, material, price):
    """Read facts from the saved sliced project, independent of review JSON."""
    with zipfile.ZipFile(project) as archive:
        need(archive.testzip() is None, f"NIW3 sliced project CRC failed: {project.name}")
        settings = json.loads(archive.read("Metadata/project_settings.config"))
        need(settings.get("printer_settings_id") == "Bambu Lab X2D 0.4 nozzle"
             and settings.get("filament_settings_id") == [material+" @BBL X2D 0.4 nozzle"]
             and [float(v) for v in settings.get("filament_cost", [])] == [price]
             and float(settings["layer_height"]) == 0.2,
             "NIW3 saved slicer profile/price differs")
        plates = ET.fromstring(archive.read("Metadata/slice_info.config")).findall("plate")
        need(len(plates) == 1, "NIW3 expected one sliced plate")
        metadata = {v.get("key"): v.get("value") for v in plates[0].findall("metadata")}
        nozzles = plates[0].findall("nozzle")
        need(metadata.get("outside") == "false" and nozzles
             and all(n.get("extruder_id") == "1" and float(n.get("nozzle_diameter")) == 0.4 for n in nozzles),
             "NIW3 saved plate is out of bed or uses another nozzle")
        return float(metadata["weight"]), float(metadata["prediction"])


def source_to_placement(root, record, placed, *, matrix_key="manufacturing_transform_3mf"):
    source = bound(root, record["source"], record["source_sha256"])
    matrix = record[matrix_key]
    rotation = record["rotation_x_degrees"]
    expected = [1, 0, 0, 0, 0, -1, 0, 1, 0] if rotation == -90 else [1, 0, 0, 0, 0, 1, 0, -1, 0]
    need(rotation in {-90, 90} and len(matrix) == 12 and matrix[:9] == expected
         and all(isinstance(v, (int, float)) and math.isfinite(v) for v in matrix),
         "NIW3 manufacturing pose differs")
    mesh = payload(source.read_bytes())
    need(mesh["triangle_count"] == len(placed), "NIW3 STL/placement triangle count differs")
    for values, triangle in zip(struct.iter_unpack("<9f", mesh["vertex_bytes"]), placed):
        for vertex, actual in enumerate(triangle):
            point = values[3*vertex:3*vertex+3]
            for axis in range(3):
                transformed = sum(point[j]*matrix[3*j+axis] for j in range(3))+matrix[9+axis]
                near(actual[axis], transformed, "STL to saved manufacturing geometry", 0.0001)


def validate_kit(root, review, *, variant="niw3"):
    need(variant in {"niw3","niw3-r1"}, "NIW3 unknown printed-kit revision")
    need(review.get("complete_seven_part_single_wheel_printed_kit") is True
         and review.get("missing_parts") == [] and set(review["parts"]) == PARTS,
         "NIW3 slice total does not cover all seven printed parts")
    mass = seconds = cost = 0
    for name, row in review["parts"].items():
        source_revision = "niw3-r1" if variant == "niw3-r1" and name == "fixed-spindle" else "niw3"
        folder = STUDY/"slicing"/source_revision/name
        proof = load(root, folder/"slice-report.json")
        source = STUDY/"native"/source_revision/(name+".stl")
        need(Path(proof["source"].replace("\\", "/")) == source,
             f"NIW3 slice uses a historical export: {name}")
        bound(root, source, proof["source_sha256"])
        need(row["source_sha256"] == proof["source_sha256"], f"NIW3 summary source differs: {name}")
        placement = bound(root, folder/(name+"-placement.3mf"), proof["placement_sha256"])
        project = bound(root, folder/(name+"-sliced.3mf"), proof["sliced_project_sha256"])
        try:
            verify_sliced_geometry(placement, project)
        except AssertionError as error:
            raise ValueError(f"NIW3 saved slice geometry differs: {name}: {error}") from error
        placed = placed_normal_meshes(placement)
        need(len(placed) == 1, "NIW3 single-part placement contains extra normal parts")
        source_to_placement(root, proof, placed[0])
        need(row["sliced_project_sha256"] == proof["sliced_project_sha256"], f"NIW3 summary project differs: {name}")
        need(proof["sliced"] is True and proof["cli_exit_code"] == 0
             and proof["geometry_validation"]["passed"] is True,
             f"NIW3 slice/geometry proof failed: {name}")
        need(proof["physical_print"] is False and proof["printer_submission"] is False,
             f"NIW3 unsupported physical claim: {name}")
        price = 38.99 if name == "tread" else 22.99
        material = "Bambu TPU for AMS" if name == "tread" else "Bambu PETG HF"
        grams, prediction = slice_metadata(project, material, price)
        near(proof["estimate_grams_including_supports_brim"], grams, name+" saved3MF mass")
        near(proof["estimate_seconds"], prediction, name+" saved3MF time")
        pins = proof["source_revision_binding"]["pins"]
        expected_pins = {STUDY/"native/Roller-300-indoor-wheel-NIW3.limo", STUDY/"native-validation.json"}
        if source_revision == "niw3-r1":
            expected_pins |= {STUDY/"native/Roller-300-indoor-wheel-NIW3-R1.limo", STUDY/"native-root-relief.json"}
        need({Path(p.replace("\\", "/")) for p in pins} == expected_pins,
             f"NIW3 source revision pin scope differs: {name}")
        for path, expected_sha in pins.items():
            bound(root, path, expected_sha)
        near(row["price_usd_per_kg"], price, name+" material price")
        for key, proof_key in (("grams_including_supports_and_brim", "estimate_grams_including_supports_brim"),
                               ("seconds", "estimate_seconds")):
            near(row[key], proof[proof_key], name+" "+key)
            need(row[key] > 0, f"NIW3 nonpositive slice estimate: {name}")
        mass += row["grams_including_supports_and_brim"]
        seconds += row["seconds"]
        amount = row["grams_including_supports_and_brim"]*price/1000
        cost += amount
        near(row["material_cost_usd"], amount, name+" material cost")
        near(proof["rotation_x_degrees"], -90 if name == "wheel-core" else 90,
             name+" print rotation")
    near(review["total_printed_kit_mass_g"], mass, "complete printed mass")
    near(review["total_separate_plate_seconds"], seconds, "complete printed time")
    near(review["total_material_cost_usd"], cost, "complete printed cost")
    need(review["physical_print"] is False and review["printer_submission"] is False,
         "NIW3 summary falsely claims printing")


def validate_r1_kit(root, relief):
    review = load(root, STUDY/"slicing/niw3-r1/slice-review.json")
    donor_path = STUDY/"slicing/niw3/slice-review.json"
    donor_binding = review["donor_slice_review"]
    need(Path(donor_binding["path"].replace("\\","/")) == donor_path, "R1 printed-kit donor path differs")
    bound(root, donor_binding["path"], donor_binding["sha256"])
    donor = load(root, donor_path)
    need(review["revision"] == "NIW3-R1" and review["reused_donor_parts"] == sorted(PARTS-{"fixed-spindle"})
         and review["resliced_parts"] == ["fixed-spindle"], "R1 printed-kit revision/reuse scope differs")
    need(set(review["parts"]) == PARTS, "R1 printed kit does not contain all seven parts")
    extra_keys = {"source_revision","source","slice_proof","placement","sliced_project"}
    for name,row in review["parts"].items():
        revision = "niw3-r1" if name == "fixed-spindle" else "niw3"
        folder = STUDY/"slicing"/revision/name
        need(row["source_revision"] == revision, "R1 printed part revision differs: "+name)
        if name != "fixed-spindle":
            need({k:v for k,v in row.items() if k not in extra_keys} == donor["parts"][name],
                 "R1 changed a reused donor slice: "+name)
        references = {"source":STUDY/"native"/revision/(name+".stl"),
                      "slice_proof":folder/"slice-report.json", "placement":folder/(name+"-placement.3mf"),
                      "sliced_project":folder/(name+"-sliced.3mf")}
        for key, expected in references.items():
            reference = row[key]
            need(Path(reference["path"].replace("\\","/")) == expected,
                 "R1 printed-part reference scope differs: "+name+" "+key)
            bound(root, reference["path"], reference["sha256"])
        need(row["source"]["sha256"] == row["source_sha256"]
             and row["sliced_project"]["sha256"] == row["sliced_project_sha256"],
             "R1 printed-part reference hash differs: "+name)
        if name == "fixed-spindle":
            need(row["source_sha256"] == relief["exports"]["stl"]["sha256"],
                 "R1 stator slice is not bound to the relieved native export")
    validate_kit(root, review, variant="niw3-r1")
    return review


def validate_r1_source_linkage(root, relief, full_r1):
    binding = full_r1["inputs"]["standalone_R1_relief"]
    need(Path(binding["path"].replace("\\","/")) == STUDY/"native-root-relief.json",
         "R1 full chassis uses another standalone relief")
    bound(root, binding["path"], binding["sha256"])
    eq = full_r1["standalone_R1_equivalence"]
    need(eq["source_relief_record"] == "standalone_R1_relief"
         and eq["source_R1_project"] == {"path":relief["project"], "sha256":relief["project_sha256"]}
         and eq["source_part_ids"] == relief["parts"] and eq["source_stator_body_id"] == relief["parts"]["fixed-spindle"]
         and eq["left_module_body_id"] == 881 and eq["right_module_body_id"] == 882
         and eq["other_eight_parts_axially_disjoint"] is True and eq["same_printed_stator_on_both_sides"] is True,
         "R1 standalone/full-module equivalence differs")
    metrics = {r["id"]:r for r in relief["native_body_metrics_before"]}
    for name, body in relief["parts"].items():
        if name != "fixed-spindle":
            need(metrics[body]["bbox_min"][1] > 61.1+0.2, "R1 relief may alter a reused part")
    protection = full_r1["leg_and_critical_interface_preservation"]
    need(protection["leg_abs_X_max_mm"] == 21 and protection["foot_Z_max_mm"] == 98
         and protection["journal_head_abs_X_max_mm"] == 13.75
         and protection["positive_volume_leg_loss"] is False and protection["strength_qualified"] is False,
         "R1 interface preservation/strength scope differs")
    construction = protection["native_construction_bindings"]
    need(construction["source_project"] == {"path":relief["donor_project"],"sha256":relief["donor_project_sha256"]}
         and construction["native_box_parameters_and_translations_verified"] is True
         and construction["regularized_cut_interiors_disjoint_from_leg_interiors"] is True,
         "R1 leg/foot source binding differs")
    model = native_model(root/relief["donor_project"])
    expected = {"negative leg":([-21,52,59],[6,9,55],"NIW2 fixed support leg -1"),
                "positive leg":([15,52,59],[6,9,55],"NIW2 fixed support leg 1"),
                "negative foot":([-25,52,48],[12,11,13],"NIW2 fixed support foot -1"),
                "positive foot":([13,52,48],[12,11,13],"NIW2 fixed support foot 1")}
    boxes = construction["leg_boxes"]+construction["foot_boxes"]
    need(len(boxes) == 4 and {b["name"] for b in boxes} == set(expected), "R1 leg/foot coverage differs")
    for box in boxes:
        origin, size, name = expected[box["name"]]
        vector(box["bbox_min_mm"], origin, "source support box origin")
        vector(box["bbox_max_mm"], [a+b for a,b in zip(origin,size)], "source support box end")
        sketch = next(s for s in model["sketches"] if s["name"] == name)
        extrusion = next(e for e in model["extrudes"] if e["feature_id"] == box["extrude_feature_id"])
        move = next(f for f in model["body_features"] if f["feature_id"] == box["move_feature_id"])
        need(sketch["feature_id"] == box["sketch_feature_id"] and sketch["plane"] == {"type":"origin_plane","plane":"xy"}
             and sketch["basis"] == {"origin":[0,0,0],"u":[1,0,0],"v":[0,1,0],"normal":[0,0,1]},
             "R1 support box native sketch differs")
        points = [e[1]["position"] for e in sketch["snapshot"]["entities"] if e[1]["type"] == "point"]
        need(points == [dict(zip("xy",p)) for p in [[0,0],[size[0],0],size[:2],[0,size[1]]]]
             and extrusion["sketch_name"] == name and extrusion["profile_indices"] == [0]
             and extrusion["operation"] == "new_body" and extrusion["extent"] == {"type":"distance","distance":size[2]}
             and extrusion["flip"] is False and extrusion["taper_angle_deg"] == 0
             and extrusion["new_body_ids"] == [box["native_body_id"]], "R1 support box native extrusion differs")
        need(move["type"] == "move_copy" and move["copy"] is False and move["body_ids"] == [box["native_body_id"]]
             and move["result_body_ids"] == [box["native_body_id"]] and move["translation"] == dict(zip("xyz",origin))
             and move["rotation"] == [0,0,0,1], "R1 support box native placement differs")


def validate_belt_localization(root, relief):
    from validate_indoor_wheel_matrix import native_pair, spatial_pair, model_occurrences, saved_occurrence, body_metrics
    record = load(root, STUDY/"native-belt-localization-R1.json")
    need(record["revision"] == "NIW3-R1" and record["run_complete"] is True and record["native_error_count"] == 0
         and record["physical_belt_mesh_qualified"] is False, "R1 belt localization status differs")
    near(record["donor_positive_right_difference_overlap_volume_mm3"], 0.07749205425796182,
         "retained positive right-belt difference", 1e-10)
    need(hashlib.sha256(record["authoring_program"].encode()).hexdigest() == record["authoring_program_sha256"],
         "R1 belt witness authoring program differs")
    for row in record["inputs"].values():
        bound(root,row["path"],row["sha256"])
    need(record["inputs"]["source_project"] == {"path":relief["project"],"sha256":relief["project_sha256"]}
         and Path(record["inputs"]["source_relief"]["path"]) == STUDY/"native-root-relief.json"
         and record["source_part_ids"] == relief["parts"], "R1 belt source parts differ")
    witness_binding = record["witness_setup_project"]
    witness_path = bound(root,witness_binding["path"],witness_binding["sha256"])
    need(witness_path.stat().st_size == witness_binding["bytes"]
         and witness_binding["source_project_sha256"] == relief["project_sha256"], "R1 belt witness source differs")
    source, witness = native_model(root/relief["project"]), native_model(witness_path)
    extras = {}
    for key in GEOMETRY_TABLES:
        need(witness[key][:len(source[key])] == source[key], "R1 belt witness changed source geometry: "+key)
        extras[key] = witness[key][len(source[key]):]
        need(len(extras[key]) == {"sketches":2,"extrudes":2,"body_features":17}.get(key,0),
             "R1 belt witness has unbound geometry: "+key)
    old_history = source["document"]["history"]["features"]
    history = witness["document"]["history"]["features"]
    need(history[:len(old_history)] == old_history and len(history) == len(old_history)+21
         and witness["document"]["history"]["rollback_index"] == len(history)
         and all(f["suppressed"] is False and f["status"] == {"state":"ok"} for f in history)
         and witness["views"] == source["views"] and witness["document"]["settings"] == source["document"]["settings"],
         "R1 belt witness native replay/history/views differ")
    suffix = history[len(old_history):]
    expected_kinds = ["move_copy"]*9+["import_step","move_copy","sketch","extrude","move_copy","combine",
                                     "import_step","move_copy","sketch","extrude","move_copy","combine"]
    typed_ids = {f["feature_id"]:f["type"] for f in extras["body_features"]}
    typed_ids.update({f["feature_id"]:"sketch" for f in extras["sketches"]})
    typed_ids.update({f["feature_id"]:"extrude" for f in extras["extrudes"]})
    need(len(typed_ids) == 21 and {f["id"] for f in suffix} == set(typed_ids)
         and [f["kind"] for f in suffix] == expected_kinds
         and all(f["kind"] == typed_ids[f["id"]] for f in suffix), "R1 belt native feature schedule differs")
    for key in ("definitions","occurrences"):
        original = source["assembly"]["component_structure"][key]
        need(witness["assembly"]["component_structure"][key][:len(original)] == original,
             "R1 belt witness changed source occurrence poses")
    features = extras["body_features"]
    claimed = set()
    def one(predicate,label):
        found = [f for f in features if predicate(f)]
        need(len(found) == 1, "R1 belt native "+label+" missing/ambiguous")
        claimed.add(found[0]["feature_id"])
        return found[0]
    def copy_native(first,second,rotation):
        f = one(lambda f:f["type"] == "move_copy" and f.get("copy") is True and f.get("result_body_ids") == [second],"copy")
        need(f["body_ids"] == [first] and f["rotation"] == rotation and f["translation"] == {"x":0,"y":0,"z":0}
             and f["pivot"] == {"x":0,"y":0,"z":123}, "R1 belt native copy pose differs")
    def native_import(body,input_name):
        f = one(lambda f:f["type"] == "import_step" and f.get("body_id") == body,"STEP import")
        need(hashlib.sha256(base64.b64decode(f["data_base64"],validate=True)).hexdigest() == record["inputs"][input_name]["sha256"],
             "R1 belt witness imported different source STEP")
    def ring_native(body,outer,inner,y0,y1):
        e = next(e for e in extras["extrudes"] if e["new_body_ids"] == [body])
        s = next(s for s in extras["sketches"] if s["name"] == e["sketch_name"])
        snap = s["snapshot"]
        entities = [[1,{"type":"circle","center":{"x":0,"y":123},"radius":outer}],
                    [2,{"type":"point","position":{"x":0,"y":123}}]]
        if inner:
            entities.append([3,{"type":"circle","center":{"x":0,"y":123},"radius":inner}])
        need(s["plane"] == {"type":"origin_plane","plane":"xz"}
             and s["basis"] == {"origin":[0,0,0],"u":[1,0,0],"v":[0,0,1],"normal":[0,-1,0]}
             and snap["entities"] == entities and snap["reference_edges"] == [] and snap["offset_sides"] == {}
             and [p["value"] for p in snap["params"]["params"]] == [2*outer]+([2*inner] if inner else [])
             and all(p["expression"] is None for p in snap["params"]["params"]), "R1 belt native annulus/cylinder sketch differs")
        need(e["operation"] == "new_body" and e["profile_indices"] == [0] and e["extent"]["type"] == "symmetric"
             and e["flip"] is False and e["taper_angle_deg"] == 0 and e["target_body_ids"] == [], "R1 belt cylinder extrusion differs")
        near(e["extent"]["distance"],y1-y0,"belt cylinder length",1e-8)
        move = one(lambda f:f["type"] == "move_copy" and f.get("copy") is False and f.get("body_ids") == [body],"cylinder move")
        need(move["rotation"] == [0,0,0,1] and move["translation"] == {"x":0,"y":(y0+y1)/2,"z":0}
             and move["pivot"] == {"x":0,"y":0,"z":123} and move["result_body_ids"] == [body], "R1 belt cylinder placement differs")
    def cut_native(target,tool,ids):
        f = one(lambda f:f["type"] == "combine" and f.get("target_body_id") == target,"cut")
        need(f["feature_id"] in ids and len(ids) == 1 and f["tool_body_ids"] == [tool]
             and f["operation"] == "cut" and f["keep_tools"] is True, "R1 belt native cut differs")
    copies = record["native_part_copy_map"]
    need(len(copies) == 9 and {c["part_name"] for c in copies} == set(relief["parts"])
         and len({c["right_body_id"] for c in copies}) == 9, "R1 belt copied-part coverage differs")
    right = {}
    for row in copies:
        name = row["part_name"]
        need(row["source_body_id"] == relief["parts"][name] and row["rotation_xyzw"] == [0,0,1,0]
             and row["translation_xyz_mm"] == [0,0,0] and row["pivot_xyz_mm"] == [0,0,123], "R1 belt part map differs")
        right[name] = row["right_body_id"]
        copy_native(row["source_body_id"],row["right_body_id"],[0,0,1,0])
    core = record["core_outside_tooth_envelope"]
    need(core["source_core_body_id"] == right["wheel-core"] and core["inner_radius_mm"] == 21
         and core["outer_radius_mm"] == 25 and core["axis"] == "Y" and core["axis_center_XZ_mm"] == [0,123]
         and core["Y_interval_mm"] == [-77.1,-67.9] and core["operation"] == "cut" and core["keep_tools"] is True,
         "R1 belt excluded tooth envelope differs")
    copy_native(right["wheel-core"],core["target_core_copy_body_id"],[0,0,0,1])
    ring_native(core["envelope_body_id"],25,21,-77.1,-67.9)
    cut_native(core["target_core_copy_body_id"],core["envelope_body_id"],core["cut_feature_ids"])
    belt = record["imported_belt_body_metrics"]["id"]
    native_import(belt,"native_right_belt28_STEP")
    containment = record["original_48T_native_radial_containment"]
    original = containment["imported_original_pulley_body_id"]
    native_import(original,"native_S31_left_pulley_STEP")
    need(hashlib.sha256(base64.b64decode(source["body_features"][0]["data_base64"],validate=True)).hexdigest()
         == record["inputs"]["native_S31_left_pulley_STEP"]["sha256"],
         "R1 radial containment uses another original tooth profile")
    turn = one(lambda f:f["type"] == "move_copy" and f.get("copy") is False and f.get("body_ids") == [original],"pulley turn")
    need(turn["rotation"] == [0,0,1,0] and turn["translation"] == {"x":0,"y":0,"z":0}
         and turn["pivot"] == {"x":0,"y":0,"z":123}, "R1 belt original pulley pose differs")
    need(containment["radius_upper_bound_mm"] == 25 and containment["Y_interval_mm"] == [-80,-64]
         and containment["operation"] == "cut" and containment["keep_tools"] is True,
         "R1 original pulley containment scope differs")
    ring_native(containment["filled_cylinder_body_id"],25,0,-80,-64)
    cut_native(original,containment["filled_cylinder_body_id"],containment["cut_feature_ids"])
    need(containment["raw_native_topology"] == {"body_id":original,"faces":[],"edges":[]}
         and containment["native_topology_counts"] == {"faces":0,"edges":0}
         and record["original_48T_within_radius25"] is True, "R1 native original-pulley containment is not literally empty")
    need(claimed == {f["feature_id"] for f in features}, "R1 belt witness has an unclaimed native operation")
    saved = model_occurrences(witness)
    source_metrics = {r["id"]:r for r in record["source_native_part_metrics"]}
    need(source_metrics == {r["id"]:r for r in relief["native_body_metrics_after"] if r["id"] in relief["parts"].values()},
         "R1 belt source metrics differ")
    metrics = body_metrics([record["imported_belt_body_metrics"]],"R1 imported actual belt")
    for name,body in right.items():
        b = source_metrics[relief["parts"][name]]
        metrics[body] = {"bbox_min":[-b["bbox_max"][0],-b["bbox_max"][1],b["bbox_min"][2]],
                         "bbox_max":[-b["bbox_min"][0],-b["bbox_min"][1],b["bbox_max"][2]]}
    metrics[core["target_core_copy_body_id"]] = metrics[right["wheel-core"]]
    queries = record["noncore_exact_pairs"]
    need(len(queries) == record["noncore_exact_query_count"] == 8
         and {q["part_name"] for q in queries} == set(right)-{"wheel-core"}, "R1 belt native query coverage differs")
    pairs = []
    for row in queries:
        need(row["source_part_body_id"] == relief["parts"][row["part_name"]]
             and row["right_part_body_id"] == right[row["part_name"]], "R1 belt query component differs")
        pairs.append((right[row["part_name"]],row["native_query"]))
    pairs.append((core["target_core_copy_body_id"],core["native_query"]))
    for body,query in pairs:
        occurrences = {b:{"occurrence_id":saved_occurrence(saved,b,"R1 belt query")} for b in (body,belt)}
        need(query["exact"] is True and query["stationary"]["body_id"] == belt
             and query["stationary"]["occurrence_id"] == occurrences[belt]["occurrence_id"], "R1 belt exact query identity differs")
        pair = query["pair"]
        native_pair(pair,body,belt,occurrences,"R1 belt")
        spatial_pair(pair,metrics,"R1 belt")
        need(pair["interfering"] is False and pair["overlap_volume_mm3"] == 0
             and pair["minimum_clearance_mm"] >= .01, "R1 belt obstruction remains outside tooth envelope")
    need(record["core_outside_tooth_envelope_clear"] is True, "R1 belt localized-clear summary differs")
    return {"localized_native_pairs":9,"physical_belt_mesh":"HOLD"}


def validate_coupon_plates(root, coupons):
    summary = load(root, STUDY/"slicing/niw3/coupons/coupon-slice-review.json")
    native_coupons = {coupon["id"]: coupon["STL"] for coupon in coupons["coupons"]}
    need(set(summary["plates"]) == {"PETG", "TPU"}, "NIW3 receiving plates missing")
    grams_total = time_total = cost_total = 0
    for material, row in summary["plates"].items():
        folder = STUDY/"slicing/niw3/coupons"/material
        proof = load(root, folder/"slice-report.json")
        wanted = {name for name, (_, mat, _) in COUPONS.items()
                  if (mat == "PETG") == (material == "PETG")}
        need(len(proof["sources"]) == len(wanted)
             and {r["coupon"] for r in proof["sources"]} == wanted
             and len(row["source_coupons"]) == len(wanted) and set(row["source_coupons"]) == wanted,
             "NIW3 receiving plate source coverage differs")
        bound(root, STUDY/"coupons/coupon-review.json", row["source_review_sha256"])
        bound(root, STUDY/"coupons/coupon-review.json", proof["coupon_review_sha256"])
        placement = bound(root, folder/"receiving-gate-placement.3mf", proof["placement_sha256"])
        project = bound(root, folder/"receiving-gate-sliced.3mf", row["project_sha256"])
        need(row["project_sha256"] == proof["sliced_project_sha256"], "NIW3 receiving project differs")
        try:
            verify_sliced_geometry(placement, project)
        except AssertionError as error:
            raise ValueError("NIW3 receiving slice geometry differs: "+str(error)) from error
        meshes = placed_normal_meshes(placement)
        need(len(meshes) == len(wanted), "NIW3 receiving placement part count differs")
        for source, mesh in zip(proof["sources"], meshes):
            native_source = native_coupons[source["coupon"]]
            need(Path(source["source"].replace("\\", "/")) == Path(native_source["path"])
                 and source["source_sha256"] == native_source["sha256"],
                 "NIW3 sliced coupon does not match its native coupon record")
            need(source["rotation_x_degrees"] == COUPONS[source["coupon"]][2], "NIW3 coupon pose differs")
            source_to_placement(root, source, mesh, matrix_key="gate_manufacturing_transform_3mf")
        price = 22.99 if material == "PETG" else 38.99
        grams, seconds = slice_metadata(project, "Bambu PETG HF" if material == "PETG" else "Bambu TPU for AMS", price)
        near(row["grams"], grams, "coupon saved mass")
        near(row["seconds"], seconds, "coupon saved time")
        near(row["cost_usd"], grams*price/1000, "coupon cost")
        need(proof["physical_print"] is False and proof["printer_submission"] is False,
             "NIW3 coupon physical status differs")
        grams_total += grams
        time_total += seconds
        cost_total += grams*price/1000
    near(summary["total_grams"], grams_total, "coupon total mass")
    near(summary["total_separate_plate_seconds"], time_total, "coupon total time")
    near(summary["total_material_cost_usd"], cost_total, "coupon total cost")


def validate_hardware(root, module_sha):
    review = load(root, STUDY/"hardware-cost-review.json")
    need(review["currency"] == "USD" and review["scope"]["vehicle_sides"] == 2,
         "NIW3 hardware currency/scope differs")
    basis = review["new_module_quantity_basis"]
    need(basis["project_sha256"] == module_sha and basis["per_side"] == {
        "M3x90_DIN912_ties": 3, "M3x16_button_head_bearing_cap_screws": 3,
        "M3x8_button_head_tread_flange_screws": 6, "M3_plain_nuts": 12,
        "M4x16_frame_foot_screws": 2, "M4_plain_frame_foot_nuts": 2},
        "NIW3 hardware source/quantities differ")
    offers = {offer["id"]: offer for offer in review["offers"]}
    expected = {"VXB_6805": 4, "BELMETRIC_M3X16": 6, "BELMETRIC_M3X8": 12,
                "BOLTDEPOT_M3_DIN934": 24, "SC_M4X16": 4, "SC_M4_NUT": 4}
    rows = [r for r in review["new_hardware"] if "allocated_usd" in r]
    need(len(rows) == 6 and {r["offer_id"]: r["vehicle_qty"] for r in rows} == expected,
         "NIW3 priced hardware coverage differs")
    known = 0
    for row in rows:
        offer = offers[row["offer_id"]]
        amount = row["vehicle_qty"]*offer["pack_price_usd"]/offer["pack_qty"]
        near(row["allocated_usd"], amount, "hardware allocated piece cost", 1e-8)
        known += amount
    removed = sum(r["allocated_removed_usd"] for r in review["removed_installed_hardware"]
                  if r.get("allocated_removed_usd") is not None)
    arithmetic = review["arithmetic"]
    near(arithmetic["known_new_hardware_allocated_excluding_M3x90_usd"], known, "known hardware subtotal", 1e-8)
    near(arithmetic["allocated_priced_headroom_after_all_known_replacements_excluding_M3x90_usd"],
         removed-known, "priced hardware headroom", 1e-8)
    ties = [r for r in review["new_hardware"] if r.get("length_mm") == 90]
    need(len(ties) == 1 and ties[0]["vehicle_qty"] == 6 and ties[0]["price_usd"] is None
         and arithmetic["final_installed_net_delta_usd"] is None
         and arithmetic["final_purchase_net_delta_usd"] is None
         and review["validation"]["full_net_final_claim_permitted"] is False
         and review["scope"]["purchases_made_by_this_review"] is False,
         "NIW3 unresolved price/purchase status differs")


def validate_captures(root, relief, full_r1):
    captures = load(root, STUDY/"native-captures.json")
    expected_names = {"NIW3-wheel-native.png", "NIW3-inboard-native.png", "NIW3-service-native.png",
                      "NIW3-chassis-native.png", "NIW3-chassis-open-native.png",
                      "NIW3-R1-wheel-native.png", "NIW3-R1-root-native.png", "NIW3-R1-chassis-native.png"}
    images = captures["images"]
    need(len(images) == 8 and {Path(i["path"].replace("\\","/")).name for i in images} == expected_names,
         "NIW3/R1 native capture coverage differs")
    new_sources = {"NIW3-R1-wheel-native.png":(relief["project"], relief["project_sha256"]),
                   "NIW3-R1-root-native.png":(relief["project"], relief["project_sha256"]),
                   "NIW3-R1-chassis-native.png":(full_r1["native_chassis_candidate"]["path"],
                                                full_r1["native_chassis_candidate"]["sha256"])}
    new_views = {"NIW3-R1-wheel-native.png":{"09 NIW3-R1 quiet indoor wheel assembly"},
                 "NIW3-R1-root-native.png":{"08 NIW3-R1 symmetric root relief"},
                 "NIW3-R1-chassis-native.png":set(full_r1["native_chassis_candidate"]["added_named_view_names"])}
    for capture in images:
        name = Path(capture["path"].replace("\\","/")).name
        need(Path(capture["path"].replace("\\","/")) == STUDY/name, "NIW3/R1 capture path differs")
        bound(root, capture["path"], capture["sha256"])
        source = bound(root, capture["source_project"], capture["source_project_sha256"])
        need(capture["visually_inspected"] is True, "NIW3/R1 capture inspection is missing")
        if name in new_sources:
            path, sha = new_sources[name]
            need(Path(capture["source_project"].replace("\\","/")) == Path(path.replace("\\","/"))
                 and capture["source_project_sha256"] == sha, "R1 capture uses stale donor geometry")
            need(capture["named_view"] in new_views[name], "R1 capture uses a stale donor view")
        need(capture["named_view"] in {v["name"] for v in native_model(source)["views"]},
             "NIW3/R1 capture names a missing source view")


def validate(root):
    root = Path(root).resolve()
    baseline = native_model(bound(root, "Roller-300.nbcad", S31_SHA))
    requirements = load(root, STUDY/"requirements.json")
    physical = requirements["physical_release"]
    need(len(physical["gates"]) == 7 and {g["id"] for g in physical["gates"]} == {
         "NIW-FIT-01", "NIW-FIT-02", "NIW-FIT-03", "NIW-FIT-04", "NIW-QUIET-01", "NIW-QUIET-02", "NIW-GRIP-01"}
         and physical["status"] == "HOLD" and physical["quiet_behavior_verified"] is False
         and all(physical[key] is False for key in ("physical_print_performed", "received_hardware_fit_performed",
                  "unpowered_rolling_test_performed", "powered_test_performed"))
         and all(g["status"] == "open" for g in physical["gates"]),
         "NIW3 physical acceptance changed without measured evidence")
    need(requirements["revision"] == "NIW3-R1"
         and requirements["output_ownership"]["maximum_bytes"] == 160*1024*1024,
         "R1 requirements revision/output budget differs")
    proof = load(root, STUDY/"native-validation.json")
    need(proof["revision"] == "NIW3" and proof["native_error_count"] == 0
         and proof["physical_fit_or_sound_qualified"] is False, "NIW3 native/physical status differs")
    module = bound(root, proof["project"], proof["project_sha256"])
    native_model(module)
    initial = load(root, STUDY/"native-authoring.json")
    refinement = load(root, STUDY/"native-refinement.json")
    need(initial["source_sha256"] == S31_SHA and initial["native_errors"] == 0,
         "NIW3 authoring baseline differs")
    bound(root, STUDY/"authoring/design-indoor-wheel-niw1.py", initial["authoring_tool_sha256"])
    bound(root, STUDY/"native/Roller-300-indoor-wheel-NIW1.limo", initial["native_project_sha256"])
    bound(root, STUDY/"native/Roller-300-indoor-wheel-NIW2.limo", proof["predecessor_project_sha256"])
    bound(root, refinement["refinement_tool"], refinement["refinement_tool_sha256"])
    bound(root, proof["finalization_tool"], proof["finalization_tool_sha256"])
    expected = {frozenset((a, b)) for i, a in enumerate(proof["parts"].values())
                for b in list(proof["parts"].values())[i+1:]+[proof["candidate_frame_body_id"]]}
    pairs = proof["exact_pairs"]
    need(len(pairs) == 45 and len(expected) == 45
         and {frozenset((r["pair"]["body_a"], r["pair"]["body_b"])) for r in pairs} == expected,
         "NIW3 internal/frame pair coverage differs")
    need(all(r["exact"] is True and r["pair"]["interfering"] is False
             and r["pair"]["overlap_volume_mm3"] == 0 for r in pairs)
         and proof["overlap_count"] == 0, "NIW3 internal/frame overlap found")
    envelope = proof["finished_wheel_envelope_mm"]
    near(envelope["span_including_0p1mm_outward_play_each"], 299.8, "nominal width")
    errata = load(root, STUDY/"metadata-errata.json")
    bound(root, errata["source"], errata["source_sha256"])
    need(proof["fasteners"]["tread_flange"]["seat_y"] == 148.2
         and proof["flange_M3x8_head_seat_y_mm"] == 148
         and errata["corrections"][0]["correct_value"] == 148,
         "NIW3 fastener metadata erratum is missing or stale")
    validate_kit(root, load(root, STUDY/"slicing/niw3/slice-review.json"))
    coupons = load(root, STUDY/"coupons/coupon-review.json")
    need(len(coupons["coupons"]) == 5 and {c["id"] for c in coupons["coupons"]} == set(COUPONS)
         and coupons["native_feature_errors"] == 0
         and coupons["physical_print_or_fit_performed"] is False, "NIW3 coupon scope/status differs")
    for key in ("source_project", "source_validation", "authoring_tool"):
        bound(root, coupons[key], coupons[key+"_sha256"])
    bound(root, coupons["native_project"]["path"], coupons["native_project"]["sha256"])
    for coupon in coupons["coupons"]:
        parent, material, _ = COUPONS[coupon["id"]]
        need(coupon["part"] == parent and coupon["material"] == material
             and coupon["source_body_id"] == proof["parts"][parent], "NIW3 coupon parent differs")
        bound(root, coupon["STL"]["path"], coupon["STL"]["sha256"])
        need(coupon["native_closed_solid_check"]["manifold_solid_brep_count"] == 1
             and all(coupon["STL"]["closed_oriented_edge_check"][key] == 0
                     for key in ("zero_area_facets", "boundary_edges", "nonmanifold_edges", "nonopposed_shared_edges")),
             "NIW3 coupon closure evidence differs")
    validate_coupon_plates(root, coupons)
    validate_hardware(root, proof["project_sha256"])
    integration = load(root, STUDY/"chassis-integration.json")
    need(integration["run_complete"] is True, "NIW3 full-chassis screen is incomplete")
    for row in integration["inputs"].values():
        bound(root, row["path"], row["sha256"])
    candidate = integration["native_chassis_candidate"]
    candidate_model = native_model(bound(root, candidate["path"], candidate["sha256"]))
    need(candidate_model["views"][:40] == baseline["views"] and len(candidate_model["views"]) == 42,
         "NIW3 candidate changed a canonical named view")
    matrix = validate_matrix(root, integration)
    need(matrix["nominal_pairs"]+matrix["opposite_module_pairs"] == 81
         and matrix["direct_native_pairs"] == 79 and matrix["conservative_cover_certificates"] == 2
         and matrix["input_travel_pairs"] == 56 and matrix["unqualified_input_pairs"] == 2
         and {(r["module_side"],r["input_body_id"]) for r in integration["input_travel_unqualified_pairs"]}
             == {("left",377),("right",381)},
         "NIW3 donor coverage/findings changed instead of being retained")
    need(integration["physical_fit_qualified"] is False and integration["silent_behavior_qualified"] is False
         and integration["canonical_saved_file_unchanged"] is True,
         "NIW3 full-chassis physical/source status differs")
    relief = validate_root_relief(root, proof, coupons)
    final_kit = validate_r1_kit(root, relief)
    full_r1 = load(root, STUDY/"chassis-integration-R1.json")
    from validate_indoor_wheel_matrix import validate_r1_transfer
    r1_matrix = validate_r1_transfer(root, full_r1)
    validate_r1_source_linkage(root, relief, full_r1)
    belt = validate_belt_localization(root, relief)
    validate_captures(root, relief, full_r1)
    total = sum(p.stat().st_size for p in (root/STUDY).rglob("*") if p.is_file())
    need(total <= requirements["output_ownership"]["maximum_bytes"], "NIW3 study exceeds its output budget")
    return {"revision":"NIW3-R1", "internal_pairs": 45, "external_pairs": matrix["nominal_pairs"]+matrix["opposite_module_pairs"],
            "input_travel_pairs": matrix["input_travel_pairs"], "printed_parts": 7,
            "coupons": 5, "final_printed_kit_mass_g":final_kit["total_printed_kit_mass_g"],
            "R1_transfer":r1_matrix, "belt_localization":belt, "retained_bytes": total, "physical_release": "HOLD"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        result = validate(args.root)
    except (ValueError, KeyError, OSError, zipfile.BadZipFile) as error:
        print("FAIL NIW3 evidence: "+str(error))
        return 1
    print("PASS NIW3 evidence: "+json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
