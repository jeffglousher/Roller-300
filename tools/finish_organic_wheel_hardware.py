"""Native final pocket rebuild for the one lighter organic wheel prototype.

Old snap-distorted pockets are filled locally before true enlarged hex cells
are cut. The7fresh void witnesses and9module/frame pairs are kept as native
evidence. STL binary serialization preserves the native float32 vertex payload.
"""
import io
import json
import math
from pathlib import Path
import struct
import zipfile

import design_organic_wheel as common
from design_organic_wheel import (ROOT, OLD, OUT, NATIVE, NativeCadClient,
    PrototypeAuthor, sha, binding, save_native, write_bounded, mesh_review,
    byte_count, require, find_base64, occurrences, query, GEOMETRY_TABLES)
from restore_organic_wheel_hardware import hex_prism
from native_stl_payload import payload, compare

REPORT = OUT/"native-organic-light-R2-prototype.json"
SOURCE_REPORT = OUT/"native-organic-light-prototype.json"
DEST = NATIVE/"NIW4-organic-light-R2-prototype.limo"
WITNESS = NATIVE/"NIW4-organic-light-R2-void-witness.limo"
STL = NATIVE/"NIW4-organic-light-R2-rotor.stl"
EXPORT_ZIP = NATIVE/"NIW4-organic-light-R2-native-export.zip"


def compact_native_stl(data):
    native = payload(data)
    vertices = native["vertex_bytes"]
    count = native["triangle_count"]
    result = bytearray(b"Native CAD triangles; binary serialization without geometry changes".ljust(80, b" "))
    result.extend(struct.pack("<I", count))
    for i, normal in enumerate(native["normals"]):
        result.extend(struct.pack("<3f", *normal))
        result.extend(vertices[i*36:(i+1)*36])
        result.extend(b"\0\0")
    proof = compare(bytes(result), data)
    require(proof["ordered_float32_vertices_match"] is True, "STL serialization changed native geometry")
    return bytes(result), proof


