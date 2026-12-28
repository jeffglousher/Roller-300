"""Author a separate NIW4 geometric reinforcement prototype in installed CAD.

This is an additive comparison, not a load rating or production release. Never
overwrite the canonical chassis or any NIW3/R1 evidence. Native CAD creates and
inspects all geometry; STL analysis only checks the exported artifact.
"""
from __future__ import annotations

import hashlib
import io
import json
import math
from pathlib import Path
import struct
import sys
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone

from native_cad_client import NativeCadClient, DEFAULT_EXECUTABLE, find_base64
from check_battery_corridors import occurrences, query
from check_indoor_wheel_integration import metrics, require
from design_indoor_wheel import Author
from native_stl_payload import payload

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / "design/indoor-wheel-2026-10-17"
OUT = ROOT / "design/indoor-wheel-2026-10-18"
NATIVE = OUT / "native"
SOURCE = OLD / "native/Roller-300-indoor-wheel-NIW3-R1.limo"
SOURCE_SHA = "ff4d7a2fc10aa59ea78c5f1571a4bbea74d851e963dc94ffe3a7f24a8df495b2"
CANONICAL_SHA = "36d1d909325a91d280ef30f454e5e84f53d507e59b0661adcdc77852c77a1f36"
REPORT = OUT / "native-organic-prototype.json"
DEST = NATIVE / "NIW4-organic-prototype.limo"
STL = NATIVE / "NIW4-organic-rotor.stl"
NATIVE_BUDGET = 20 * 1024 * 1024
STUDY_BUDGET = 64 * 1024 * 1024
GEOMETRY_TABLES = ("sketches", "extrudes", "revolves", "sweeps", "lofts", "ribs",
                   "fillets", "chamfers", "holes", "datum_planes", "body_features")

# A closed native interpolating spline. The short flared root transitions to an
# 8 mm nominal trunk and roughly4–6 mm branches, with flared rim contacts. All
# added material is trimmed to R119 before it joins the existing fitted rotor.
OUTLINE = [(27, -10), (33, -10), (42, -4), (54, -4), (65, -7), (82, -17),
           (99, -27), (113.32, -34.65), (115.8, -32), (116, -29),
           (115.46, -26.66), (102, -23), (85, -13), (72, -5),
           (69, -2.5), (66, 0), (69, 2.5), (72, 5), (85, 13),
           (102, 23), (115.46, 26.66), (116, 29), (115.8, 32),
           (113.32, 34.65), (99, 27), (82, 17), (65, 7), (54, 4),
           (42, 4), (33, 10), (27, 10), (25, 0), (27, -10)]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def binding(path):
    return {"path": Path(path).relative_to(ROOT).as_posix(), "sha256": sha(path)}


def byte_count(directory):
    return sum(p.stat().st_size for p in directory.rglob("*") if p.is_file())


def write_bounded(path, data):
    require(not path.exists(), f"Refuse to overwrite existing output: {path.name}")
    require(byte_count(NATIVE)+len(data) <= NATIVE_BUDGET, "20MiB native budget")
    require(byte_count(OUT)+len(data) <= STUDY_BUDGET, "64MiB study budget")
    path.write_bytes(data)


def save_native(client, path):
    text = client.call("cad_project_model", {})["value"]
    model = json.loads(text)
    manifest = {"application": "Limo CAD", "application_version": "0.2.2", "container_version": 1,
                "format": "limo-cad-project", "model": "model.json",
                "model_schema_version": model["schema_version"],
                "saved_at": datetime.now(timezone.utc).isoformat()}
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(manifest, indent=2))
        z.writestr("model.json", text)
    write_bounded(path, stream.getvalue())
    with zipfile.ZipFile(path) as z:
        require(z.testzip() is None and z.read("model.json").decode() == text, "Native archive round trip")
    return model


class PrototypeAuthor(Author):
    # The legacy Author exception handler writes an old NIW1 recovery file.
    # Recovery for this prototype is exclusively within the new study.
    def call(self, name, args):
        return self.c.call(name, args)


