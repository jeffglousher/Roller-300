"""Independent saved NM1 replay, spindle export and continuous foot-floor probes.

Temporary native annular solids inspect material beneath the upper washers.
They never alter or save the source model or route to a desktop session.
"""
from __future__ import annotations

import argparse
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
from check_battery_corridors import occurrences, query
from finish_organic_wheel_hardware import compact_native_stl
from design_organic_wheel import mesh_review

GEOMETRY = ["sketches", "extrudes", "revolves", "sweeps", "lofts", "ribs", "fillets",
            "chamfers", "holes", "datum_planes", "body_features"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--spindle-body", required=True, type=int)
    args = parser.parse_args()
    candidate = args.candidate.resolve()
    assert candidate.is_relative_to(STUDY.resolve()) and sha(candidate) == args.sha256
    assert sha(SOURCE) == SOURCE_SHA and sha(CANONICAL) == CANONICAL_SHA
    output = STUDY / "verification-final-native.json"
    assert not output.exists(), "Preserve retained verification"
    text, saved = model(candidate)
    _, donor = model(SOURCE)
    assert all(view in saved["views"] for view in donor["views"])
    manifest_path = DEFAULT_EXECUTABLE.parent / "runtime-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert all(sha(DEFAULT_EXECUTABLE.parent / row["path"]) == row["sha256"] for row in manifest["payload"])
    dependencies = [Path(__file__), ROOT / "tools/verify_wheel_mount.py",
                    ROOT / "tools/native_cad_client.py", ROOT / "tools/inspect_wheel_mount_local.py",
                    ROOT / "tools/refine_indoor_wheel.py", ROOT / "tools/check_battery_corridors.py",
                    ROOT / "tools/finish_organic_wheel_hardware.py", ROOT / "tools/design_organic_wheel.py"]
    record = {"schema_version": 1, "run_complete": False, "status": "IN PROGRESS",
              "method": "Independent installed native CAD replay/export and exact overlap-volume containment of temporary annular floor witnesses; owned headless helper only.",
              "inputs": {"candidate": bind(candidate), "donor": bind(SOURCE), "canonical": bind(CANONICAL),
                         "helpers": [bind(p) for p in dependencies]},
              "runtime": {"executable_sha256": sha(DEFAULT_EXECUTABLE),
                          "manifest_sha256": sha(manifest_path), "payload_hashes_verified": len(manifest["payload"])},
              "physical_fit_qualified": False, "strength_qualified": False,
              "sections": [], "floor_material_witnesses": [], "independent_component_exports": []}

    def checkpoint():
        data = (json.dumps(record, indent=2) + "\n").encode("utf-8")
        assert len(data) < 512 * 1024
        total = sum(p.stat().st_size for p in STUDY.rglob("*") if p.is_file() and p != output)
        assert total + len(data) < 32 * 1024 * 1024
        output.write_bytes(data)

    checkpoint()
    try:
        with NativeCadClient(timeout_seconds=240) as client:
            print("Independent final native replay/export/floor inspection", flush=True)
            loaded = client.call("cad_load_project_model", {"model_json": text})
            assert not loaded["scene"]["errors"]
            record["replayed_features"] = len(loaded["document"]["features"])
            assert record["replayed_features"] == len(saved["document"]["history"]["features"])
            record["replay_error_count"] = 0
            metrics = client.call("cad_compare_solids", {})
            assert metrics["error_count"] == 0
            record["native_body_metrics"] = metrics["bodies"]
            for body in [args.spindle_body, 1, 71]:
                _, raw_stl = find_base64(client.call("solid_export_stl", {"body_ids": [body],
                    "scope": "definition", "linear_deflection": .03, "angular_deflection": .15}))
                binary, serialization = compact_native_stl(raw_stl)
                review = mesh_review(binary)
                assert review["connected_components"] == 1 and review["boundary_edge_count"] == 0 and review["nonmanifold_edge_count"] == 0
                record["independent_component_exports"].append({"body_id": body, "mesh_review": review,
                    "native_payload_sha256": hashlib.sha256(raw_stl).hexdigest(),
                    "binary_sha256": hashlib.sha256(binary).hexdigest(), "binary_bytes": len(binary),
                    "serialization_geometry_proof": serialization})
                checkpoint()
                print(f"Independent native closed export body{body}: {review['triangle_count']} triangles", flush=True)
            for row in [57.5, 92.5]:
                arguments = {"body_id": args.spindle_body, "plane": "xz", "offset_mm": row,
                             "deflection_mm": .01, "include_cutaway": False}
                record["sections"].append({"arguments": arguments,
                                           "result": client.call("solid_section_review", arguments)})
                checkpoint()
            a = Inspector(client)
            a.ids = {b["id"] for b in a.bodies()}
            for x in [-19, 19]:
                for row in [57.5, 92.5]:
                    label = f"VERIFY floor X{x} Y{row}"
                    witness = cylinder_z(a, label, 12, 50.001, 54.499, x, row)
                    bore = cylinder_z(a, label + " clearance", 4.5, 49.9, 54.6, x, row)
                    a.combine(witness, bore, "cut")
                    area = math.pi * (6**2 - 2.25**2)
                    if row == 92.5:
                        # Exclude the explicitly unsupported outer 0.5 mm cap,
                        # plus a 0.001 mm inspection margin at the bar end.
                        a.combine(witness, a.box(label + " end clip", [-40, 97.999, 49.9], [80, 10, 4.7]), "cut")
                        d = 97.999 - row
                        area -= 36 * math.acos(d / 6) - d * math.sqrt(36 - d*d)
                    expected = area * (54.499 - 50.001)
                    by = {v["body_id"]: v for v in occurrences(client, {witness, args.spindle_body})}
                    result = query(client, by[args.spindle_body], by[witness])
                    actual = result["pair"]["overlap_volume_mm3"]
                    assert result["pair"]["interfering"] and abs(actual - expected) < .05, (actual, expected)
                    record["floor_material_witnesses"].append({"center_xy_mm": [x, row],
                        "OD_mm": 12, "ID_mm": 4.5, "Z_interval_mm": [50.001, 54.499],
                        "outer_row_Y_limit_mm": 97.999 if row == 92.5 else None,
                        "analytical_witness_volume_mm3": expected,
                        "absolute_volume_tolerance_mm3": .05, "native_query": result})
                    checkpoint()
                    print(f"Native continuous floor witness {x}/{row}: {actual:.4f} mm3", flush=True)
            after = json.loads(client.call("cad_project_model", {})["value"])
            assert all(after[k][:len(saved[k])] == saved[k] for k in GEOMETRY)
            assert after["views"] == saved["views"]
            record["source_geometry_prefixes_and_views_unchanged"] = True
            record["saved_named_views"] = len(saved["views"])
            record["all_donor_views_preserved"] = True
        assert sha(candidate) == args.sha256 and sha(SOURCE) == SOURCE_SHA and sha(CANONICAL) == CANONICAL_SHA
        record.update(run_complete=True, status="PASS independent native replay, three closed component exports and four scoped floor-material containment witnesses; strength/physical fit unqualified")
        checkpoint()
        print(json.dumps({"features": record["replayed_features"], "floor_witnesses": 4, "report": output.relative_to(ROOT).as_posix()}), flush=True)
    except Exception as error:
        record.update(status="INSPECTION FAILED; no acceptance claim", error=str(error)[:8192])
        checkpoint()
        raise


if __name__ == "__main__":
    main()