def main():
    require(not REPORT.exists() and not DEST.exists(), "Do not rerun final native authoring")
    common.NATIVE_BUDGET = 32*1024*1024
    source_record = json.loads(SOURCE_REPORT.read_text(encoding="utf-8"))
    source = ROOT/source_record["native_project"]["path"]
    with zipfile.ZipFile(source) as z:
        text = z.read("model.json").decode()
    original = json.loads(text)
    donor_path = OLD/"native/Roller-300-indoor-wheel-NIW3-R1.limo"
    with zipfile.ZipFile(donor_path) as z:
        donor = json.loads(z.read("model.json"))
    internal = json.loads((OLD/"native-validation.json").read_text(encoding="utf-8"))
    defects = []
    for s in donor["sketches"]:
        if s["name"] in ("NIW1 bearing cap nut 2", "NIW1 bearing cap nut 3"):
            defects.append({"source_sketch_feature_id": s["feature_id"], "name": s["name"],
                "actual_native_points_XZ_mm": [v["position"] for _, v in s["snapshot"]["entities"] if v["type"] == "point"]})
    record = {"schema_version": 1, "revision": "NIW4-organic-light-R2-prototype", "run_complete": False,
        "status": "IN PROGRESS: local pocket rebuild", "owner": "Roller-300",
        "native_output_budget_bytes": 32*1024*1024, "new_study_budget_bytes": 64*1024*1024,
        "inputs": {"source_light_record": binding(SOURCE_REPORT), "source_light_native": source_record["native_project"],
                   "donor_native": binding(donor_path), "donor_internal_validation": binding(OLD/"native-validation.json"),
                   "canonical": binding(ROOT/"Roller-300.nbcad"), "authoring_tool": binding(Path(__file__)),
                   "shared_helper": binding(ROOT/"tools/design_organic_wheel.py"),
                   "native_hex_helper": binding(ROOT/"tools/restore_organic_wheel_hardware.py")},
        "parts": source_record["parts"], "native_build": source_record["native_build"],
        "physical_fit_qualified": False, "strength_qualified": False, "silent_behavior_qualified": False,
        "known_load_limit_kg": None, "FEA_performed": False,
        "inherited_native_pocket_defects": defects,
        "correction_reason": "The organic roots refilled existing cap screw/nut voids. Actual inherited nut2/3 polygons are also snap-distorted, so subtraction alone leaves overcut lobes. Three local diameter13mm bosses rebuild those regions, then trueAF6.05 pockets and exact screw bores are cut. This is the final hardware correction to the same12mm light geometry, not another strength variant.",
        "previous_export_failure": "The first exact-nominal restoration saved a native model but native STL topology export rejected two vertex identities8.5634e-7mm apart atY132 in nut2. That failed model and witness are retained; neither was sliced as final geometry.",
        "boss_repair": {"diameter_mm": 13, "center_radius_mm": 25, "Y_interval_mm": [131.9, 135.8],
                        "minimum_global_radius_mm": 18.5, "protected_shoulder_opening_radius_mm": 17.5,
                        "outboard_bearing_seat_starts_Y_mm": 137},
        "nut_pocket": {"across_flats_mm": 6.05, "previous_intended_across_flats_mm": 6,
                       "Y_interval_mm": [131.85, 135.85], "nominal_AF6_design_witness_per_flat_clearance_mm": 0.025,
                       "geometry_is_hexagonal_for_antirotation": True, "received_fit_qualified": False},
        "focused_native_pairs": [], "void_witness_pairs": [], "repair_operations": [],
        "native_sections": source_record["native_sections"]}

    def checkpoint():
        raw = (json.dumps(record, indent=2, ensure_ascii=False)+"\n").encode()
        require(len(raw) < 1024*1024, "Final native proof budget")
        REPORT.write_bytes(raw)

    checkpoint()
    with NativeCadClient(timeout_seconds=180) as c:
        loaded = c.call("cad_load_project_model", {"model_json": text})
        require(not loaded["scene"]["errors"], "Light source replay error")
        a = PrototypeAuthor(c)
        a.ids = {b["id"] for b in a.bodies()}
        core = source_record["parts"]["wheel-core"]
        initial = a.bodies()
        centers = [(25*math.cos(i*2*math.pi/3), 123-25*math.sin(i*2*math.pi/3)) for i in range(3)]
        for i, (x, z) in enumerate(centers):
            boss = a.ring(f"NIW4L-R2 rebuild local cap-nut boss {i+1}", 13, 0, 131.9, 135.8, center=(x, z))
            a.combine(core, boss)
            bore = a.ring(f"NIW4L-R2 cap screw bore {i+1}", 3.4, 0, 130, 144.1, center=(x, z))
            a.combine(core, bore, "cut")
            pocket = hex_prism(a, f"NIW4L-R2 trueAF6.05 cap nut cell {i+1}", 6.05, 131.85, 135.85, x, z)
            a.combine(core, pocket, "cut")
            record["repair_operations"].append({"index": i+1, "center_XZ_mm": [x, z],
                "boss_tool_body_id": boss, "bore_tool_body_id": bore, "hex_tool_body_id": pocket})
            checkpoint()
            print(json.dumps({"stage": "local_cap_pocket_rebuilt", "index": i+1}), flush=True)
        recess = a.ring("NIW4L-R2 cap seating recess", 60.4, 0, 144, 147.3)
        a.combine(core, recess, "cut")
        record["cap_recess_tool_body_id"] = recess
        after = a.bodies()
        require({b["id"] for b in initial} == {b["id"] for b in after}, "Unexpected physical body roster")
        require(all(next(b for b in after if b["id"] == old["id"]) == old for old in initial if old["id"] != core), "Another part changed")
        record["native_body_metrics_after"] = after
        by = {v["body_id"]: v for v in occurrences(c, {b["id"] for b in after})}
        old_pairs = {(v["first_name"], v["second_name"]): v["pair"] for v in internal["exact_pairs"]}
        for name, body in [*source_record["parts"].items(), ("candidate-frame", 96)]:
            if body == core:
                continue
            q = query(c, by[core], by[body])
            p = q["pair"]
            allowed = old_pairs[("wheel-core", name)]["minimum_clearance_mm"] == 0 and p["minimum_clearance_mm"] == 0
            record["focused_native_pairs"].append({"other_name": name, "other_body_id": body,
                "native_query": q, "intentional_donor_contact": allowed})
            checkpoint()
            require(not p["interfering"] and p["overlap_volume_mm3"] == 0 and (p["minimum_clearance_mm"] >= 0.01 or allowed), "Focused final native pair failed:"+name)
            print(json.dumps({"stage": "final_pair_clear", "other": name, "distance_mm": p["minimum_clearance_mm"]}), flush=True)
        c.call("cad_set_document_name", {"name": "Roller-300 NIW4 lighter organic R2 - rebuilt hardware pockets - load HOLD"})
        for name, camera, bodies in [
            ("13 NIW4L-R2 corrected organic rotor inboard", [280, -420, 300], [core]),
            ("14 NIW4L-R2 corrected wheel assembly", [330, 440, 300], list(source_record["parts"].values())),
            ("15 NIW4L-R2 rebuilt cap hardware roots", [150, -200, 200], [core, 75]),
        ]:
            c.call("upsert_named_view", {"name": name, "camera": {"position": camera, "target": [0, 132, 123], "up": [0, 0, 1]}, "visible_body_ids": bodies})
        clean_payload = c.call("cad_project_model", {})["value"]
        # Keep native witness solids in a separate proof archive. Restoring the
        # prior complete native payload avoids redundant coincident cuts merely
        # to remove tooling from the final physical-part model.
        witnesses = []
        for i, (x, z) in enumerate(centers):
            bore = a.ring(f"WITNESS nominalD3.4 cap screw space {i+1}", 3.4, 0, 130, 144.1, center=(x, z))
            witnesses.append({"role": "screw-bore", "index": i+1, "body_id": bore, "kind": "cylinder", "diameter_mm": 3.4,
                              "center_XZ_mm": [x, z], "Y_interval_mm": [130, 144.1]})
            cell = hex_prism(a, f"WITNESS nominalAF6 cap nut space {i+1}", 6, 131.9, 135.8, x, z)
            witnesses.append({"role": "nut-cell", "index": i+1, "body_id": cell, "kind": "hexagonal-prism", "across_flats_mm": 6,
                              "center_XZ_mm": [x, z], "Y_interval_mm": [131.9, 135.8]})
        recess_witness = a.ring("WITNESS bearing-cap seating space", 60.4, 0, 144, 147.3)
        witnesses.append({"role": "bearing-cap-recess", "body_id": recess_witness, "kind": "cylinder", "diameter_mm": 60.4,
                          "center_XZ_mm": [0, 123], "Y_interval_mm": [144, 147.3]})
        boxes = {b["id"]: b for b in a.bodies()}
        by = {v["body_id"]: v for v in occurrences(c, {core}|{w["body_id"] for w in witnesses})}
        for witness in witnesses:
            q = query(c, by[core], by[witness["body_id"]])
            p = q["pair"]
            record["void_witness_pairs"].append({"witness": witness, "native_query": q,
                "native_witness_body_metrics": boxes[witness["body_id"]]})
            checkpoint()
            require(not p["interfering"] and p["overlap_volume_mm3"] == 0, "Final hardware void is obstructed")
            require(abs(math.dist(p["closest_point_a"], p["closest_point_b"])-p["minimum_clearance_mm"]) < 0.0001, "Void point-distance mismatch")
            for suffix in ("a", "b"):
                bm, point = boxes[p["body_"+suffix]], p["closest_point_"+suffix]
                require(all(bm["bbox_min"][j]-0.2 <= point[j] <= bm["bbox_max"][j]+0.2 for j in range(3)), "Void witness point outside body bounds")
            print(json.dumps({"stage": "final_void_clear", "role": witness["role"], "index": witness.get("index"), "distance_mm": p["minimum_clearance_mm"]}), flush=True)
        save_native(c, WITNESS)
        record["native_void_witness_project"] = {**binding(WITNESS), "bytes": WITNESS.stat().st_size,
            "witnesses_are_construction_tools_not_installed_parts": True}
        restored = c.call("cad_load_project_model", {"model_json": clean_payload})
        require(not restored["scene"]["errors"], "Clean native checkpoint replay failed")
        final = save_native(c, DEST)
        for key in GEOMETRY_TABLES:
            require(final[key][:len(original[key])] == original[key], "Changed source native history:"+key)
        require(final["views"][:len(original["views"])] == original["views"], "Source views changed")
        require(all(f["status"]["state"] == "ok" for f in final["document"]["history"]["features"]), "Final replay error")
        record.update(native_operations=final["body_features"][len(original["body_features"]):],
            source_views_preserved_exactly=True, native_error_count=0,
            native_feature_count=len(final["document"]["history"]["features"]),
            native_project={**binding(DEST), "bytes": DEST.stat().st_size},
            added_named_views=[v["name"] for v in final["views"][len(original["views"]):]])
        checkpoint()
        _, native_export = find_base64(c.call("solid_export_stl", {"body_ids": [core], "scope": "definition", "linear_deflection": 0.03, "angular_deflection": 0.15}))
        binary, serialization_proof = compact_native_stl(native_export)
        stream = io.BytesIO()
        member = "native-ASCII-export.stl"
        with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr(member, native_export)
        write_bounded(EXPORT_ZIP, stream.getvalue())
        write_bounded(STL, binary)
        mesh = mesh_review(binary)
        require(mesh["connected_components"] == 1 and mesh["boundary_edge_count"] == 0 and mesh["nonmanifold_edge_count"] == 0, "Final rotor is not one closed manifold")
        record["native_STL_export_evidence"] = {**binding(EXPORT_ZIP), "member": member,
            "native_member_sha256": __import__("hashlib").sha256(native_export).hexdigest(),
            "native_member_bytes": len(native_export), "binary_serialization_geometry_proof": serialization_proof}
        record["rotor_STL"] = {**binding(STL), "bytes": len(binary), "mesh_review": mesh}
    axial = dict(source_record["chassis_added_material_axial_screen"])
    axial.update(added_left_Y_interval_mm=[131.9, 144], added_right_Y_interval_mm=[-144, -131.9],
                 left_conservative_axial_gap_mm=131.9-axial["source_obstacle_max_Y_mm"]-0.2,
                 right_conservative_axial_gap_mm=axial["source_obstacle_min_Y_mm"]+131.9-0.2)
    require(min(axial["left_conservative_axial_gap_mm"], axial["right_conservative_axial_gap_mm"]) >= 0.01, "Final axial screen failed")
    record["chassis_added_material_axial_screen"] = axial
    record["approximate_added_solid_volume_mm3"] = mesh["absolute_signed_mesh_volume_mm3"]-source_record["donor_rotor_STL"]["mesh_review"]["absolute_signed_mesh_volume_mm3"]
    for item in record["inputs"].values():
        require(sha(ROOT/item["path"]) == item["sha256"], "Pinned source changed")
    record.update(run_complete=True, status="FINAL LIGHTER ORGANIC GEOMETRIC PROTOTYPE COMPLETE; loads, physical fit and quietness HOLD",
        design_hardware_voids_qualified=True, canonical_saved_file_unchanged=True,
        native_output_bytes=byte_count(NATIVE), study_output_bytes=byte_count(OUT))
    checkpoint()
    erratum = {"revision": "NIW4-hardware-fit-erratum", "finding": record["correction_reason"],
        "deep_initial_comparison": binding(OUT/"native-organic-prototype.json"),
        "light_initial_comparison": binding(SOURCE_REPORT), "deep_hardware_fit_qualified": False,
        "light_initial_hardware_fit_qualified": False, "final_corrected_record": binding(REPORT),
        "action": "Use only the corrected lighterR2 rotor for current slicing and native presentation. Earlier9component/frame checks did not qualify fastener voids. All historical NIW3/R1 models and proofs remain unchanged."}
    path = OUT/"prototype-hardware-fit-erratum.json"
    require(not path.exists(), "Do not overwrite erratum")
    path.write_text(json.dumps(erratum, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"stage": "final_corrected_light_complete", "native_project": record["native_project"],
        "rotor_STL": record["rotor_STL"], "added_solid_volume_mm3": record["approximate_added_solid_volume_mm3"]}), flush=True)


if __name__ == "__main__":
    main()