def mesh_review(data):
    decoded = payload(data)
    raw = decoded["vertex_bytes"]
    edges = Counter()
    adjacency = defaultdict(set)
    volume = 0.0
    low, high = [math.inf]*3, [-math.inf]*3
    for offset in range(0, len(raw), 36):
        values = struct.unpack_from("<9f", raw, offset)
        require(all(math.isfinite(v) for v in values), "Nonfinite exported mesh")
        points = [values[i:i+3] for i in (0, 3, 6)]
        keys = [tuple(round(v, 5) for v in point) for point in points]
        require(len(set(keys)) == 3, "Degenerate STL triangle")
        a, b, c = points
        volume += (a[0]*(b[1]*c[2]-b[2]*c[1]) + a[1]*(b[2]*c[0]-b[0]*c[2])
                   + a[2]*(b[0]*c[1]-b[1]*c[0]))/6
        for point in points:
            for i, v in enumerate(point):
                low[i], high[i] = min(low[i], v), max(high[i], v)
        for a, b in zip(keys, keys[1:]+keys[:1]):
            edges[tuple(sorted((a, b)))] += 1
            adjacency[a].add(b)
            adjacency[b].add(a)
    remaining = set(adjacency)
    components = 0
    while remaining:
        components += 1
        stack = [remaining.pop()]
        while stack:
            for other in adjacency[stack.pop()]:
                if other in remaining:
                    remaining.remove(other)
                    stack.append(other)
    return {"triangle_count": decoded["triangle_count"], "encoding": decoded["encoding"],
            "bbox_min_mm": low, "bbox_max_mm": high, "connected_components": components,
            "boundary_edge_count": sum(v == 1 for v in edges.values()),
            "nonmanifold_edge_count": sum(v > 2 for v in edges.values()),
            "absolute_signed_mesh_volume_mm3": abs(volume),
            "volume_method": "Signed tetrahedral volume of native exported float32 STL; tessellation approximation, not native BRep mass or a printed mass estimate.",
            "vertex_merge_decimal_places_mm": 5}


