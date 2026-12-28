"""Restore fitted bearing-cap voids in the lighter organic prototype natively.

The first deep/light comparisons are retained as rejected hardware-fit evidence.
This correction is subtractive and creates a new final file; it never overwrites
those comparisons or historical NIW3/R1 models. Void probes are actual CAD solids.
"""
import json
import math
from pathlib import Path
import zipfile

import design_organic_wheel as common
from design_organic_wheel import (ROOT, OLD, OUT, NATIVE, NativeCadClient,
    PrototypeAuthor, sha, binding, save_native, write_bounded, mesh_review,
    byte_count, require, find_base64, occurrences, query, GEOMETRY_TABLES)

SOURCE_REPORT = OUT/"native-organic-light-prototype.json"
REPORT = OUT/"native-organic-light-R1-prototype.json"
DEST = NATIVE/"NIW4-organic-light-R1-prototype.limo"
WITNESS = NATIVE/"NIW4-organic-light-R1-void-witness.limo"
STL = NATIVE/"NIW4-organic-light-R1-rotor.stl"


def hex_prism(a, name, af, lo, hi, x, z):
    a.call("sketch_begin", {"name": name, "plane": {"type": "origin_plane", "plane": "xz"}})
    a.call("sketch_set_grid_snap", {"enabled": False})
    radius = af/math.sqrt(3)
    points = [{"x": radius*math.cos(i*math.pi/3), "y": radius*math.sin(i*math.pi/3)} for i in range(6)]
    for i in range(6):
        a.call("sketch_add_line_locked", {"from": points[i], "to_hint": points[(i+1)%6],
               "length_mm": radius, "angle_deg": (i*60+120)%360})
    a.call("sketch_finish", {})
    a.call("solid_extrude", {"sketch_name": name, "profile_indices": [0], "operation": "new_body",
           "extent": {"type": "symmetric", "distance": hi-lo}, "taper_angle_deg": 0,
           "flip": False, "target_body_ids": []})
    body = a.added()
    a.move(body, [x, (lo+hi)/2, z])
    return body


