"""One lighter native NIW4 comparison:12mm ribs, no hub extension.

The22mm deep comparison and all historical models remain immutable. This
prototype still requires load definition, print review and physical testing.
"""
import json
import math
from pathlib import Path
import zipfile

from design_organic_wheel import (ROOT, OLD, OUT, NATIVE, SOURCE, SOURCE_SHA,
    CANONICAL_SHA, OUTLINE, GEOMETRY_TABLES, NativeCadClient, DEFAULT_EXECUTABLE,
    PrototypeAuthor, sha, binding, save_native, write_bounded, mesh_review,
    byte_count, require, find_base64, occurrences, query)

REPORT = OUT / "native-organic-light-prototype.json"
DEST = NATIVE / "NIW4-organic-light-prototype.limo"
STL = NATIVE / "NIW4-organic-light-rotor.stl"


def main():
    require(not REPORT.exists() and not DEST.exists(), "Do not rerun native authoring")
    require(sha(SOURCE) == SOURCE_SHA and sha(ROOT/"Roller-300.nbcad") == CANONICAL_SHA, "Donor changed")
    NATIVE.mkdir(parents=True, exist_ok=True)
    deep_path = OUT/"native-organic-prototype.json"
    deep = json.loads(deep_path.read_text(encoding="utf-8"))
    require(deep["run_complete"] is True, "Deep native comparison is incomplete")
    manifest_path = DEFAULT_EXECUTABLE.parent/"runtime-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    require(all(sha(DEFAULT_EXECUTABLE.parent/f["path"]) == f["sha256"] for f in manifest["payload"]), "Native build mismatch")
    with zipfile.ZipFile(SOURCE) as z:
        text = z.read("model.json").decode()
    original = json.loads(text)
    prior = json.loads((OLD/"native-root-relief.json").read_text(encoding="utf-8"))
    internal = json.loads((OLD/"native-validation.json").read_text(encoding="utf-8"))
    record = {"schema_version": 1, "revision": "NIW4-organic-light-prototype", "run_complete": False,
              "status": "IN PROGRESS", "owner": "Roller-300", "native_output_budget_bytes": 20*1024*1024,
              "new_study_budget_bytes": 64*1024*1024,
              "inputs": {"donor": binding(SOURCE), "deep_comparison_record": binding(deep_path),
                         "deep_native_model": deep["native_project"], "deep_rotor_STL": deep["rotor_STL"],
                         "canonical": binding(ROOT/"Roller-300.nbcad"), "authoring_tool": binding(Path(__file__)),
                         "shared_native_helper": binding(ROOT/"tools/design_organic_wheel.py"),
                         "donor_internal_validation": binding(OLD/"native-validation.json")},
              "native_build": deep["native_build"], "parts": prior["parts"],
              "physical_fit_qualified": False, "strength_qualified": False, "silent_behavior_qualified": False,
              "known_load_limit_kg": None, "FEA_performed": False,
              "organic_rib_outline_local_XZ_mm": OUTLINE, "new_rib_axial_interval_Y_mm": [132, 144],
              "added_hub_shell": False,
              "scope": "Exactly one lighter comparison from freshR1. Same native smooth branching outline as the deep comparison,12mm axial depth, no new hub shell. Existing six flat spokes, fitted rim, keys, flange/bearing interfaces and all other module bodies are retained.",
              "mechanical_tradeoff": "12mm depth reduces new material and support burden relative to22mm. Local section moment increases with depth cubed, but the rim's inboard overhang remains22mm versus31mm donor and12mm deep comparison. None is a wheel load rating.",
              "native_sections": [], "focused_native_pairs": []}

    def checkpoint():
        raw = (json.dumps(record, indent=2, ensure_ascii=False)+"\n").encode()
        require(len(raw) < 1024*1024, "Light prototype report budget")
        REPORT.write_bytes(raw)

    checkpoint()
    with NativeCadClient(timeout_seconds=180) as c:
        loaded = c.call("cad_load_project_model", {"model_json": text})
        require(not loaded["scene"]["errors"], "Donor replay errors")
        a = PrototypeAuthor(c)
        a.ids = {b["id"] for b in a.bodies()}
        a.parts = dict(prior["parts"])
        core = a.parts["wheel-core"]
        record["native_body_metrics_before"] = a.bodies()
        initial_ids = set(a.ids)
        name = "NIW4L same smooth branching outline with12mm axial depth"
        c.call("sketch_begin", {"name": name, "plane": {"type": "origin_plane", "plane": "xz"}})
        c.call("sketch_set_grid_snap", {"enabled": False})
        spline = c.call("sketch_add_spline", {"points": [{"x": x, "y": 123+z} for x, z in OUTLINE]})
        require(spline["sketch"]["entities"][-1]["points"] == [{"x": x, "y": 123+z} for x, z in OUTLINE], "Spline point mismatch")
        c.call("sketch_finish", {})
        c.call("solid_extrude", {"sketch_name": name, "profile_indices": [0], "operation": "new_body",
               "extent": {"type": "symmetric", "distance": 12}, "taper_angle_deg": 0,
               "flip": False, "target_body_ids": []})
        web = a.added()
        a.move(web, [0, 138, 0])
        a.combine(web, a.ring("NIW4L outer key-channel protection", 270, 238, 131, 145), "cut")
        a.combine(web, a.ring("NIW4L inner bearing-interface protection", 38, 0, 131, 145), "cut")
        record["single_web_native_metrics"] = next(b for b in a.bodies() if b["id"] == web)
        for old_section in deep["native_sections"]:
            widths = old_section["sampled_tangential_widths_mm"]
            record["native_sections"].append({"radial_X_mm": old_section["radial_X_mm"],
                "method": "Identical native spline control points and same radial trims as deep comparison; reuse its explicitly sampled CAD-tessellation widths, with12mm native extrusion depth.",
                "sampled_tangential_widths_mm": widths, "axial_depth_mm": 12,
                "sampled_rectangular_lateral_I_mm4": [w*12**3/12 for w in widths]})
        copies = []
        for i in range(1, 6):
            angle = i*math.pi/3
            c.call("solid_move_copy", {"body_ids": [web], "translation": {"x": 0, "y": 0, "z": 0},
                   "rotation": [0, math.sin(angle/2), 0, math.cos(angle/2)],
                   "pivot": {"x": 0, "y": 0, "z": 123}, "copy": True})
            copies.append(a.added())
        for body in [web]+copies:
            a.combine(core, body)
        print(json.dumps({"stage": "lighter_organic_ribs_joined"}), flush=True)
        after = a.bodies()
        record["native_body_metrics_after"] = after
        unchanged = []
        for old in record["native_body_metrics_before"]:
            if old["id"] == core:
                continue
            require(next(b for b in after if b["id"] == old["id"]) == old, "Another native body metric changed")
            unchanged.append(old["id"])
        by_id = {r["body_id"]: r for r in occurrences(c, set(a.parts.values())|{prior["candidate_frame_body_id"]})}
        old_pairs = {(r["first_name"], r["second_name"]): r["pair"] for r in internal["exact_pairs"]}
        for name, body in [*a.parts.items(), ("candidate-frame", prior["candidate_frame_body_id"])]:
            if body == core:
                continue
            row = query(c, by_id[core], by_id[body])
            row.update(other_name=name, other_body_id=body)
            pair = row["pair"]
            require(not pair["interfering"] and pair["overlap_volume_mm3"] == 0, "Light prototype component collision:"+name)
            intentional = old_pairs[("wheel-core", name)]["minimum_clearance_mm"] == 0 and pair["minimum_clearance_mm"] == 0
            row["intentional_donor_contact"] = intentional
            require(pair["minimum_clearance_mm"] >= 0.01 or intentional, "Unexplained light prototype contact")
            record["focused_native_pairs"].append(row)
            checkpoint()
            print(json.dumps({"stage": "light_focused_pair", "other": name, "distance_mm": pair["minimum_clearance_mm"]}), flush=True)
        c.call("cad_set_document_name", {"name": "Roller-300 NIW4 lighter organic prototype - load qualification HOLD"})
        for name, camera, visible in [
            ("10 NIW4L lighter organic rotor inboard", [280, -420, 300], [core]),
            ("11 NIW4L lighter organic wheel assembly", [330, 440, 300], list(a.parts.values())),
            ("12 NIW4L existing hub and deeper roots", [180, -220, 200], [core, 61, 85, 86]),
        ]:
            c.call("upsert_named_view", {"name": name, "camera": {"position": camera, "target": [0, 132, 123], "up": [0, 0, 1]}, "visible_body_ids": visible})
        model = save_native(c, DEST)
        for key in GEOMETRY_TABLES:
            require(model[key][:len(original[key])] == original[key], "Changed donor geometry prefix:"+key)
        extra = model["body_features"][len(original["body_features"]):]
        for feature in extra:
            if feature["type"] == "combine":
                require(feature["target_body_id"] == core or feature["target_body_id"] not in initial_ids, "Another original body was a native Boolean target")
                require(not initial_ids.intersection(feature["tool_body_ids"]), "Another original body was consumed")
            elif feature["type"] == "move_copy":
                require(not initial_ids.intersection(feature["body_ids"]), "An original body was moved")
            else:
                require(False, "Unexpected appended native operation")
        require(model["views"][:len(original["views"])] == original["views"], "Donor views changed")
        require(all(f["status"]["state"] == "ok" for f in model["document"]["history"]["features"]), "Light native replay error")
        record.update(native_operations=extra, geometry_mutation_scope_original_body_ids=[core],
                      other_original_body_metrics_preserved_exactly=unchanged,
                      source_views_preserved_exactly=True, native_error_count=0,
                      native_feature_count=len(model["document"]["history"]["features"]),
                      native_project={**binding(DEST), "bytes": DEST.stat().st_size},
                      added_named_views=[v["name"] for v in model["views"][len(original["views"]):]])
        _, data = find_base64(c.call("solid_export_stl", {"body_ids": [core], "scope": "definition", "linear_deflection": 0.03, "angular_deflection": 0.15}))
        write_bounded(STL, data)
        mesh = mesh_review(data)
        require(mesh["connected_components"] == 1 and mesh["boundary_edge_count"] == 0 and mesh["nonmanifold_edge_count"] == 0, "Light STL is not one closed manifold")
        record["rotor_STL"] = {**binding(STL), "bytes": len(data), "mesh_review": mesh}
    record["donor_rotor_STL"] = deep["donor_rotor_STL"]
    record["approximate_added_solid_volume_mm3"] = mesh["absolute_signed_mesh_volume_mm3"]-deep["donor_rotor_STL"]["mesh_review"]["absolute_signed_mesh_volume_mm3"]
    axial = dict(deep["chassis_added_material_axial_screen"])
    axial.update(added_left_Y_interval_mm=[132, 144], added_right_Y_interval_mm=[-144, -132],
                 left_conservative_axial_gap_mm=132-axial["source_obstacle_max_Y_mm"]-0.2,
                 right_conservative_axial_gap_mm=axial["source_obstacle_min_Y_mm"]+132-0.2)
    require(axial["left_conservative_axial_gap_mm"] >= 0.01 and axial["right_conservative_axial_gap_mm"] >= 0.01, "Added material axial screen failed")
    record["chassis_added_material_axial_screen"] = axial
    for item in record["inputs"].values():
        require(sha(ROOT/item["path"]) == item["sha256"], "Pinned light-prototype source changed")
    record.update(run_complete=True, status="LIGHTER NATIVE GEOMETRIC PROTOTYPE COMPLETE; loads, physical fit and quietness HOLD",
                  canonical_saved_file_unchanged=True, previous_models_and_proofs_unchanged=True,
                  native_output_bytes=byte_count(NATIVE), study_output_bytes=byte_count(OUT))
    checkpoint()
    print(json.dumps({"stage": "light_complete", "native_project": record["native_project"], "rotor_STL": record["rotor_STL"],
                      "added_solid_volume_mm3": record["approximate_added_solid_volume_mm3"]}), flush=True)


if __name__ == "__main__":
    main()