def main():
    require(sha(SOURCE) == SOURCE_SHA and sha(ROOT/"Roller-300.nbcad") == CANONICAL_SHA, "Frozen donor changed")
    require(not DEST.exists() and not REPORT.exists(), "Prototype already exists; do not rerun authoring")
    NATIVE.mkdir(parents=True, exist_ok=True)
    manifest_path = DEFAULT_EXECUTABLE.parent / "runtime-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    require(all(sha(DEFAULT_EXECUTABLE.parent/f["path"]) == f["sha256"] for f in manifest["payload"]),
            "Installed native build payload does not match manifest")
    with zipfile.ZipFile(SOURCE) as z:
        source_text = z.read("model.json").decode()
    original = json.loads(source_text)
    prior = json.loads((OLD/"native-root-relief.json").read_text(encoding="utf-8"))
    internal = json.loads((OLD/"native-validation.json").read_text(encoding="utf-8"))
    chassis = json.loads((OLD/"chassis-integration.json").read_text(encoding="utf-8"))
    record = {"schema_version": 1, "revision": "NIW4-organic-prototype", "run_complete": False,
              "status": "IN PROGRESS", "created_at_utc": datetime.now(timezone.utc).isoformat(),
              "inputs": {"donor": binding(SOURCE), "donor_root_relief": binding(OLD/"native-root-relief.json"),
                         "donor_internal_validation": binding(OLD/"native-validation.json"),
                         "donor_chassis_screen": binding(OLD/"chassis-integration.json"),
                         "canonical": binding(ROOT/"Roller-300.nbcad"), "authoring_tool": binding(Path(__file__))},
              "owner": "Roller-300", "native_output_budget_bytes": NATIVE_BUDGET,
              "new_study_budget_bytes": STUDY_BUDGET,
              "release_condition": "Retain the prototype and evidence while referenced; preserve all previous models and proofs. No cleanup by age or name.",
              "native_build": {"executable_sha256": sha(DEFAULT_EXECUTABLE), "runtime_manifest_sha256": sha(manifest_path),
                               "payload_file_count": len(manifest["payload"]), "all_payload_hashes_match": True,
                               "source_revision": manifest["source"]["revision"]},
              "physical_fit_qualified": False, "strength_qualified": False, "silent_behavior_qualified": False,
              "known_load_limit_kg": None, "FEA_performed": False,
              "mechanical_audit": [
                  "Six donor spokes are nominal97mm radial by10mm tangential by6mm axial, mostly Y141..147. Their square hub/rim junctions and long axial overhang favor local stress concentration and lateral bending.",
                  "The rim spans Y110..146.8, while the old spoke plane startsY141:31mm nominal inboard rim overhang. Added deep ribs startY122 and reduce that local unbraced axial interval to12mm, while preserving the fitted rim surfaces.",
                  "Both bearings support the rotating tube, but loads still travel from the thin rim through the spoke roots to the hub. Bearing separation alone does not qualify the rim, roots, printed shell or fixed spindle.",
                  "PETG layer orientation, root fillet behavior, wheel load, side load, impacts, belt stall torque and creep remain unqualified. Section moment comparisons are local geometric measures, not wheel strength multipliers."],
              "organic_rib_outline_local_XZ_mm": OUTLINE, "new_rib_axial_interval_Y_mm": [122, 144],
              "new_hub_shell": {"outside_diameter_mm": 60, "inside_diameter_mm": 38, "Y_interval_mm": [122, 132]},
              "critical_interfaces_preserved_by_scope": [
                  "246mm TPU outer diameter,2mm skin,keys and removable flange are unchanged bodies.",
                  "Added material is outsideR19, withinR119 and atY122..144; bearing seat interiors and original inboard48T tooth/belt region remain unchanged.",
                  "Original flange nut/screw openings lie near the six radial axes atR115; branched rim contacts sit away from those axes. Native focused geometry checks and actual cleanup remain required.",
                  "299.8mm design width including axial play is unchanged; new material remains inside the existing rotor axial/radial envelope."],
              "native_operations": [], "focused_native_pairs": []}

    def checkpoint():
        raw = (json.dumps(record, indent=2, ensure_ascii=False)+"\n").encode()
        require(len(raw) < 1024*1024, "Prototype JSON1MiB budget")
        REPORT.write_bytes(raw)

    checkpoint()
    with NativeCadClient(timeout_seconds=180) as client:
        try:
            loaded = client.call("cad_load_project_model", {"model_json": source_text})
            require(not loaded["scene"]["errors"], "Donor replay errors")
            a = PrototypeAuthor(client)
            a.ids = {b["id"] for b in a.bodies()}
            a.parts = dict(prior["parts"])
            core = a.parts["wheel-core"]
            record["native_body_metrics_before"] = a.bodies()
            name = "NIW4 smooth branching web with short flared root"
            client.call("sketch_begin", {"name": name, "plane": {"type": "origin_plane", "plane": "xz"}})
            client.call("sketch_set_grid_snap", {"enabled": False})
            spline = client.call("sketch_add_spline", {"points": [{"x": x, "y": 123+z} for x, z in OUTLINE]})
            actual_points = spline["sketch"]["entities"][-1]["points"]
            require(actual_points == [{"x": x, "y": 123+z} for x, z in OUTLINE], "Native spline points changed")
            client.call("sketch_finish", {})
            client.call("solid_extrude", {"sketch_name": name, "profile_indices": [0], "operation": "new_body",
                        "extent": {"type": "symmetric", "distance": 22}, "taper_angle_deg": 0,
                        "flip": False, "target_body_ids": []})
            web = a.added()
            a.move(web, [0, 133, 0])
            # Native outer trim keeps all new web material inside the land and
            # well inside the radial119.9mm tread key channels.
            outer = a.ring("NIW4 web outer interface protection", 270, 238, 121, 145)
            a.combine(web, outer, "cut")
            record["single_web_native_metrics"] = next(b for b in a.bodies() if b["id"] == web)
            record["native_sections"] = []
            native_polyline = spline["sketch"]["entities"][-1]["tessellation"]
            record["native_spline_tessellation_XZ_mm"] = native_polyline
            for x in (45, 85):
                crossings = []
                for first, second in zip(native_polyline, native_polyline[1:]):
                    if first["x"] <= x < second["x"] or second["x"] <= x < first["x"]:
                        t = (x-first["x"])/(second["x"]-first["x"])
                        crossings.append(first["y"]+t*(second["y"]-first["y"]))
                crossings.sort()
                require(len(crossings) % 2 == 0 and crossings, "Native polyline section is ambiguous")
                spans = [[a, b] for a, b in zip(crossings[::2], crossings[1::2])]
                record["native_sections"].append({"radial_X_mm": x,
                    "method": "Scanline of the installed CAD application's returned spline tessellation, before extrusion; sampled widths, not exact minimum wall thickness or a native BRep section.",
                    "sampled_material_Z_intervals_mm": spans,
                    "sampled_tangential_widths_mm": [b-a for a, b in spans],
                    "axial_depth_mm": 22,
                    "sampled_rectangular_lateral_I_mm4": [(b-a)*22**3/12 for a, b in spans]})
            record["native_section_api_limitation"] = "A bounded first experiment's solid_section_review YZ/X45 call exceeded the native plane-common Boolean budget. No exact section result was accepted; widths here are sampled from native spline tessellation instead."
            copies = []
            for i in range(1, 6):
                theta = i*math.pi/3
                client.call("solid_move_copy", {"body_ids": [web], "translation": {"x": 0, "y": 0, "z": 0},
                            "rotation": [0, math.sin(theta/2), 0, math.cos(theta/2)],
                            "pivot": {"x": 0, "y": 0, "z": 123}, "copy": True})
                copies.append(a.added())
            shell = a.ring("NIW4 deep root hub shell", 60, 38, 122, 132)
            additions = web
            for body in copies+[shell]:
                a.combine(additions, body)
            inner = a.ring("NIW4 bearing interface protection", 38, 0, 121, 145)
            a.combine(additions, inner, "cut")
            record["additions_native_body_metrics"] = next(b for b in a.bodies() if b["id"] == additions)
            a.combine(core, additions)
            print(json.dumps({"stage": "organic_ribs_joined", "core_body_id": core}), flush=True)
            record["native_body_metrics_after"] = a.bodies()
            active = set(a.parts.values()) | {prior["candidate_frame_body_id"]}
            by_id = {r["body_id"]: r for r in occurrences(client, active)}
            original_pairs = {(r["first_name"], r["second_name"]): r["pair"] for r in internal["exact_pairs"]}
            for name, body in [*a.parts.items(), ("candidate-frame", prior["candidate_frame_body_id"])]:
                if body == core:
                    continue
                row = query(client, by_id[core], by_id[body])
                row.update(other_name=name, other_body_id=body)
                pair = row["pair"]
                require(not pair["interfering"] and pair["overlap_volume_mm3"] == 0, "New prototype component interference:"+name)
                old = original_pairs[("wheel-core", name)]
                row["intentional_donor_contact"] = old["minimum_clearance_mm"] == 0 and pair["minimum_clearance_mm"] == 0
                require(pair["minimum_clearance_mm"] >= 0.01 or row["intentional_donor_contact"], "Unexplained new contact:"+name)
                record["focused_native_pairs"].append(row)
                checkpoint()
                print(json.dumps({"stage": "focused_pair", "other": name, "distance_mm": pair["minimum_clearance_mm"]}), flush=True)
            client.call("cad_set_document_name", {"name": "Roller-300 NIW4 organic reinforcement prototype - load qualification HOLD"})
            for name, camera, target, visible in [
                ("10 NIW4 organic rotor inboard", [280, -420, 300], [0, 132, 123], [core]),
                ("11 NIW4 organic wheel assembly", [330, 440, 300], [0, 110, 123], list(a.parts.values())),
                ("12 NIW4 deep root load path", [180, -220, 200], [0, 132, 123], [core, 61, 85, 86]),
            ]:
                client.call("upsert_named_view", {"name": name, "camera": {"position": camera, "target": target, "up": [0, 0, 1]}, "visible_body_ids": visible})
            model = save_native(client, DEST)
            for key in GEOMETRY_TABLES:
                require(model[key][:len(original[key])] == original[key], "Changed donor history:"+key)
            require(model["views"][:len(original["views"])] == original["views"], "Changed donor named views")
            require(all(f["status"]["state"] == "ok" for f in model["document"]["history"]["features"]), "Prototype replay error")
            record["native_operations"] = model["body_features"][len(original["body_features"]):]
            record["native_feature_count"] = len(model["document"]["history"]["features"])
            record["native_error_count"] = 0
            record["source_views_preserved_exactly"] = True
            record["added_named_views"] = [v["name"] for v in model["views"][len(original["views"]):]]
            record["native_project"] = {**binding(DEST), "bytes": DEST.stat().st_size}
            _, data = find_base64(client.call("solid_export_stl", {"body_ids": [core], "scope": "definition",
                                            "linear_deflection": 0.03, "angular_deflection": 0.15}))
            write_bounded(STL, data)
            record["rotor_STL"] = {**binding(STL), "bytes": len(data), "mesh_review": mesh_review(data)}
            require(record["rotor_STL"]["mesh_review"]["connected_components"] == 1, "Prototype rotor mesh is disconnected")
            require(record["rotor_STL"]["mesh_review"]["boundary_edge_count"] == 0 and record["rotor_STL"]["mesh_review"]["nonmanifold_edge_count"] == 0, "Prototype rotor mesh is not closed manifold")
        except Exception as error:
            record["failure"] = str(error)
            try:
                recovery = NATIVE / "NIW4-recovery.limo"
                if not client._closed and not recovery.exists():
                    save_native(client, recovery)
                    record["recovery_project"] = binding(recovery)
            finally:
                checkpoint()
            raise
    old_stl = OLD / "native/niw3/wheel-core.stl"
    old_mesh = mesh_review(old_stl.read_bytes())
    record["donor_rotor_STL"] = {**binding(old_stl), "mesh_review": old_mesh}
    record["approximate_added_solid_volume_mm3"] = record["rotor_STL"]["mesh_review"]["absolute_signed_mesh_volume_mm3"]-old_mesh["absolute_signed_mesh_volume_mm3"]
    record["local_section_reference"] = {"donor_rectangular_spoke_tangential_width_mm": 10,
        "donor_axial_depth_mm": 6, "donor_lateral_second_moment_mm4": 10*6**3/12,
        "new_axial_depth_mm": 22, "new_I_per_mm_of_tangential_width_mm4": 22**3/12,
        "same_width_local_second_moment_ratio": (22/6)**3,
        "interpretation": "For an isolated rectangular section bending laterally: I=b*d^3/12. Native sections provide actual widths; branching, joints, layer bonds, local buckling and whole-wheel deflection are not certified by this ratio."}
    retained = {r["body_id"] for r in chassis["retained_source_occurrences"]}
    source_metrics = [b for b in chassis["source_body_metrics"] if b["id"] in retained]
    highest = max(b["bbox_max"][1] for b in source_metrics+[chassis["candidate_frame_metrics"]])
    lowest = min(b["bbox_min"][1] for b in source_metrics+[chassis["candidate_frame_metrics"]])
    record["chassis_added_material_axial_screen"] = {"source_screen": binding(OLD/"chassis-integration.json"),
        "retained_source_body_ids": sorted(retained), "candidate_frame_body_id": 883,
        "source_obstacle_max_Y_mm": highest, "source_obstacle_min_Y_mm": lowest,
        "added_left_Y_interval_mm": [122, 144], "added_right_Y_interval_mm": [-144, -122],
        "native_mesh_bbox_extra_allowance_mm": 0.2,
        "left_conservative_axial_gap_mm": 122-highest-0.2,
        "right_conservative_axial_gap_mm": lowest+122-0.2,
        "scope": "Focused additive-material axial screen against retained S31 obstacles and the candidate frame; donor material/findings remain as recorded. This is not a new81-pair native matrix or a physical clearance allowance."}
    for item in record["inputs"].values():
        require(sha(ROOT/item["path"]) == item["sha256"], "Pinned source changed")
    record.update(run_complete=True, status="NATIVE GEOMETRIC PROTOTYPE COMPLETE; load, print, physical fit and quietness HOLD",
                  canonical_saved_file_unchanged=True, previous_models_and_proofs_unchanged=True,
                  native_output_bytes=byte_count(NATIVE), study_output_bytes=byte_count(OUT))
    checkpoint()
    print(json.dumps({"stage": "complete", "native_project": record["native_project"], "rotor_STL": record["rotor_STL"],
                      "added_solid_volume_mm3": record["approximate_added_solid_volume_mm3"]}), flush=True)


if __name__ == "__main__":
    main()
