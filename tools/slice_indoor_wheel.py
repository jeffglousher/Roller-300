"""Prepare or locally slice the native indoor wheel; never submit to a printer.

Each source STL stays in assembly coordinates. The core prints outboard down
(-90 degree X); the sleeve and retaining ring use +90 degree X. Recorded plate
centering and bed translation are manufacturing placement only. Installed
X2D presets are expanded over the existing complete X2D settings seed because
Bambu's CLI requires full settings, not its inherited resource fragments.
Outputs are confined to this study's slicing directory; existing first prints
are read-only. Every project remains HOLD pending receiving and physical tests.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import math
import os
import re
import struct
import subprocess
import time
import xml.etree.ElementTree as ET
import zipfile

from bambu_project_settings import preserve_process_overrides
from prepare_holder_projects import verify_sliced_geometry


ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "design/indoor-wheel-2026-10-17"
SEED = ROOT / "first-prints/current-holder-fit-2026-10-12/X2D-PETG-full-settings.json"
INSTALL = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Bambu Studio"
CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
ET.register_namespace("", CORE)
PARTS = {"wheel-core": ("Bambu PETG HF", 22.99, True),
         "tread": ("Bambu TPU for AMS", 38.99, False),
         "retaining-ring": ("Bambu PETG HF", 22.99, False),
         "fixed-spindle": ("Bambu PETG HF", 22.99, True),
         "inner-spacer": ("Bambu PETG HF", 22.99, False),
         "fixed-end-cap": ("Bambu PETG HF", 22.99, False),
         "bearing-retainer": ("Bambu PETG HF", 22.99, False)}
BUDGET = 160 * 1024 * 1024
NIW3_PINS = {
    "native/Roller-300-indoor-wheel-NIW3.limo": "484a05579527256cdacbbc18d866fd8a47139aa6cd1d780153a16c45b92ee909",
    "native-validation.json": "0a89d2e48b8eaf1d6e9e1c2f765dd8e93df54369e3949681c1d28762ba807845",
}
R1_PINS = {
    "native/Roller-300-indoor-wheel-NIW3-R1.limo": "ff4d7a2fc10aa59ea78c5f1571a4bbea74d851e963dc94ffe3a7f24a8df495b2",
    "native-root-relief.json": "d6414b6d7bf1992fa717e92ecfc3d900c714788c1ab0f2c524092d5acbdde306",
}
COUPONS = {
    "C01-PETG-key-seat": ("PETG", -90, "f575531c335b44cb628903a8e2ff8e3168c6071fb5ac3b6a89021ba49db40d9a"),
    "C02-TPU-key": ("TPU", 90, "c1f2d85d16689f1a45450c7b7f7acd55a48bbd0e45373860a118276b4f8253aa"),
    "C03-outboard-6805-seat": ("PETG", -90, "e655e3794de13df51591618e206769f5b3ab2df7b17314151e6e7f46a425e7dc"),
    "C04-journal-and-ties": ("PETG", 90, "80d19caf32821d79a397fbef2e4c60d8e100fd974530bf4206d858a05ae40544"),
    "C05-flange-M3-nut": ("PETG", -90, "1b300cf93f126f4699cf2d390e82e1a6d2f3c0f7549c3a4ec8890306661d36a1"),
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def revision_binding(revision):
    if not revision:
        return {"revision": "legacy-flat", "pins": {}}
    pins = {}
    expected_pins = {**NIW3_PINS, **(R1_PINS if revision == "niw3-r1" else {})}
    for name, expected in expected_pins.items():
        actual = sha(STUDY / name)
        if actual != expected:
            raise ValueError(f"Final {revision} source proof changed: {name}")
        pins[str((STUDY / name).relative_to(ROOT))] = actual
    return {"revision": revision, "pins": pins}


def expanded_profile(kind, name, sources, active=()):
    if name in active:
        raise ValueError("Cyclic installed preset inheritance")
    path = INSTALL / "resources/profiles/BBL" / kind / (name + ".json")
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    sources[str(path)] = sha(path)
    result = expanded_profile(kind, value["inherits"], sources, (*active, name)) if value.get("inherits") else {}
    for included in value.get("include", []):
        result.update(expanded_profile(kind, included, sources, (*active, name)))
    result.update({key: value for key, value in value.items()
                   if key not in {"inherits", "include", "name", "type", "from", "setting_id", "instantiation"}})
    return result


def settings_for(part):
    material, price, support = PARTS[part]
    sources = {str(SEED.relative_to(ROOT)): sha(SEED)}
    value = json.loads(SEED.read_text(encoding="utf-8"))
    supported_keys = set(value)
    preset_metadata = {}
    names = [("machine", "Bambu Lab X2D 0.4 nozzle"),
             ("process", "0.20mm Standard @BBL X2D"),
             ("filament", material + " @BBL X2D 0.4 nozzle")]
    for kind, name in names:
        expanded = expanded_profile(kind, name, sources)
        # Installed fragments include preset-catalog metadata and legacy option
        # aliases. Only project-setting keys exported by this installed slicer
        # belong in its full config; preserve the omitted names for review.
        preset_metadata[name] = sorted(set(expanded)-supported_keys)
        value.update({key: item for key, item in expanded.items() if key in supported_keys})
    overrides = {"wall_loops": "5", "enable_support": str(int(support)),
                 "support_on_build_plate_only": "1", "support_type": "normal(auto)",
                 # Five loops is a maximum: thin sleeves use walls/gap fill.
                 # Verify their actual path coverage separately. Preserve a
                 # valid 15% sparse setting; this CLI rejects 100% here.
                 "sparse_infill_density": "15%", "sparse_infill_pattern": "gyroid",
                 "brim_width": "3", "brim_type": "outer_only", "enable_prime_tower": "0"}
    value.update(overrides)
    value.update({"filament_cost": [str(price)], "filament_colour": ["#505050"],
                  "filament_settings_id": [names[2][1]], "printer_settings_id": names[0][1],
                  "print_settings_id": names[1][1], "filament_map_mode": "Manual",
                  "filament_map": ["1"], "filament_map_2": ["1"],
                  "physical_extruder_map": ["1", "0"], "master_extruder_id": "1",
                  "curr_bed_type": "Textured PEI Plate",
                  "different_settings_to_system": [";".join(overrides), "filament_cost", ""]})
    return value, sources, overrides, preset_metadata


def read_stl(path):
    data = path.read_bytes()
    count = struct.unpack_from("<I", data, 80)[0] if len(data) >= 84 else -1
    if count >= 0 and len(data) == 84 + count * 50:
        triangles = [[struct.unpack_from("<3f", data, 84 + 50*i + 12 + 12*j)
                      for j in range(3)] for i in range(count)]
    else:
        vertices = [tuple(map(float, match)) for match in re.findall(
            rb"\bvertex\s+([-+.\deE]+)\s+([-+.\deE]+)\s+([-+.\deE]+)", data)]
        if len(vertices) % 3:
            raise ValueError("Incomplete ASCII STL triangle")
        triangles = [vertices[i:i+3] for i in range(0, len(vertices), 3)]
    if not triangles or not all(math.isfinite(v) for t in triangles for p in t for v in p):
        raise ValueError("Empty or nonfinite STL")
    return triangles


def placement(source, output, title, settings, part):
    triangles = read_stl(source)
    bounds = [[min(p[a] for t in triangles for p in t), max(p[a] for t in triangles for p in t)] for a in range(3)]
    center = [(lo+hi)/2 for lo, hi in bounds]
    if part == "wheel-core":
        # The long rotor/pulley lies inboard of the outboard spoke web. Printing
        # Ymin down would suspend the large rim/web far above a small pulley.
        # X'=X, Y'=Z, Z'=-Y puts the outboard Ymax face on the bed instead.
        transform = [1, 0, 0, 0, 0, -1, 0, 1, 0,
                     128-center[0], 128-center[2], bounds[1][1]]
        pose = "OUTBOARD DOWN: -90deg X, native Ymax to Z0; long rotor rises upward"
    else:
        transform = [1, 0, 0, 0, 0, 1, 0, -1, 0,
                     128-center[0], 128+center[2], -bounds[1][0]]
        pose = ("ROOT/FEET DOWN: +90deg X, native Ymin to Z0; spindle rises from planar feet"
                if part == "fixed-spindle" else
                "+90deg X, native Ymin to Z0; separate annular part flat on bed")
    placed_bounds = [[128-(bounds[0][1]-bounds[0][0])/2, 128+(bounds[0][1]-bounds[0][0])/2],
                     [128-(bounds[2][1]-bounds[2][0])/2, 128+(bounds[2][1]-bounds[2][0])/2],
                     [0, bounds[1][1]-bounds[1][0]]]
    if any(lo < 3 or hi > 253 for lo, hi in placed_bounds[:2]) or placed_bounds[2][1] > 261:
        raise ValueError(f"Part plus 3mm brim exceeds main-nozzle bed: {placed_bounds}")
    model = ET.Element(f"{{{CORE}}}model", {"unit": "millimeter", "xml:lang": "en-US"})
    for key, text in [("Application", "BambuStudio-"+settings["version"]), ("Title", title), ("BambuStudio:3mfVersion", "1")]:
        ET.SubElement(model, f"{{{CORE}}}metadata", {"name": key}).text = text
    resources = ET.SubElement(model, f"{{{CORE}}}resources")
    obj = ET.SubElement(resources, f"{{{CORE}}}object", {"id": "1", "type": "model", "name": title})
    mesh = ET.SubElement(obj, f"{{{CORE}}}mesh")
    vertices = ET.SubElement(mesh, f"{{{CORE}}}vertices")
    faces = ET.SubElement(mesh, f"{{{CORE}}}triangles")
    indices = {}
    for triangle in triangles:
        ids = []
        for point in triangle:
            if point not in indices:
                indices[point] = len(indices)
                ET.SubElement(vertices, f"{{{CORE}}}vertex", dict(zip("xyz", map(repr, point))))
            ids.append(indices[point])
        ET.SubElement(faces, f"{{{CORE}}}triangle", dict(zip(("v1", "v2", "v3"), map(str, ids))))
    assembly = ET.SubElement(resources, f"{{{CORE}}}object", {"id": "2", "type": "model", "name": title})
    components = ET.SubElement(assembly, f"{{{CORE}}}components")
    ET.SubElement(components, f"{{{CORE}}}component", {"objectid": "1"})
    build = ET.SubElement(model, f"{{{CORE}}}build")
    ET.SubElement(build, f"{{{CORE}}}item", {"objectid": "2", "transform": " ".join(map(str, transform))})
    config = ET.Element("config")
    obj_config = ET.SubElement(config, "object", {"id": "2"})
    for key, text in [("name", title), ("extruder", "1")]:
        ET.SubElement(obj_config, "metadata", {"key": key, "value": text})
    mesh_part = ET.SubElement(obj_config, "part", {"id": "1", "subtype": "normal_part"})
    ET.SubElement(mesh_part, "metadata", {"key": "name", "value": title})
    ET.SubElement(mesh_part, "mesh_stat", {"face_count": str(len(triangles)), "edges_fixed": "0", "degenerate_facets": "0", "facets_removed": "0", "facets_reversed": "0", "backwards_edges": "0"})
    plate = ET.SubElement(config, "plate")
    for key, text in [("plater_id", "1"), ("plater_name", title), ("locked", "false"), ("filament_map_mode", "Manual"), ("filament_maps", "1")]:
        ET.SubElement(plate, "metadata", {"key": key, "value": text})
    instance = ET.SubElement(plate, "model_instance")
    for key, text in [("object_id", "2"), ("instance_id", "0"), ("identify_id", "8")]:
        ET.SubElement(instance, "metadata", {"key": key, "value": text})
    ET.SubElement(config, "assemble")
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        archive.writestr("_rels/.rels", '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        archive.writestr("3D/3dmodel.model", ET.tostring(model, encoding="utf-8", xml_declaration=True))
        archive.writestr("Metadata/model_settings.config", ET.tostring(config, encoding="utf-8", xml_declaration=True))
        archive.writestr("Metadata/project_settings.config", json.dumps(settings, indent=2)+"\n")
    return {"source": str(source.relative_to(ROOT)), "source_sha256": sha(source),
            "source_triangles": len(triangles), "source_bounds_mm": bounds,
            "print_pose": pose,
            "rotation_x_degrees": -90 if part == "wheel-core" else 90,
            "manufacturing_transform_3mf": transform, "placed_xyz_bounds_mm": placed_bounds,
            "placement_sha256": sha(output)}


def directory_bytes(path):
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())


def inspect_slice(project, folder, material, price):
    with zipfile.ZipFile(project) as archive:
        settings = json.loads(archive.read("Metadata/project_settings.config"))
        expected_profile = material + " @BBL X2D 0.4 nozzle"
        if settings.get("filament_settings_id") != [expected_profile]:
            raise ValueError("Slicer changed the requested material profile")
        if [float(v) for v in settings.get("filament_cost", [])] != [price]:
            raise ValueError("Slicer changed the declared material price")
        root = ET.fromstring(archive.read("Metadata/slice_info.config"))
        plates = root.findall("plate")
        if len(plates) != 1:
            raise ValueError("Expected one sliced plate")
        plate = plates[0]
        metadata = {x.get("key"): x.get("value") for x in plate.findall("metadata")}
        if metadata.get("outside") != "false":
            raise ValueError("Slicer did not confirm in-bed placement")
        nozzles = [dict(x.attrib) for x in plate.findall("nozzle")]
        if not nozzles or any(n.get("extruder_id") != "1" for n in nozzles):
            raise ValueError("Expected main nozzle only")
        grams, seconds = float(metadata["weight"]), float(metadata["prediction"])
        if grams <= 0 or seconds <= 0:
            raise ValueError("Missing positive slicer mass/time")
        for name in ("Metadata/plate_1.png", "Metadata/top_1.png", "Metadata/plate_no_light_1.png"):
            if name in archive.namelist():
                (folder / Path(name).name).write_bytes(archive.read(name))
        return {"sliced_project_sha256": sha(project), "estimate_grams_including_supports_brim": grams,
                "estimate_seconds": seconds, "material": material, "price_usd_per_kg": price,
                "verified_filament_profile": expected_profile,
                "material_cost_usd": round(grams*price/1000, 3), "nozzles": nozzles,
                "slice_metadata": metadata, "physical_print": False, "printer_submission": False,
                "status": "SLICED CANDIDATE; HOLD for visual review, receiving fits and physical tests"}


def summarize(output):
    """Refresh totals only when saved source/project hashes still match."""
    path = output / "slice-review.json"
    review = json.loads(path.read_text()) if path.exists() else {}
    records = {}
    folders = {}
    reuse_donor = output.name == "niw3-r1"
    for part in PARTS:
        folder = (STUDY / "slicing/niw3" if reuse_donor and part != "fixed-spindle" else output) / part
        report_path = folder / "slice-report.json"
        if not report_path.exists():
            continue
        report = json.loads(report_path.read_text())
        if not report.get("sliced"):
            continue
        if sha(ROOT / report["source"]) != report["source_sha256"]:
            raise ValueError(f"Native source changed after slicing: {part}")
        if sha(folder / (part+"-sliced.3mf")) != report["sliced_project_sha256"]:
            raise ValueError(f"Sliced project changed after validation: {part}")
        if sha(folder / (part+"-placement.3mf")) != report["placement_sha256"]:
            raise ValueError(f"Placement project changed after validation: {part}")
        binding = report.get("source_revision_binding", {})
        for name, expected in binding.get("pins", {}).items():
            if sha(ROOT / name) != expected:
                raise ValueError(f"Native revision proof changed after slicing: {name}")
        records[part] = report
        folders[part] = folder
    complete = len(records) == len(PARTS)
    review.update({"record_kind": "local_sliced_indoor_wheel_printed_kit_review",
                   "parts": {part: {"source_sha256": r["source_sha256"],
                                    "sliced_project_sha256": r["sliced_project_sha256"],
                                    "grams_including_supports_and_brim": r["estimate_grams_including_supports_brim"],
                                    "seconds": r["estimate_seconds"], "material": r["material"],
                                    "price_usd_per_kg": r["price_usd_per_kg"],
                                    "material_cost_usd": r["material_cost_usd"],
                                    "maximum_native_to_slice_coordinate_error_mm": max(x["maximum_vertex_coordinate_difference_mm"] for x in r["geometry_validation"]["normal_parts"]),
                                    "rotation_x_degrees": r["rotation_x_degrees"]}
                             for part, r in records.items()},
                   "complete_seven_part_single_wheel_printed_kit": complete,
                   "missing_parts": sorted(set(PARTS)-set(records)),
                   "total_printed_kit_mass_g": round(sum(r["estimate_grams_including_supports_brim"] for r in records.values()), 3),
                   "total_separate_plate_seconds": sum(r["estimate_seconds"] for r in records.values()),
                   "total_material_cost_usd": round(sum(r["estimate_grams_including_supports_brim"]*r["price_usd_per_kg"]/1000 for r in records.values()), 3),
                   "includes": list(records),
                   "estimates_include_supports_and_brims": True,
                   "excludes": ["bearings and all metal hardware", "retained servo/input/belt/chassis", "electricity", "failed prints", "labor"],
                   "time_scope": "Sum of separate single-part plates; combined plating has not been sliced",
                   "physical_print": False, "printer_submission": False,
                   "status": "SLICED CANDIDATE HOLD; " + ("all seven printed parts" if complete else "partial printed kit") + "; physical fits/noise/grip untested",
                   "retained_slicing_bytes": directory_bytes(output)})
    if reuse_donor:
        donor = STUDY / "slicing/niw3/slice-review.json"
        review.update({"revision": "NIW3-R1", "donor_slice_review": {"path": str(donor.relative_to(ROOT)), "sha256": sha(donor)},
                       "reused_donor_parts": sorted(set(PARTS)-{"fixed-spindle"}), "resliced_parts": ["fixed-spindle"]})
        for part, report in records.items():
            folder = folders[part]
            review["parts"][part].update({"source_revision": report["source_revision_binding"]["revision"],
                "source": {"path": report["source"], "sha256": report["source_sha256"]},
                "slice_proof": {"path": str((folder / "slice-report.json").relative_to(ROOT)), "sha256": sha(folder / "slice-report.json")},
                "placement": {"path": str((folder / (part+"-placement.3mf")).relative_to(ROOT)), "sha256": report["placement_sha256"]},
                "sliced_project": {"path": str((folder / (part+"-sliced.3mf")).relative_to(ROOT)), "sha256": report["sliced_project_sha256"]}})
    save_json(path, review)
    print(json.dumps({key: review[key] for key in ("complete_seven_part_single_wheel_printed_kit", "missing_parts", "total_printed_kit_mass_g", "total_separate_plate_seconds", "total_material_cost_usd")}), flush=True)


def coupon_gate(output, run_slice, timeout):
    """Two material plates; every coupon keeps its parent-part build direction."""
    binding = revision_binding("niw3")
    review_file = STUDY / "coupons/coupon-review.json"
    if sha(review_file) != "f8eaeeeee4c2ae2afa30aa8b8801533113c95b9cbd694dae5e3dd1924a01be6e":
        raise ValueError("Final native coupon review changed")
    for name, (_, _, expected) in COUPONS.items():
        if sha(STUDY / "coupons" / (name+".stl")) != expected:
            raise ValueError(f"Final native coupon changed: {name}")
    for group, profile_part in [("PETG", "retaining-ring"), ("TPU", "tread")]:
        folder = output / "coupons" / group
        folder.mkdir(parents=True, exist_ok=True)
        sliced = folder / "receiving-gate-sliced.3mf"
        if sliced.exists():
            raise FileExistsError(sliced)
        settings, profiles, process, omitted = settings_for(profile_part)
        sources = []
        projects = []
        for name, (material, angle, _) in COUPONS.items():
            if material != group:
                continue
            source = STUDY / "coupons" / (name+".stl")
            project = folder / (name+"-placement.3mf")
            source_record = placement(source, project, name+" HOLD", settings,
                                      "wheel-core" if angle == -90 else "inner-spacer")
            source_record["coupon"] = name
            sources.append(source_record)
            with zipfile.ZipFile(project) as archive:
                projects.append({n: archive.read(n) for n in archive.namelist()})
        model = ET.fromstring(projects[0]["3D/3dmodel.model"])
        resources = model.find(f"{{{CORE}}}resources")
        build = model.find(f"{{{CORE}}}build")
        resources.clear()
        build.clear()
        config = ET.Element("config")
        positions = [(64, 64), (192, 64), (64, 192), (192, 192)] if len(projects) > 1 else [(128, 128)]
        for i, (project, center) in enumerate(zip(projects, positions)):
            root = ET.fromstring(project["3D/3dmodel.model"])
            offset = 2*i
            for obj in root.find(f"{{{CORE}}}resources"):
                obj = copy.deepcopy(obj)
                obj.set("id", str(int(obj.get("id"))+offset))
                for component in obj.findall(f"{{{CORE}}}components/{{{CORE}}}component"):
                    component.set("objectid", str(int(component.get("objectid"))+offset))
                resources.append(obj)
            item = copy.deepcopy(root.find(f"{{{CORE}}}build/{{{CORE}}}item"))
            item.set("objectid", str(int(item.get("objectid"))+offset))
            transform = list(map(float, item.get("transform").split()))
            transform[9] += center[0]-128
            transform[10] += center[1]-128
            item.set("transform", " ".join(map(str, transform)))
            build.append(item)
            sources[i]["gate_manufacturing_transform_3mf"] = transform
            obj_config = ET.fromstring(project["Metadata/model_settings.config"]).find("object")
            obj_config.set("id", str(int(obj_config.get("id"))+offset))
            for part in obj_config.findall("part"):
                part.set("id", str(int(part.get("id"))+offset))
            config.append(obj_config)
        plate = ET.SubElement(config, "plate")
        for key, value in [("plater_id", "1"), ("plater_name", group+" receiving gate HOLD"), ("locked", "false"), ("filament_map_mode", "Manual"), ("filament_maps", "1")]:
            ET.SubElement(plate, "metadata", {"key": key, "value": value})
        for i in range(len(projects)):
            instance = ET.SubElement(plate, "model_instance")
            for key, value in [("object_id", str(2+2*i)), ("instance_id", "0"), ("identify_id", str(8+4*i))]:
                ET.SubElement(instance, "metadata", {"key": key, "value": value})
        ET.SubElement(config, "assemble")
        prepared = folder / "receiving-gate-placement.3mf"
        with zipfile.ZipFile(prepared, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for name, data in projects[0].items():
                if name == "3D/3dmodel.model":
                    data = ET.tostring(model, encoding="utf-8", xml_declaration=True)
                elif name == "Metadata/model_settings.config":
                    data = ET.tostring(config, encoding="utf-8", xml_declaration=True)
                archive.writestr(name, data)
        command = [str(INSTALL / "bambu-studio.exe"), "--debug", "2", "--arrange", "0", "--slice", "0", "--export-3mf", str(sliced), str(prepared)]
        report = {"record_kind": "native_parent_pose_receiving_coupon_gate", "sources": sources,
                  "source_revision_binding": binding, "coupon_review_sha256": sha(review_file),
                  "placement_sha256": sha(prepared), "profiles_sha256": profiles,
                  "preset_catalog_or_alias_keys_not_written_to_full_config": omitted,
                  "process_overrides": process, "command": command, "supports_disabled_for_fit_pockets": True,
                  "physical_print": False, "printer_submission": False, "sliced": False,
                  "status": "PREPARED HOLD; UNSLICED"}
        save_json(folder / "slice-report.json", report)
        if run_slice:
            with (folder / "cli.log").open("wb") as log:
                result = subprocess.run(command, cwd=folder, stdout=log, stderr=subprocess.STDOUT,
                                        timeout=timeout, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            if result.returncode or not sliced.exists():
                raise RuntimeError(f"Coupon gate slice failed: {folder}")
            report["cli_exit_code"] = result.returncode
            report["settings_validation"] = preserve_process_overrides(sliced, process)
            report["geometry_validation"] = verify_sliced_geometry(prepared, sliced)
            material, price, _ = PARTS[profile_part]
            report.update(inspect_slice(sliced, folder, material, price))
            report["sliced"] = True
            if revision_binding("niw3") != binding:
                raise ValueError("Native revision proof changed while slicing coupons")
            save_json(folder / "slice-report.json", report)
            print(json.dumps({"coupon_material": group, "grams": report["estimate_grams_including_supports_brim"], "seconds": report["estimate_seconds"]}), flush=True)
        if directory_bytes(STUDY) > BUDGET:
            raise ValueError("Coupon outputs exceed whole-study160MiB budget")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", choices=["niw3", "niw3-r1"], help="Use isolated final native/REV and slicing/REV folders")
    parser.add_argument("--part", choices=list(PARTS), action="append")
    parser.add_argument("--slice", action="store_true", help="Run local CLI sequentially after preparing projects")
    parser.add_argument("--summarize", action="store_true", help="Validate existing artifact hashes and total available printed-kit slices")
    parser.add_argument("--coupon-gate", action="store_true", help="Prepare two exact-source receiving plates for final NIW3; add --slice for local toolpaths")
    parser.add_argument("--timeout", type=int, default=1200, help="Seconds per local slice")
    args = parser.parse_args()
    output = STUDY / "slicing"
    source_dir = STUDY / "native"
    if args.revision:
        output /= args.revision
        source_dir /= args.revision
    binding = revision_binding(args.revision)
    output.mkdir(parents=True, exist_ok=True)
    if directory_bytes(STUDY) > BUDGET:
        raise ValueError("Study already exceeds 160MiB generated-output budget")
    if args.coupon_gate:
        if args.revision != "niw3" or args.part or args.summarize:
            parser.error("--coupon-gate requires --revision niw3 and no --part/--summarize")
        coupon_gate(output, args.slice, args.timeout)
        return
    if args.summarize:
        if args.slice or args.part:
            parser.error("--summarize cannot prepare or slice parts")
        summarize(output)
        return
    if args.revision == "niw3-r1" and args.part and args.part != ["fixed-spindle"]:
        parser.error("NIW3-R1 slices only fixed-spindle; six donor projects are reused")
    for part in args.part or (["fixed-spindle"] if args.revision == "niw3-r1" else PARTS):
        source = source_dir / (part+".stl")
        if not source.is_file():
            raise FileNotFoundError(source)
        folder = output / part
        folder.mkdir(exist_ok=True)
        sliced_file = folder / (part+"-sliced.3mf")
        if sliced_file.exists():
            raise FileExistsError(f"Refusing to overwrite prior slice evidence: {sliced_file}")
        settings, profiles, process, preset_metadata = settings_for(part)
        placement_file = folder / (part+"-placement.3mf")
        report = placement(source, placement_file, "Indoor wheel HOLD - "+part, settings, part)
        save_json(folder / "full-settings.json", settings)
        command = [str(INSTALL / "bambu-studio.exe"), "--debug", "2", "--arrange", "0",
                   "--slice", "0", "--export-3mf", str(sliced_file), str(placement_file)]
        report.update({"part": part, "profiles_sha256": profiles, "command": command,
                       "source_revision_binding": binding,
                       "preset_catalog_or_alias_keys_not_written_to_full_config": preset_metadata,
                       "slicer_executable_sha256": sha(INSTALL / "bambu-studio.exe"),
                       "full_settings_sha256": sha(folder / "full-settings.json"),
                       "process_overrides": process, "sliced": False,
                       "output_owner": "Roller-300 indoor-wheel study", "budget_bytes": BUDGET,
                       "release_condition": "Retain review evidence until this design is superseded and no active consumer needs it",
                       "physical_print": False, "printer_submission": False, "status": "PREPARED HOLD; UNSLICED"})
        save_json(folder / "slice-report.json", report)
        print(json.dumps({"part": part, "status": report["status"], "placement": str(placement_file)}), flush=True)
        if args.slice:
            started = time.monotonic()
            with (folder / "cli.log").open("wb") as log:
                result = subprocess.run(command, cwd=folder, stdout=log, stderr=subprocess.STDOUT,
                                        timeout=args.timeout, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            report.update({"cli_exit_code": result.returncode, "cli_wall_seconds": round(time.monotonic()-started, 3)})
            save_json(folder / "slice-report.json", report)
            if result.returncode or not sliced_file.is_file():
                raise RuntimeError(f"Local slice failed; inspect {folder / 'cli.log'}")
            report["settings_validation"] = preserve_process_overrides(sliced_file, process)
            report["geometry_validation"] = verify_sliced_geometry(placement_file, sliced_file)
            material, price, _ = PARTS[part]
            report.update(inspect_slice(sliced_file, folder, material, price))
            report["sliced"] = True
            if revision_binding(args.revision) != binding or sha(source) != report["source_sha256"]:
                raise ValueError("Source changed during local slicing; preserve this unqualified slice for review")
            save_json(folder / "slice-report.json", report)
            print(json.dumps({"part": part, "grams": report["estimate_grams_including_supports_brim"],
                              "seconds": report["estimate_seconds"], "status": report["status"]}), flush=True)
        if directory_bytes(STUDY) > BUDGET:
            raise ValueError("Study exceeds 160MiB output budget; preserve evidence and review ownership")


if __name__ == "__main__":
    main()
