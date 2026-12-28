"""Parts-based planning mass and explicit rough-handling loads, never a rating.

Reads retained native-export meshes and local slicer projects. No CAD authoring,
printer communication, or changes to earlier evidence. Unsliced mass fractions
are stated engineering assumptions, not guaranteed bounds or 15% bulk density.
"""
from __future__ import annotations

from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import xml.etree.ElementTree as ET
import zipfile

from native_stl_payload import payload

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "design/indoor-wheel-2026-10-18"
OLD = ROOT / "design/indoor-wheel-2026-10-17"


def binding(path):
    path = Path(path).resolve()
    return {"path": path.relative_to(ROOT).as_posix(),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def selected_path(path):
    selected = json.loads(path.read_text(encoding="utf-8"))
    result = (ROOT/selected["path"]).resolve()
    if not result.is_relative_to(OUT.resolve()) or binding(result)["sha256"] != selected["sha256"]:
        raise ValueError("Selected study artifact is outside owner scope or changed")
    return result, selected


def determinant_volume(points):
    a, b, c = points
    return sum(a[k] * (b[(k+1) % 3]*c[(k+2) % 3]
                       - b[(k+2) % 3]*c[(k+1) % 3]) for k in range(3))/6


def stl_volume(path):
    mesh = payload(Path(path).read_bytes())
    raw = mesh["vertex_bytes"]
    return abs(sum(determinant_volume([v[i:i+3] for i in (0, 3, 6)])
                   for v in (struct.unpack_from("<9f", raw, offset)
                             for offset in range(0, len(raw), 36))))


def normal_mesh_volumes(path):
    """Mesh volumes only; exclude support modifiers, old fixture, duplicate kits."""
    with zipfile.ZipFile(path) as archive:
        volumes = {}
        for name in archive.namelist():
            if not name.endswith(".model"):
                continue
            for obj in ET.fromstring(archive.read(name)).findall(".//{*}object"):
                vertices = [tuple(float(v.attrib[k]) for k in ("x", "y", "z"))
                            for v in obj.findall(".//{*}vertex")]
                triangles = obj.findall(".//{*}triangle")
                if triangles:
                    identifier = obj.attrib["id"]
                    if identifier in volumes:
                        raise ValueError("Ambiguous mesh identifier")
                    volumes[identifier] = abs(sum(determinant_volume(
                        [vertices[int(t.attrib[k])] for k in ("v1", "v2", "v3")])
                        for t in triangles))
        config = ET.fromstring(archive.read("Metadata/model_settings.config"))
        return {next(m.attrib["value"] for m in part.findall("metadata")
                     if m.attrib.get("key") == "name"): volumes[part.attrib["id"]]
                for part in config.findall(".//part")
                if part.attrib.get("subtype") == "normal_part"}


def object_deposition(path):
    """Single-material positive deposited E after retraction debt, by feature.

    These retained separate projects have no firmware multi-material purge.
    Startup/custom, supports, brim and tower are excluded from installed mass.
    """
    with zipfile.ZipFile(path) as archive:
        settings = json.loads(archive.read("Metadata/project_settings.config"))
        lines = archive.read("Metadata/plate_1.gcode").decode().splitlines()
    density = float(settings["filament_density"][0])
    diameter = float(settings["filament_diameter"][0])
    factor = math.pi*(diameter/2)**2*density/1000
    feature, relative, last_e, debt = "Custom", True, 0.0, 0.0
    deposited = defaultdict(float)
    for line in lines:
        line = line.lstrip()
        if line.startswith("; FEATURE: "):
            feature = line[11:].strip()
        if re.match(r"M83\b", line):
            relative = True
        if re.match(r"M82\b", line):
            relative = False
        value = re.search(r"\bE([-+\d.]+)", line)
        if re.match(r"G92\b", line) and value:
            last_e = float(value[1])
        if not re.match(r"G[123]\s", line) or not value:
            continue
        e = float(value[1])
        delta, last_e = (e if relative else e-last_e), e
        if delta < 0:
            debt -= delta
        else:
            deposited[feature] += max(0.0, delta-debt)*factor
            debt = max(0.0, debt-delta)
    features = dict(deposited)
    object_g = sum(v for k, v in features.items()
                   if k not in ("Custom", "Brim", "Prime tower")
                   and not k.startswith("Support"))
    return {"source": binding(path), "object_g": object_g,
            "density_g_cm3": density, "deposited_features_g": features}


def row(name, count, unit, low, high, basis, sources):
    return {"item": name, "installed_count": count, "unit_mass_g": unit,
            "subtotal_g": unit*count, "planning_range_g": [low*count, high*count],
            "basis": basis, "sources": sources}


def main():
    rows, details = [], {}
    for name, path, fractions in [
        ("Candidate full frame", OLD/"native/niw3/candidate-frame.stl", (.70, .86, 1)),
        ("Single structural hood", ROOT/"design/interior-refit-2026-10-10/native/HOLD-single-hood-definition.stl", (.90, .96, 1)),
    ]:
        volume = stl_volume(path)
        solid_g = volume*.00128
        details[name] = {"source": binding(path), "native_mesh_volume_mm3": volume,
                         "fully_solid_PETG_HF_reference_g": solid_g,
                         "assumed_solid_fraction_low_nominal_high": fractions,
                         "sliced": False}
        rows.append(row(name, 1, solid_g*fractions[1], solid_g*fractions[0], solid_g*fractions[2],
                        "Unsliced engineering estimate from native mesh; density1.28g/cm3. Fractions account for shell-dominated shapes; not infill percentage. Frame is unchanged NIW3 candidate.", [binding(path)]))

    gate = ROOT/"first-prints/receiving-fit-gate-2026-10-06/Roller-300-small-fit-gate.3mf"
    remaining = ROOT/"first-prints/one-drive-fit-current-2026-10-12/Roller-300-one-drive-remaining-PETG.3mf"
    small_parts = normal_mesh_volumes(gate) | normal_mesh_volumes(remaining)
    names = ["servo-upper-bridge", "input-rex-pulley", "servo-horn-rex-adapter",
             "input-inboard-bearing-retainer", "input-outboard-bearing-retainer"]
    small_g = sum(small_parts[name] for name in names)*.00127
    carrier = object_deposition(ROOT/"first-prints/carrier-roof-trial-2026-10-06/Roller-300-carrier-roof-trial.3mf")
    details["retained_input_parts"] = {"small_part_names": names, "small_native_solid_mass_g": small_g,
                                        "carrier": carrier}
    input_g = small_g+carrier["object_g"]
    rows.append(row("Two retained printed input assemblies (six pieces each)", 2, input_g,
                    .90*input_g, 1.05*input_g, "Carrier object-only G-code mass; five small pieces estimated fully solid from checked native-derived project meshes. No old output pulley, bearing caps or fixture.",
                    [binding(gate), binding(remaining), carrier["source"]]))

    for name, filename in [("Electronics cassette", "P08-cassette-s29-PETG.3mf"),
                           ("Both internal guard roofs", "P09-s29-PETG.3mf"),
                           ("Battery cradle", "P11-s29-PETG.3mf")]:
        result = object_deposition(ROOT/"first-prints/current-holder-fit-2026-10-12"/filename)
        details[name] = result
        rows.append(row(name, 1, result["object_g"], .95*result["object_g"], 1.05*result["object_g"],
                        "Object-only positive G-code deposition; supports, startup and brim excluded", [result["source"]]))

    rows.append(row("Unfinished printed optical/power/harness mounts", 1, 35, 15, 65,
                    "Explicit completion allowance for unmodeled printed mounts; purchased-mass allowances cover their metal fasteners/equipment separately", []))

    modules = {}
    for part in ["wheel-core", "tread", "retaining-ring", "fixed-spindle", "inner-spacer", "fixed-end-cap", "bearing-retainer"]:
        subdir = "slicing/niw3-r1" if part == "fixed-spindle" else "slicing/niw3"
        result = object_deposition(OLD/subdir/part/(part+"-sliced.3mf"))
        modules[part] = result
    donor_g = sum(d["object_g"] for d in modules.values())
    light = OUT/"native/NIW4-organic-light-R2-rotor.stl"
    # Final authoritative path can be supplied by the native owner in a tiny binding.
    candidate_binding = OUT/"selected-organic-rotor.json"
    if candidate_binding.exists():
        light, light_selection = selected_path(candidate_binding)
        proof_path = ROOT/light_selection["native_validation_path"]
        proof = json.loads(proof_path.read_text(encoding="utf-8"))
        project_path = ROOT/light_selection["native_project"]["path"]
        if (not proof["run_complete"] or proof["native_error_count"] != 0
                or proof["rotor_STL"]["sha256"] != binding(light)["sha256"]
                or proof["native_project"]["sha256"] != binding(project_path)["sha256"]
                or proof["native_project"] != light_selection["native_project"]):
            raise ValueError("Selected rotor and native proof/project are inconsistent")
        details["selected_native_proof"] = binding(proof_path)
    if not light.exists():
        raise ValueError("Wait for a valid hardware-corrected closed organic rotor export")
    light_slice_binding = OUT/"selected-organic-single-slice.json"
    if light_slice_binding.exists():
        light_project, slice_selection = selected_path(light_slice_binding)
        if (slice_selection["native_STL_sha256"] != binding(light)["sha256"]
                or slice_selection["maximum_native_to_slice_coordinate_error_mm"] > .0001):
            raise ValueError("Selected organic slice is not geometry-bound to the selected native rotor")
        slice_proof_path = ROOT/slice_selection["slice_report"]
        slice_proof = json.loads(slice_proof_path.read_text(encoding="utf-8"))
        validation = slice_proof["geometry_validation"]
        actual_error = max(part["maximum_vertex_coordinate_difference_mm"]
                           for part in validation["normal_parts"])
        if (slice_proof["cli_exit_code"] != 0 or not validation["passed"]
                or slice_proof["source_sha256"] != binding(light)["sha256"]
                or slice_proof["sliced_project_sha256"] != binding(light_project)["sha256"]
                or actual_error != slice_selection["maximum_native_to_slice_coordinate_error_mm"]):
            raise ValueError("Selected slice and its actual geometry proof are inconsistent")
        details["selected_slice_proof"] = binding(slice_proof_path)
        light_result = object_deposition(light_project)
        delta_g = light_result["object_g"]-modules["wheel-core"]["object_g"]
        delta_range = [.95*delta_g, 1.05*delta_g]
        delta_basis = "Hardware-corrected organic core object-only actual slice minus retained donor core object-only slice"
        details["organic_core_slice"] = light_result
    else:
        delta_g = (stl_volume(light)-stl_volume(OLD/"native/niw3/wheel-core.stl"))*.00128*.85
        delta_range = [delta_g*.7/.85, delta_g*1.05/.85]
        delta_basis = "Provisional unsliced added native mesh volume xPETG density xassumed85%solid, range70..105%; replace with object-only slice"
    module_g = donor_g+delta_g
    details["donor_module_object_only"] = modules
    details["organic_mass_delta_per_module_g"] = delta_g
    rows.append(row("Two organic wheel modules including thin TPU skins", 2, module_g,
                    donor_g*.95+delta_range[0], donor_g*1.05+delta_range[1],
                    delta_basis+"; other six printed parts are retained object-only slices. No bearings/metal hardware counted here.", [binding(light)]))

    bought_path = OUT/"purchased-mass-estimate.json"
    purchased = json.loads(bought_path.read_text(encoding="utf-8"))
    total_purchased = purchased["candidate_purchased_total"]
    report = {"schema": "roller300.assembled-mass-and-loads.v1", "date_local": "2026-10-18",
        "status": "Planning estimate and proposed engineering targets, not structural/child-safety qualification",
        "scope": "Full two-drive shaftless organic-wheel candidate with compact3S candidate, electronics and harness allowances. No external payload or child carried.",
        "printed_rows": rows, "printed_details": details,
        "purchased_source": binding(bought_path), "purchased_totals": total_purchased,
        "printed_total_g": sum(r["subtotal_g"] for r in rows),
        "printed_planning_range_g": [sum(r["planning_range_g"][i] for r in rows) for i in (0, 1)],
        "mass_uncertainty": "Planning endpoint sums, not a probability distribution or guaranteed bound. Frame/hood are unsliced; selected battery, complete cabling, physical wall density and receiving hardware remain unweighed. No support/purge waste becomes vehicle mass.",
        "physical_mass_measured": False, "strength_qualified": False,
        "design_mass_kg": 3.0,
        "design_mass_basis": "Rounded upward planning envelope for assembled robot plus reserve. This is an engineering input, never a3kg payload or child/rider rating.",
        "proposed_load_cases": [
            {"case": "Static weight", "per_wheel_N": 3*9.80665/2, "assumption": "Equal two-wheel support; check imbalance separately"},
            {"case": "One-wheel obstacle repetition", "radial_N": 200, "multiple_of_full_vehicle_weight": 200/(3*9.80665), "assumption": "All robot inertia reacted at one wheel; independently selected screening target, not empirical terrain limit", "proposed_cycles": 10000},
            {"case": "Child pressing/brief stepping", "radial_N": 500, "equivalent_kgf": 500/9.80665, "hold_seconds": 10, "assumption": "Engineer-selected single-wheel proof target; partial/full small-child weight can exceed vehicle weight. No jumping/riding claim."},
            {"case": "Side push or wheel snag", "axial_at_contact_N": 150, "rim_bending_moment_Nm": 150*.123, "bearing_radial_couple_N": 150*.123/.068, "assumption": "Force at ground-contact radius123mm, bearing center spacing68mm; combined stress/axial load sharing still unqualified"},
            {"case": "Drive stall screen", "torque_Nm": 7, "rim_tangent_force_N": 7/.123, "assumption": "Rounded above published6V ideal2:1stall estimate6.8646Nm; not continuous torque, limiter setting or forced-hand-rotation abuse bound"},
        ],
        "drop_sensitivity": [],
        "drop_method": "Energy F_average=m*g*(1+h/delta); triangular elastic force ramp F_peak≈2*F_average. Assumes full3kg inertial mass reaches one wheel, known stopping stroke and no other contacts. Stroke is a sensitivity input, not inferred from2mmTPU thickness. Actual dynamics and damage require test.",
        "structural_qualification": "Proposed proof loads are not demonstrated capacity. Validate rib roots, rim, retaining flange, cap nuts, hollow rotor tube, bearings and fixed spindle/frame together. PETG layer adhesion, creep, impact/notch sensitivity and build orientation are unresolved.",
        "child_use_scope": "Intended for rough handling as a toy; age range remains unspecified. No compliance claim. Use controlled fixtures/weights and isolated battery for development tests, not a child as test load.",
    }
    # Accept only the explicit schema written by the purchased-mass owner.
    nominal = total_purchased["nominal_g"]
    limits = total_purchased["planning_range_g"]
    report["assembled_total_g"] = report["printed_total_g"]+nominal
    report["assembled_planning_range_g"] = [report["printed_planning_range_g"][i]+limits[i] for i in (0, 1)]
    if report["assembled_planning_range_g"][1] > report["design_mass_kg"]*1000:
        raise ValueError("3kg planning envelope is below the estimated upper scenario; revise the design input")
    report["radial_bearing_reactions"] = []
    for load in (200, 500):
        for y in (111.35, 129, 146.65):
            outboard = load*(y-72.5)/68
            report["radial_bearing_reactions"].append({"radial_contact_load_N": load,
                "contact_Y_mm": y, "inboard_signed_N": load-outboard,
                "outboard_signed_N": outboard,
                "basis": "Rigid statics at bearing centersY72.5/140.5. Negative means reaction reversal; no bearing/journal load rating inferred."})
    report["combined_bearing_screen"] = {
        "radial_contact_load_N": 500, "contact_Y_mm": 146.65,
        "simultaneous_axial_contact_force_N": 150,
        "outboard_conservative_radial_N": 500*(146.65-72.5)/68+150*123/68,
        "inboard_conservative_signed_radial_N": 500*(140.5-146.65)/68-150*123/68,
        "direct_axial_load_N": 150,
        "basis": "Coincident maximum radial edge load and lateral contact load in the adverse bending direction; no credit for favorable sharing. Axial load must be carried by a defined locating bearing/retainer; distribution is unqualified.",
    }
    for h in (.05, .15, .30, .92):
        for stroke_mm in (2, 5, 10):
            average = 3*9.80665*(1+h/(stroke_mm/1000))
            report["drop_sensitivity"].append({"height_m": h, "stopping_stroke_mm": stroke_mm,
                "energy_J_before_contact": 3*9.80665*h,
                "average_contact_N": average, "linear_ramp_peak_N": 2*average})
    report["analysis_program"] = binding(Path(__file__))
    destination = OUT/"assembled-mass-and-loads.json"
    destination.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("assembled_total_g", "assembled_planning_range_g", "printed_total_g", "design_mass_kg")}))


if __name__ == "__main__":
    main()