def main():
    require(not REPORT.exists() and not DEST.exists(), "Do not rerun this native correction")
    # Explicit owner authorization for the retained comparisons plus correction.
    common.NATIVE_BUDGET = 32*1024*1024
    baseline = json.loads(SOURCE_REPORT.read_text(encoding="utf-8"))
    source = ROOT/baseline["native_project"]["path"]
    require(baseline["run_complete"] and sha(source) == baseline["native_project"]["sha256"], "Light comparison changed")
    with zipfile.ZipFile(source) as z:
        text = z.read("model.json").decode()
    original = json.loads(text)
    record = {"schema_version": 1, "revision": "NIW4-organic-light-R1-prototype", "run_complete": False,
              "status": "IN PROGRESS: restoring bearing-cap hardware voids", "owner": "Roller-300",
              "native_output_budget_bytes": 32*1024*1024, "new_study_budget_bytes": 64*1024*1024,
              "inputs": {"source_light_record": binding(SOURCE_REPORT), "source_light_native": baseline["native_project"],
                         "deep_comparison_record": binding(OUT/"native-organic-prototype.json"),
                         "canonical": binding(ROOT/"Roller-300.nbcad"), "authoring_tool": binding(Path(__file__)),
                         "shared_helper": binding(ROOT/"tools/design_organic_wheel.py")},
              "parts": baseline["parts"], "native_build": baseline["native_build"],
              "physical_fit_qualified": False, "strength_qualified": False, "silent_behavior_qualified": False,
              "FEA_performed": False, "known_load_limit_kg": None,
              "correction_reason": "New roots refilled the three donorR25 bearing-cap screw bores and hex nut cells. The9module/frame pairs do not model actual screws/nuts and did not detect this. Both initial comparisons are rejected for hardware fit; this native subtraction restores the original fitted voids.",
              "void_witness_scope": "Actual native design-clearance cylinders/hexagonal prisms, not measured received hardware. Nominal zero-volume boundary contact with a void witness is expected; any positive overlap fails. No physical fit or strength qualification follows.",
              "restored_voids": [], "void_witness_pairs": [], "native_sections": baseline["native_sections"],
              "chassis_added_material_axial_screen": baseline["chassis_added_material_axial_screen"]}

    def checkpoint():
        data = (json.dumps(record, indent=2, ensure_ascii=False)+"\n").encode()
        require(len(data) < 1024*1024, "Correction JSON budget")
        REPORT.write_bytes(data)

    checkpoint()
    with NativeCadClient(timeout_seconds=180) as c:
        loaded = c.call("cad_load_project_model", {"model_json": text})
        require(not loaded["scene"]["errors"], "Native source replay error")
        a = PrototypeAuthor(c)
        a.ids = {b["id"] for b in a.bodies()}
        core = baseline["parts"]["wheel-core"]
        witnesses = []
        for index in range(3):
            angle = index*2*math.pi/3
            x, z = 25*math.cos(angle), 123-25*math.sin(angle)
            for kind in ("screw-bore", "nut-cell"):
                label = f"NIW4L-R1 restore bearing-cap {kind} {index+1}"
                if kind == "screw-bore":
                    tool = a.ring(label, 3.4, 0, 130, 144.1, center=(x, z))
                    geometry = {"kind": "cylinder", "diameter_mm": 3.4, "Y_interval_mm": [130, 144.1]}
                else:
                    tool = hex_prism(a, label, 6, 131.9, 135.8, x, z)
                    geometry = {"kind": "hexagonal-prism", "across_flats_mm": 6, "Y_interval_mm": [131.9, 135.8]}
                by = {v["body_id"]: v for v in occurrences(c, {core, tool})}
                before = query(c, by[core], by[tool])
                # Different witness body identity avoids reusing the before-cut
                # core/tool pair in the exact-distance cache.
                c.call("solid_move_copy", {"body_ids": [tool], "translation": {"x": 0, "y": 0, "z": 0},
                       "rotation": [0, 0, 0, 1], "pivot": {"x": 0, "y": 0, "z": 123}, "copy": True})
                witness = a.added()
                a.combine(core, tool, "cut")
                row = {"index": index+1, "role": kind, "center_XZ_mm": [x, z], **geometry,
                       "cut_tool_body_id": tool, "identity_copy_witness_body_id": witness,
                       "native_before_restoration_query": before}
                record["restored_voids"].append(row)
                witnesses.append((row, witness))
                checkpoint()
                print(json.dumps({"stage": "hardware_void_restored", "role": kind, "index": index+1,
                                  "previous_overlap_mm3": before["pair"]["overlap_volume_mm3"]}), flush=True)
        recess = a.ring("NIW4L-R1 restore bearing-cap seating recess", 60.4, 0, 144, 147.3)
        c.call("solid_move_copy", {"body_ids": [recess], "translation": {"x": 0, "y": 0, "z": 0},
               "rotation": [0, 0, 0, 1], "pivot": {"x": 0, "y": 0, "z": 123}, "copy": True})
        witness = a.added()
        a.combine(core, recess, "cut")
        row = {"role": "bearing-cap-recess", "kind": "cylinder", "center_XZ_mm": [0, 123],
               "diameter_mm": 60.4, "Y_interval_mm": [144, 147.3], "cut_tool_body_id": recess,
               "identity_copy_witness_body_id": witness}
        record["restored_voids"].append(row)
        witnesses.append((row, witness))
        by = {v["body_id"]: v for v in occurrences(c, {core}|{w for _, w in witnesses})}
        boxes = {b["id"]: b for b in a.bodies()}
        for definition, witness in witnesses:
            q = query(c, by[core], by[witness])
            p = q["pair"]
            row = {"role": definition["role"], "index": definition.get("index"), "witness_body_id": witness,
                   "native_query": q, "native_witness_body_metrics": boxes[witness]}
            record["void_witness_pairs"].append(row)
            checkpoint()
            require(not p["interfering"] and p["overlap_volume_mm3"] == 0, "Restored design void has positive native overlap")
            require(abs(math.dist(p["closest_point_a"], p["closest_point_b"])-p["minimum_clearance_mm"]) < 0.0001,
                    "Native void witness point-distance mismatch")
            for suffix in ("a", "b"):
                box, point = boxes[p["body_"+suffix]], p["closest_point_"+suffix]
                require(all(box["bbox_min"][i]-0.2 <= point[i] <= box["bbox_max"][i]+0.2 for i in range(3)), "Native void closest point outside body bounds")
            print(json.dumps({"stage": "hardware_void_witness_clear", "role": definition["role"], "index": definition.get("index"),
                              "overlap_mm3": p["overlap_volume_mm3"]}), flush=True)
        require(any(v["native_before_restoration_query"]["pair"]["overlap_volume_mm3"] > 0 for v in record["restored_voids"] if "native_before_restoration_query" in v),
                "Expected hardware finding was not measured")
        visible = list(baseline["parts"].values())
        c.call("cad_set_document_name", {"name": "Roller-300 NIW4 lighter organic R1 - hardware voids restored - load HOLD"})
        for name, camera, bodies in [
            ("13 NIW4L-R1 corrected organic rotor inboard", [280, -420, 300], [core]),
            ("14 NIW4L-R1 corrected wheel assembly", [330, 440, 300], visible),
            ("15 NIW4L-R1 roots and restored cap hardware", [150, -200, 200], [core, 75]),
        ]:
            c.call("upsert_named_view", {"name": name, "camera": {"position": camera, "target": [0, 132, 123], "up": [0, 0, 1]}, "visible_body_ids": bodies})
        witness_model = save_native(c, WITNESS)
        record["native_void_witness_project"] = {**binding(WITNESS), "bytes": WITNESS.stat().st_size,
            "source_native_project_sha256": baseline["native_project"]["sha256"],
            "witness_bodies_are_construction_tools_not_installed_parts": True}
        for _, witness in witnesses:
            a.combine(core, witness, "cut")
        final = save_native(c, DEST)
        for key in GEOMETRY_TABLES:
            require(final[key][:len(original[key])] == original[key], "Changed pre-correction history:"+key)
        require(final["views"][:len(original["views"])] == original["views"], "Changed source named views")
        require(all(f["status"]["state"] == "ok" for f in final["document"]["history"]["features"]), "Corrected native replay error")
        require({b["id"] for b in a.bodies()} == {b["id"] for b in baseline["native_body_metrics_before"]}, "Final construction tools were not consumed")
        record["native_operations"] = final["body_features"][len(original["body_features"]):]
        record["native_error_count"] = 0
        record["source_views_preserved_exactly"] = True
        record["native_feature_count"] = len(final["document"]["history"]["features"])
        record["added_named_views"] = [v["name"] for v in final["views"][len(original["views"]):]]
        record["native_project"] = {**binding(DEST), "bytes": DEST.stat().st_size}
        _, data = find_base64(c.call("solid_export_stl", {"body_ids": [core], "scope": "definition", "linear_deflection": 0.03, "angular_deflection": 0.15}))
        write_bounded(STL, data)
        mesh = mesh_review(data)
        require(mesh["connected_components"] == 1 and mesh["boundary_edge_count"] == 0 and mesh["nonmanifold_edge_count"] == 0, "Corrected STL is not one closed manifold")
        record["rotor_STL"] = {**binding(STL), "bytes": len(data), "mesh_review": mesh}
    for key in ("left_conservative_axial_gap_mm", "right_conservative_axial_gap_mm"):
        require(record["chassis_added_material_axial_screen"][key] >= 0.01, "Axial additive clearance failed")
    record["focused_native_pair_transfer"] = {"source_record": binding(SOURCE_REPORT), "source_pair_count": 9,
        "method": "Final geometry only subtracts the native restored voids from the light comparison. All9source component/frame nonpenetration results and clearance lower bounds therefore remain conservative. No new exact9-pair rerun is claimed.",
        "qualified": True}
    record["approximate_added_solid_volume_mm3"] = mesh["absolute_signed_mesh_volume_mm3"]-baseline["donor_rotor_STL"]["mesh_review"]["absolute_signed_mesh_volume_mm3"]
    for item in record["inputs"].values():
        require(sha(ROOT/item["path"]) == item["sha256"], "Pinned correction source changed")
    record.update(run_complete=True, status="CORRECTED LIGHTER NATIVE PROTOTYPE COMPLETE; design voids restored; physical load/fit/quietness HOLD",
                  design_hardware_voids_qualified=True, canonical_saved_file_unchanged=True,
                  native_output_bytes=byte_count(NATIVE), study_output_bytes=byte_count(OUT))
    checkpoint()
    rejection = {"revision": "NIW4-hardware-fit-erratum", "record_kind": "Retained rejected initial geometry",
        "finding": record["correction_reason"], "deep_initial_comparison": binding(OUT/"native-organic-prototype.json"),
        "light_initial_comparison": binding(SOURCE_REPORT), "deep_hardware_fit_qualified": False,
        "light_initial_hardware_fit_qualified": False, "final_corrected_record": binding(REPORT),
        "action": "Use only the corrected lighterR1 rotor for current slicing and native presentation. Initial component/frame pairs remain true but do not qualify fastener voids. No historical model or proof was changed."}
    erratum = OUT/"prototype-hardware-fit-erratum.json"
    require(not erratum.exists(), "Erratum already exists")
    erratum.write_text(json.dumps(rejection, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"stage": "corrected_light_complete", "native_project": record["native_project"],
                      "rotor_STL": record["rotor_STL"], "added_solid_volume_mm3": record["approximate_added_solid_volume_mm3"]}), flush=True)


if __name__ == "__main__":
    main()
