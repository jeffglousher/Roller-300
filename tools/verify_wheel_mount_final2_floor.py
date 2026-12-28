"""Independent saved-project replay, closed export and material-floor inspection.

Native annulus-minus-spindle differences must be literally empty. A boundary
distance or zero reported interference volume is not a containment certificate.
No project, mesh, shared runtime or GUI is saved or changed by this inspection.
"""
from __future__ import annotations
import hashlib
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from verify_wheel_mount import ROOT, STUDY, SOURCE, SOURCE_SHA, CANONICAL, CANONICAL_SHA, sha, bind, model
from native_cad_client import NativeCadClient, DEFAULT_EXECUTABLE, find_base64
from inspect_wheel_mount_local import Inspector
from refine_indoor_wheel import cylinder_z
from finish_organic_wheel_hardware import compact_native_stl
from design_organic_wheel import mesh_review
from validate_frame_adjustment import geometry_record

CANDIDATE = STUDY / "native/Roller-300-NM1-wheel-mount-final2.limo"
EXPECTED = "9d8365d85b70d7030a7da85fae603c1d7e9c99178b50b5ee0602002419e78c10"
OUTPUT = STUDY / "verification-final2-floor.json"


def main():
    assert not OUTPUT.exists(), "Preserve previous inspection"
    assert sha(CANDIDATE) == EXPECTED and sha(SOURCE) == SOURCE_SHA and sha(CANONICAL) == CANONICAL_SHA
    text, saved = model(CANDIDATE)
    manifest_path = DEFAULT_EXECUTABLE.parent / "runtime-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert all(sha(DEFAULT_EXECUTABLE.parent / p["path"]) == p["sha256"] for p in manifest["payload"])
    dependencies = [Path(__file__), ROOT / "tools/verify_wheel_mount.py", ROOT / "tools/native_cad_client.py",
                    ROOT / "tools/inspect_wheel_mount_local.py", ROOT / "tools/refine_indoor_wheel.py",
                    ROOT / "tools/finish_organic_wheel_hardware.py", ROOT / "tools/design_organic_wheel.py",
                    ROOT / "tools/validate_frame_adjustment.py"]
    r = {"schema_version": 1, "run_complete": False, "status": "IN PROGRESS",
         "method": "Independent installed CAD saved final2 replay/export; native material annulus minus spindle must have literal empty faces and edges. Temporary native primitives only; no save or GUI.",
         "inputs": {"candidate": bind(CANDIDATE), "R2": bind(SOURCE), "canonical": bind(CANONICAL),
                    "earlier_inspection": bind(STUDY / "verification-final2-native.json"),
                    "helpers": [bind(p) for p in dependencies]},
         "runtime": {"executable_sha256": sha(DEFAULT_EXECUTABLE), "manifest_sha256": sha(manifest_path),
                     "payload_hashes_verified": len(manifest["payload"])},
         "floor_material_probes": [], "physical_fit_qualified": False, "strength_qualified": False}

    def save():
        data = (json.dumps(r, indent=2) + "\n").encode()
        assert len(data) < 256 * 1024
        total = sum(p.stat().st_size for p in STUDY.rglob("*") if p.is_file() and p != OUTPUT)
        assert total + len(data) <= 32 * 1024 * 1024
        OUTPUT.write_bytes(data)

    save()
    try:
        with NativeCadClient(timeout_seconds=240) as c:
            print("Independent saved final2 replay", flush=True)
            loaded = c.call("cad_load_project_model", {"model_json": text})
            r["replay_error_count"] = len(loaded["scene"]["errors"])
            r["replayed_features"] = len(loaded["document"]["features"])
            r["saved_view_count"] = len(saved["views"])
            save()
            assert r["replay_error_count"] == 0 and r["replayed_features"] == 956 and r["saved_view_count"] == 19
            _, raw = find_base64(c.call("solid_export_stl", {"body_ids": [137], "scope": "definition",
                                     "linear_deflection": .03, "angular_deflection": .15}))
            binary, serialization = compact_native_stl(raw)
            review = mesh_review(binary)
            r["independent_spindle_export"] = {"body_id": 137, "native_payload_sha256": hashlib.sha256(raw).hexdigest(),
                "binary_sha256": hashlib.sha256(binary).hexdigest(), "mesh_review": review,
                "serialization_geometry_proof": serialization}
            save()
            assert review["connected_components"] == 1 and review["boundary_edge_count"] == 0 and review["nonmanifold_edge_count"] == 0
            print("Independent closed export passed", flush=True)
            a = Inspector(c)
            a.ids = {b["id"] for b in a.bodies()}
            for x in [-19, 19]:
                for y in [57.5, 92.5]:
                    label = f"VERIFY final2 floor X{x} Y{y}"
                    witness = cylinder_z(a, label, 12, 50.001, 54.499, x, y)
                    bore = cylinder_z(a, label + " bore margin", 4.5, 49.9, 54.6, x, y)
                    a.combine(witness, bore, "cut")
                    area = math.pi * (36 - 2.25**2)
                    max_y = y + 6
                    if y == 92.5:
                        a.combine(witness, a.box(label + " unsupported end exclusion", [-40, 97.999, 49.9], [80, 10, 4.7]), "cut")
                        d = 97.999 - y
                        area -= 36 * math.acos(d / 6) - d * math.sqrt(36 - d*d)
                        max_y = 97.999
                    metric = next(b for b in a.bodies() if b["id"] == witness)
                    expected = [[x-6, y-6, 50.001], [x+6, max_y, 54.499]]
                    row = {"center_XY_mm": [x,y], "material_body_id": witness,
                           "annulus_OD_ID_mm": [12,4.5], "Z_mm": [50.001,54.499],
                           "outer_cap_excluded_at_Y_mm": 97.999 if y == 92.5 else None,
                           "ideal_planar_probe_area_mm2": area, "expected_bbox_mm": expected,
                           "actual_native_bbox_mm": [metric["bbox_min"],metric["bbox_max"]],
                           "mesh_bbox_tolerance_mm": .02,
                           "bbox_note": "Native compare reports tessellated bounds; clipped circle X extrema may fall between mesh vertices. Native construction/history fixes exact dimensions; 0.02mm bounds tolerance is below the 0.03mm export deflection.", "accepted": False}
                    r["floor_material_probes"].append(row)
                    save()
                    assert all(abs(v-expected[i][j]) < .02 for i,corner in enumerate(row["actual_native_bbox_mm"]) for j,v in enumerate(corner))
                    args = {"target_body_id": witness, "tool_body_ids": [137], "operation": "cut", "keep_tools": True}
                    result = c.call("solid_combine", args)
                    g = geometry_record(result, witness)
                    assert g is not None, "Native cut result omitted BRep topology"
                    row["difference_arguments"] = args
                    row["native_topology_counts"] = {"faces":len(g["faces"]),"edges":len(g["edges"])}
                    row["raw_native_topology"] = {"faces":g["faces"] if not g["faces"] else "NONEMPTY",
                                                  "edges":g["edges"] if not g["edges"] else "NONEMPTY"}
                    save()
                    assert g["faces"] == [] and g["edges"] == [], "Missing material beneath washer"
                    row["accepted"] = True
                    save()
                    print(f"Native continuous foot floor proved X{x} Y{y}", flush=True)
            assert c.call("cad_compare_solids", {})["error_count"] == 0
            value = c.call("cad_project_model", {})
            current = json.loads(value["value"])
            if isinstance(current,dict) and isinstance(current.get("model_json"),str):
                current = json.loads(current["model_json"])
            assert current["views"] == saved["views"]
            assert current["document"]["history"]["features"][:956] == saved["document"]["history"]["features"]
            r["native_inspection_suffix"] = current["body_features"][len(saved["body_features"]):]
            r["source_history_prefix_and_views_preserved"] = True
        assert sha(CANDIDATE) == EXPECTED and sha(SOURCE) == SOURCE_SHA and sha(CANONICAL) == CANONICAL_SHA
        r.update(run_complete=True,status="PASS saved final2 replay, closed spindle export and four continuous supported washer-floor material probes; physical fit and strength unqualified",
                 source_files_unchanged=True,owned_helper_closed=True)
        save()
    except Exception as error:
        r.update(run_complete=False,status="INSPECTION FAILED; no complete acceptance claim",error=str(error))
        save()
        raise


if __name__ == "__main__":
    main()
