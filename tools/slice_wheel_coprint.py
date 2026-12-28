"""Bounded local two-material manufacturing experiment; never submit a print.

The native STL meshes stay unchanged and share one rigid manufacturing pose.
This measures co-print process cost; the original loose fit does not establish
bonding or a functional print-in-place interface.
"""
from pathlib import Path
import argparse
import collections
import hashlib
import json
import math
import re
import subprocess
import time
import xml.etree.ElementTree as ET
import zipfile

import slice_indoor_wheel as donor
from prepare_holder_projects import verify_sliced_geometry

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT/"design/indoor-wheel-2026-10-18"
OUTPUT = STUDY/"slicing"
OWNER_BUDGET = 42*1024*1024
STUDY_BUDGET = 64*1024*1024
CORE = donor.CORE
MATERIALS = [("wheel-core", "Bambu PETG HF", 22.99), ("tread", "Bambu TPU for AMS", 38.99)]
SOURCES = {part: ROOT/"design/indoor-wheel-2026-10-17/native/niw3"/(part+".stl") for part, _, _ in MATERIALS}


def validate_multimaterial_config(value):
    count, nozzles = len(value["filament_settings_id"]), len(value["nozzle_diameter"])
    if len(value["filament_self_index"]) != len(value["filament_extruder_variant"]):
        raise ValueError("Each extruder variant needs its matching material self index")
    variants = len(value["filament_extruder_variant"])
    expected_self = [i for i in range(1, count+1) for _ in range(variants//count)]
    if variants % count or [int(i) for i in value["filament_self_index"]] != expected_self:
        raise ValueError("Extruder variant blocks must retain their own material self indices")
    if len(value["flush_volumes_matrix"]) != count*count*nozzles:
        raise ValueError("A complete material-square purge matrix is required per physical nozzle")
    if any(len(value[k]) != nozzles for k in ("flush_multiplier", "flush_multiplier_fast")):
        raise ValueError("Purge multiplier count must equal physical nozzle count")
    for n in range(nozzles):
        matrix = value["flush_volumes_matrix"][n*count*count:(n+1)*count*count]
        if any(float(matrix[i*count+j]) <= 0 for i in range(count) for j in range(count) if i != j):
            raise ValueError("Positive material transition purge assumptions are mandatory")


def save(path, value):
    content = json.dumps(value, indent=2)+"\n"
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return
    temporary = path.with_name(path.name+".writing")
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(path)


def budget():
    for folder, limit in ((OUTPUT, OWNER_BUDGET), (STUDY, STUDY_BUDGET)):
        size = donor.directory_bytes(folder) if folder.exists() else 0
        if size > limit:
            raise ValueError(f"Retain evidence; {folder} exceeds {limit} bytes: {size}")


def settings(tower_xy):
    base, sources, overrides, omitted = donor.settings_for("wheel-core")
    supported = set(base)
    profiles = []
    for _, material, _ in MATERIALS:
        profiles.append(donor.expanded_profile("filament", material+" @BBL X2D 0.4 nozzle", sources))
    for key in set(profiles[0])|set(profiles[1]):
        if key not in supported:
            continue
        values = [p.get(key, base.get(key)) for p in profiles]
        if all(isinstance(v, list) for v in values):
            base[key] = values[0]+values[1]
    # Reinstate the installed multi-material process defaults; the donor's
    # separate-material plates deliberately disabled its prime tower.
    process = donor.expanded_profile("process", "0.20mm Standard @BBL X2D", sources)
    for key, value in process.items():
        if key in supported and ("tower" in key or key.startswith("wipe_tower")):
            base[key] = value
    matrix = base["flush_volumes_matrix"]
    side = math.isqrt(len(matrix))
    if side*side != len(matrix) or side < 2:
        raise ValueError("Seed has no two-material flush matrix")
    one_nozzle_matrix = [matrix[i*side+j] for i in range(2) for j in range(2)]
    # X2D serializes a complete material-square matrix PER PHYSICAL NOZZLE,
    # even when both materials route only through MAIN. Print.cpp and
    # get_flush_volumes_matrix split the flat vector by nozzle_diameter.size().
    base["flush_volumes_matrix"] = one_nozzle_matrix*len(base["nozzle_diameter"])
    base["flush_volumes_vector"] = base["flush_volumes_vector"][:4]
    # The installed GCode.cpp derives matrix head count from multiplier size.
    # Keep one explicit multiplier per physical nozzle as its writer does.
    for key in ("flush_multiplier", "flush_multiplier_fast"):
        base[key] = [base[key][0]]*len(base["nozzle_diameter"])
    base.update({"filament_settings_id": [m+" @BBL X2D 0.4 nozzle" for _, m, _ in MATERIALS],
                 # X2D profiles carry six extruder variants per material. The
                 # loader requires a matching one-based material index for
                 # every variant, rather than the donor's six singleton ones.
                 "filament_self_index": [str(i) for i, p in enumerate(profiles, 1)
                                         for _ in p["filament_extruder_variant"]],
                 "filament_ids": [p["filament_id"] for p in profiles],
                 "inherits_group": ["", "", "", ""],
                 "filament_cost": [str(p) for _, _, p in MATERIALS],
                 "filament_colour": ["#505050", "#20B5AA"],
                 "filament_map_mode": "Manual", "filament_map": ["1", "1"],
                 "filament_map_2": ["1", "1"], "filament_nozzle_map": ["1", "1"],
                 "physical_extruder_map": ["1", "0"], "master_extruder_id": "1",
                 "wipe_tower_x": [str(tower_xy[0])], "wipe_tower_y": [str(tower_xy[1])]})
    overrides["enable_prime_tower"] = process["enable_prime_tower"]
    base["different_settings_to_system"] = [";".join(overrides), "filament_cost", "filament_cost", ""]
    validate_multimaterial_config(base)
    return base, sources, overrides, omitted


def write_mesh(resources, identifier, title, triangles):
    obj = ET.SubElement(resources, f"{{{CORE}}}object", {"id": str(identifier), "type": "model", "name": title})
    mesh = ET.SubElement(obj, f"{{{CORE}}}mesh")
    vertices, faces = ET.SubElement(mesh, f"{{{CORE}}}vertices"), ET.SubElement(mesh, f"{{{CORE}}}triangles")
    indices = {}
    for triangle in triangles:
        ids = []
        for point in triangle:
            if point not in indices:
                indices[point] = len(indices)
                ET.SubElement(vertices, f"{{{CORE}}}vertex", dict(zip("xyz", map(repr, point))))
            ids.append(indices[point])
        ET.SubElement(faces, f"{{{CORE}}}triangle", dict(zip(("v1", "v2", "v3"), map(str, ids))))


def placement(path, value, tilt_degrees, sources=None):
    sources = sources or SOURCES
    meshes = {part: donor.read_stl(source) for part, source in sources.items()}
    theta = math.radians(tilt_degrees)
    c, s = math.cos(theta), math.sin(theta)
    rotation = [c, 0, -s, -s, 0, -c, 0, 1, 0]
    points = [p for triangles in meshes.values() for t in triangles for p in t]
    turned = [[p[0]*rotation[a]+p[1]*rotation[3+a]+p[2]*rotation[6+a] for a in range(3)] for p in points]
    bounds = [[min(p[a] for p in turned), max(p[a] for p in turned)] for a in range(3)]
    translation = [128-sum(bounds[0])/2, 128-sum(bounds[1])/2, -bounds[2][0]]
    transform = rotation+translation
    model = ET.Element(f"{{{CORE}}}model", {"unit": "millimeter", "xml:lang": "en-US"})
    for key, text in (("Application", "BambuStudio-"+value["version"]), ("Title", "NIW3-R1 co-print process HOLD"), ("BambuStudio:3mfVersion", "1")):
        ET.SubElement(model, f"{{{CORE}}}metadata", {"name": key}).text = text
    resources = ET.SubElement(model, f"{{{CORE}}}resources")
    for identifier, (part, _, _) in enumerate(MATERIALS, 1):
        write_mesh(resources, identifier, part, meshes[part])
    assembly = ET.SubElement(resources, f"{{{CORE}}}object", {"id": "3", "type": "model", "name": "Assembled core and sleeve"})
    components = ET.SubElement(assembly, f"{{{CORE}}}components")
    for identifier in (1, 2):
        ET.SubElement(components, f"{{{CORE}}}component", {"objectid": str(identifier)})
    build = ET.SubElement(model, f"{{{CORE}}}build")
    ET.SubElement(build, f"{{{CORE}}}item", {"objectid": "3", "transform": " ".join(map(str, transform))})
    config = ET.Element("config")
    obj = ET.SubElement(config, "object", {"id": "3"})
    ET.SubElement(obj, "metadata", {"key": "name", "value": "Assembled core and sleeve"})
    ET.SubElement(obj, "metadata", {"key": "extruder", "value": "1"})
    for identifier, (part, _, _) in enumerate(MATERIALS, 1):
        volume = ET.SubElement(obj, "part", {"id": str(identifier), "subtype": "normal_part"})
        ET.SubElement(volume, "metadata", {"key": "name", "value": part})
        ET.SubElement(volume, "metadata", {"key": "extruder", "value": str(identifier)})
        ET.SubElement(volume, "mesh_stat", {"face_count": str(len(meshes[part])), "edges_fixed": "0", "degenerate_facets": "0", "facets_removed": "0", "facets_reversed": "0", "backwards_edges": "0"})
    plate = ET.SubElement(config, "plate")
    for key, text in (("plater_id", "1"), ("plater_name", "MAIN two-material process HOLD"), ("locked", "false"), ("filament_map_mode", "Manual"), ("filament_maps", "1 1")):
        ET.SubElement(plate, "metadata", {"key": key, "value": text})
    instance = ET.SubElement(plate, "model_instance")
    for key, text in (("object_id", "3"), ("instance_id", "0"), ("identify_id", "8")):
        ET.SubElement(instance, "metadata", {"key": key, "value": text})
    ET.SubElement(config, "assemble")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        archive.writestr("_rels/.rels", '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        archive.writestr("3D/3dmodel.model", ET.tostring(model, encoding="utf-8", xml_declaration=True))
        archive.writestr("Metadata/model_settings.config", ET.tostring(config, encoding="utf-8", xml_declaration=True))
        archive.writestr("Metadata/project_settings.config", json.dumps(value, indent=2)+"\n")
    return {"native_sources": {part: {"path": str(source.relative_to(ROOT)), "sha256": donor.sha(source), "triangles": len(meshes[part])} for part, source in sources.items()},
            "manufacturing_transform_3mf": transform, "extra_tilt_degrees_about_bed_Y": tilt_degrees,
            "placed_xyz_bounds_mm": [[lo+shift, hi+shift] for (lo, hi), shift in zip(bounds, translation)],
            "placement_sha256": donor.sha(path)}


def audit_slice(folder, project_path=None, result_path=None, output_path=None):
    """Reconcile deposited G-code with native slicer main/total statistics.

    Relative E includes unretraction. Carry that debt per material before
    counting deposition. Firmware VFLUSH is represented by M620.10, never by
    ordinary G1 extrusion; its duplicated A0/A1 setup must only count once.
    """
    project_path = project_path or folder/"assembled-sliced.3mf"
    result_path = result_path or folder/"result.json"
    result = json.loads(result_path.read_text())
    plate = result["sliced_plates"][0]
    with zipfile.ZipFile(project_path) as archive:
        settings = json.loads(archive.read("Metadata/project_settings.config"))
        lines = archive.read("Metadata/plate_1.gcode").decode().splitlines()
        bed = json.loads(archive.read("Metadata/plate_1.json"))
        slice_info = ET.fromstring(archive.read("Metadata/slice_info.config"))
    metadata = {entry.get("key"): entry.get("value") for entry in slice_info.findall(".//plate/metadata")}
    if metadata.get("outside") != "false":
        raise ValueError("Saved native slice is not fully within its usable bed")
    feature, tool, relative, last_e = "Custom", 0, True, 0.0
    debt, deposited = collections.defaultdict(float), collections.defaultdict(float)
    changes, macro_flush_lengths = [], []
    last_selected_material = None
    layer_count = None
    bed_commands = []
    for line in lines:
        line = line.lstrip()
        if line.startswith("; FEATURE: "):
            feature = line[11:].strip()
        if line.startswith("; total layer number:"):
            layer_count = int(line.rsplit(":", 1)[1])
        if line.startswith("M83"):
            relative = True
        if line.startswith("M82"):
            relative = False
        match = re.match(r"T(\d+)\b", line)
        if match and int(match[1]) < len(settings["filament_density"]):
            tool = int(match[1])
        match = re.match(r"M620 S(\d+)A\b", line)
        if match and int(match[1]) < len(settings["filament_density"]):
            incoming = int(match[1])
            if last_selected_material is not None and incoming != last_selected_material:
                changes.append(incoming)
            last_selected_material = incoming
        match = re.match(r"M620\.10 A1 .*? L([-+]?[\d.]+(?:[eE][-+]?\d+)?)\b", line)
        if match:
            macro_flush_lengths.append(float(match[1]))
        if re.match(r"M1[49]0\b", line):
            bed_commands.append(line)
        if re.match(r"G92\b", line):
            match = re.search(r"\bE([-\d.]+)", line)
            if match:
                last_e = float(match[1])
        if not re.match(r"G[123]\s", line):
            continue
        match = re.search(r"\bE([-\d.]+)", line)
        if not match:
            continue
        e = float(match[1])
        delta, last_e = (e if relative else e-last_e), e
        if delta < 0:
            debt[tool] -= delta
        else:
            deposited[tool, feature] += max(0, delta-debt[tool])
            debt[tool] = max(0, debt[tool]-delta)
    rows = []
    for i, native in enumerate(plate["filaments"]):
        density, diameter = float(settings["filament_density"][i]), float(settings["filament_diameter"][i])
        mass_per_mm = math.pi*(diameter/2)**2*density/1000
        features = {f: round(length*mass_per_mm, 6) for (t, f), length in deposited.items() if t == i}
        tower = features.get("Prime tower", 0)
        support = sum(m for f, m in features.items() if f.startswith("Support"))
        brim = features.get("Brim", 0)
        custom = features.get("Custom", 0)
        main = sum(features.values())-tower-custom
        if abs(main-native["main_used_g"]) > .03:
            raise ValueError("G-code main extrusion does not reconcile with slicer statistics")
        rows.append({**native, "material": settings["filament_type"][i], "density_g_cm3": density,
            "deposited_features_g": features, "gcode_deposited_main_g": main,
            "object_g": main-support-brim, "support_g": support, "brim_g": brim,
            "prime_tower_g": tower,
            "slicer_total_minus_main_and_deposited_tower_g": native["total_used_g"]-native["main_used_g"]-tower})
    if len(changes) != plate["filament_change_times"]:
        raise ValueError("Material-switch count disagrees with slicer statistics")
    total = sum(row["total_used_g"] for row in rows)
    if abs(float(metadata["weight"])-total) > .02 or abs(float(metadata["prediction"])-plate["total_predication"]) >= 1.01:
        raise ValueError("Native result totals disagree with saved3MF slice_info")
    for native_filament, row in zip(slice_info.findall(".//plate/filament"), rows, strict=True):
        if abs(float(native_filament.get("used_g"))-row["total_used_g"]) > .011:
            raise ValueError("Per-material mass disagrees with saved3MF slice_info")
    macro_volume = sum(macro_flush_lengths)*math.pi*(1.75/2)**2
    common = []
    for entry in slice_info.findall(".//layer_filament_list"):
        if len(entry.attrib["filament_list"].split()) > 1:
            common.append(entry.attrib)
    report = {"source_sliced_project_sha256": donor.sha(project_path),
        "saved_result_sha256": donor.sha(result_path), "filaments": rows,
        "total_filament_g": total, "predicted_seconds": plate["total_predication"],
        "filament_cost_USD": sum(row["total_used_g"]*float(settings["filament_cost"][i])/1000 for i, row in enumerate(rows)),
        "total_layer_count": layer_count, "mixed_material_layer_ranges": common,
        "material_changes": len(changes), "real_change_counts_by_incoming_material_zero_based": dict(collections.Counter(changes)),
        "M620_A1_macro_flush_length_mm": sum(macro_flush_lengths),
        "maximum_M620_A1_macro_flush_length_mm": max(macro_flush_lengths, default=0),
        "M620_A1_macro_flush_nominal_volume_mm3": macro_volume,
        "nominal_macro_purge_mass_density_bounds_g": [macro_volume*min(float(v) for v in settings["filament_density"])/1000, macro_volume*max(float(v) for v in settings["filament_density"])/1000],
        "purge_accounting": "A0/A1 duplicate setup counted once via A1; positive E excludes unretract. Per-material chute remainder uses slicer total minus main minus deposited tower. Macro purge changes from OLD to NEW filament, so do not assign all to incoming filament. Firmware startup/calibration extras are not a weighed physical result.",
        "bed_layout": bed, "bed_temperature_commands": bed_commands,
        "saved_printer_profile": settings["printer_settings_id"],
        "saved_process_profile": settings["print_settings_id"],
        "saved_filament_profiles": settings["filament_settings_id"],
        "saved_filament_maps": settings["filament_map"],
        "saved_accessory_configuration": {k: settings.get(k) for k in
            ("extruder_ams_count", "default_ams_type", "has_filament_switcher", "machine_load_filament_time", "machine_unload_filament_time",
             "ams_filament_load_time_ams", "ams_filament_unload_time_ams", "ams_filament_load_time_n3f_s", "ams_filament_unload_time_n3f_s")},
        "saved_slice_metadata": metadata,
        "gcode_header_volume_unit_erratum": "Header label cm^3 is wrong in this installed build; numeric header volumes are mm3, confirmed by length*filament area and density*volume/1000. Mass values use native slicer statistics.",
        "warning_message": plate["warning_message"], "physical_print": False, "printer_submission": False}
    # A primary-source matrix dimensional defect previously produced millions
    # of millimeters of purge. Treat such a job as rejected, never as a cost.
    report["slice_consumption_valid"] = max(macro_flush_lengths, default=0) < 300
    save(output_path or folder/"waste-audit.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", required=True)
    parser.add_argument("--tilt", type=float, default=0)
    parser.add_argument("--tower-x", type=float, default=15)
    parser.add_argument("--tower-y", type=float, default=220)
    parser.add_argument("--slice", action="store_true")
    parser.add_argument("--coupons", action="store_true", help="Use actual native PETG/TPU key coupons to validate two-material plumbing first")
    parser.add_argument("--core-source", type=Path)
    parser.add_argument("--single-core", action="store_true")
    parser.add_argument("--single-tread", action="store_true")
    parser.add_argument("--uniform-layers", action="store_true", help="Disable independent support layers for matched uniform0.2 comparison")
    parser.add_argument("--no-flush-support", action="store_true", help="Keep all material purge out of functional/support paths")
    args = parser.parse_args()
    if not args.scenario.replace("-", "").isalnum():
        raise ValueError("Scenario name must be alphanumeric/hyphens")
    folder = OUTPUT/args.scenario
    if folder.exists():
        raise FileExistsError("Refusing to overwrite prior experiment: "+str(folder))
    budget()
    folder.mkdir(parents=True)
    value, sources, overrides, omitted = settings((args.tower_x, args.tower_y))
    single = args.single_core or args.single_tread
    single_part = "tread" if args.single_tread else "wheel-core"
    if args.single_core and args.single_tread:
        raise ValueError("Select only one separate part")
    if single:
        value, sources, overrides, omitted = donor.settings_for(single_part)
    if args.uniform_layers:
        value["independent_support_layer_height"] = "0"
        overrides["independent_support_layer_height"] = "0"
    if args.no_flush_support:
        value["flush_into_support"] = "0"
        value["flush_into_objects"] = "0"
        overrides.update(flush_into_support="0", flush_into_objects="0")
    value["different_settings_to_system"][0] = ";".join(overrides)
    project, sliced = folder/"assembled-placement.3mf", folder/"assembled-sliced.3mf"
    native_sources = {"wheel-core": ROOT/"design/indoor-wheel-2026-10-17/coupons/C01-PETG-key-seat.stl",
                      "tread": ROOT/"design/indoor-wheel-2026-10-17/coupons/C02-TPU-key.stl"} if args.coupons else SOURCES
    native_sources = dict(native_sources)
    if args.core_source:
        native_sources["wheel-core"] = args.core_source.resolve()
    if single:
        if args.tilt or args.coupons:
            raise ValueError("Single core uses the same donor outboard-down pose")
        proof = donor.placement(native_sources[single_part], project, single_part+" single-material process HOLD", value, single_part)
    else:
        proof = placement(project, value, args.tilt, native_sources)
    proof["small_coupon_plumbing_check_only"] = args.coupons
    save(folder/"full-settings.json", value)
    proof.update({"record_kind": "local_multimaterial_process_experiment", "revision": "Source identity is bound by native STL path and SHA256",
        "scope": ["native "+single_part] if single else ["native wheel-core PETG HF", "native tread41 TPU for AMS"], "excludes": ["retaining ring and all other wheel parts", "physical qualification"],
        "owner": "Roller-300", "owner_output_budget_bytes": OWNER_BUDGET, "study_output_budget_bytes": STUDY_BUDGET,
        "release_condition": "Retain source-bound process evidence through design review and physical qualification; no old evidence overwritten",
        "profile_sources_sha256": sources, "slicer_executable_sha256": donor.sha(donor.INSTALL/"bambu-studio.exe"),
        "process_overrides_for_same_scope_comparison": overrides, "omitted_preset_metadata": omitted,
        "purge_assumptions": {k: value[k] for k in value if any(t in k for t in ("flush", "tower"))},
        "purge_volume_basis": "Explicit inherited seed scenario: 280mm3 each material direction, multiplier1 per nozzle. This is not GUI color auto-calculation or physically calibrated cross-material purge.",
        "serialization_primary_source_refs": [
            "https://github.com/bambulab/BambuStudio/blob/v02.08.02.61/src/libslic3r/PresetBundle.cpp",
            "https://github.com/bambulab/BambuStudio/blob/v02.08.02.61/src/libslic3r/PrintConfig.hpp#L1985",
            "https://github.com/bambulab/BambuStudio/blob/v02.08.02.61/src/libslic3r/GCode.cpp#L2488"],
        "routing": "Single material MAIN" if single else "Both materials MAIN; TPU is not routed to auxiliary", "bed_temperature_profile_conflict_C": [] if single else [70, 35],
        "physical_print": False, "printer_submission": False, "bond_qualified": False, "print_in_place_function_qualified": False,
        "status": "PREPARED; process estimate only, loose-fit source interface unchanged"})
    save(folder/"slice-report.json", proof)
    if args.slice:
        command = [str(donor.INSTALL/"bambu-studio.exe"), "--debug", "2", "--arrange", "0", "--slice", "0", "--export-3mf", str(sliced), str(project)]
        started = time.monotonic()
        with (folder/"cli.log").open("wb") as log:
            result = subprocess.run(command, cwd=folder, stdout=log, stderr=subprocess.STDOUT, timeout=120 if args.coupons else 300, creationflags=subprocess.CREATE_NO_WINDOW)
        proof.update(command=command, cli_exit_code=result.returncode, cli_wall_seconds=round(time.monotonic()-started, 3))
        if result.returncode or not sliced.exists():
            proof["status"] = "CLI DID NOT PRODUCE A VALID SLICE; retain diagnostic"
        else:
            proof["geometry_validation"] = verify_sliced_geometry(project, sliced)
            proof["sliced_project_sha256"] = donor.sha(sliced)
            with zipfile.ZipFile(sliced) as archive:
                for name in ("Metadata/slice_info.config", "Metadata/project_settings.config", "Metadata/plate_1.png", "Metadata/top_1.png"):
                    if name in archive.namelist():
                        (folder/("actual-"+Path(name).name)).write_bytes(archive.read(name))
            proof["status"] = "SLICED PROCESS EXPERIMENT; routing, waste and layout still require inspection; physical HOLD"
            proof["waste_audit"] = audit_slice(folder)
            if not proof["waste_audit"]["slice_consumption_valid"]:
                proof["status"] = "REJECTED: generated purge commands exceed declared scenario; never submit"
        save(folder/"slice-report.json", proof)
    budget()
    print(json.dumps({k: proof.get(k) for k in ("status", "cli_exit_code", "cli_wall_seconds", "placed_xyz_bounds_mm")}), flush=True)


if __name__ == "__main__":
    main()
