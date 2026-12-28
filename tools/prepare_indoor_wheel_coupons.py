"""Crop the bound NIW3 native solids into small receiving-fit coupons.

All geometry comes from installed CAD copies/intersections of the saved source.
Python only orchestrates native tools, checks exports and writes evidence. It
does not construct or edit meshes. Source projects and the CAD desktop remain
untouched. Exports are unsliced source-datum solids, not print instructions.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import io
import json
import math
from pathlib import Path
import struct
import sys
import zipfile

sys.dont_write_bytecode = True
from design_indoor_wheel import Author, ROOT, SOURCE_HASH
from native_cad_client import NativeCadClient, find_base64
from native_stl_payload import payload
from validate_current_native_exports import closed_step


STUDY = ROOT / "design/indoor-wheel-2026-10-17"
OUTPUT = STUDY / "coupons"
BUDGET = 5 * 1024 * 1024
SPECS = (
    {"id": "C01-PETG-key-seat", "part": "wheel-core", "material": "PETG",
     "rotation_y_deg": -30, "box_low": [114, 110, 111],
     "box_high": [124, 149.8, 135],
     "fit_targets": ["actual curved rim land and axial key pocket", "fixed inboard tread stop",
                     "C02 mating TPU key insertion/removal"],
     "limits": ["Removable outboard flange and full-circumference tread tension absent"]},
    {"id": "C02-TPU-key", "part": "tread", "material": "TPU for AMS",
     "rotation_y_deg": -30, "box_low": [114, 110, 111],
     "box_high": [124, 149.8, 135],
     "fit_targets": ["actual continuous skin thickness and axial key", "C01 mating PETG pocket"],
     "limits": ["A small sector cannot qualify full-ring flexibility, adhesion, sound or grip"]},
    {"id": "C03-outboard-6805-seat", "part": "wheel-core", "material": "PETG",
     "cylinder_od": 60, "y_range": [132, 144],
     "fit_targets": ["actual selected 37mm outer-race bore", "35mm shoulder opening",
                     "three actual M3 bearing-cap nut cells"],
     "limits": ["Received bearing outer ring and seal faces remain unmeasured",
                "Outboard retainer and full hub/spoke loading are absent"]},
    {"id": "C04-journal-and-ties", "part": "fixed-spindle", "material": "PETG",
     "cylinder_od": 25, "y_range": [124, 134],
     "fit_targets": ["actual 24.8mm journal", "12mm hollow bore", "three R9.25 M3 tie passages"],
     "limits": ["Root head pockets, endcap retention and long-spindle stiffness are absent"]},
    {"id": "C05-flange-M3-nut", "part": "wheel-core", "material": "PETG",
     "box_low": [108, 139.5, 116], "box_high": [123, 146.8, 130],
     "fit_targets": ["actual R115 flange nut boss", "true hex AF6 nut cell",
                     "inboard nut insertion and M3 passage"],
     "limits": ["Full retaining ring and its recessed button-head seat are absent"]},
)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


class CouponAuthor(Author):
    def call(self, name, args):
        # Parent Author's error recovery writes to its own native directory.
        # This task owns only OUTPUT, so preserve that ownership on errors.
        result = self.c.call(name, args)
        require(not isinstance(result, dict) or result.get("ok") is not False,
                f"Native operation failed: {name}")
        return result


def inspect_stl(data: bytes) -> dict:
    decoded = payload(data)
    coordinates = list(struct.iter_unpack("<3f", decoded["vertex_bytes"]))
    require(coordinates, "Native STL contains no vertices")
    require(all(math.isfinite(v) for xyz in coordinates for v in xyz),
            "Native STL has nonfinite coordinates")
    edges, directions = Counter(), Counter()
    degenerate, volume6 = 0, 0.0
    for start in range(0, len(coordinates), 3):
        p, q, r = coordinates[start:start + 3]
        u, v = [q[i] - p[i] for i in range(3)], [r[i] - p[i] for i in range(3)]
        cross = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2],
                 u[0] * v[1] - u[1] * v[0]]
        degenerate += not any(cross)
        volume6 += p[0] * (q[1] * r[2] - q[2] * r[1]) + p[1] * (q[2] * r[0] - q[0] * r[2]) + p[2] * (q[0] * r[1] - q[1] * r[0])
        for a, b in ((p, q), (q, r), (r, p)):
            edge = tuple(sorted((a, b)))
            edges[edge] += 1
            directions[edge] += 1 if a < b else -1
    topology = {"edge_count": len(edges), "zero_area_facets": degenerate,
                "boundary_edges": sum(n == 1 for n in edges.values()),
                "nonmanifold_edges": sum(n > 2 for n in edges.values()),
                "nonopposed_shared_edges": sum(directions[e] != 0 for e, n in edges.items() if n == 2)}
    require(not any(topology[k] for k in topology if k != "edge_count") and abs(volume6) > 1e-6,
            "Native STL failed closed oriented-edge/zero-area checks")
    return {"encoding": decoded["encoding"], "triangle_count": decoded["triangle_count"],
            "ordered_float32_vertex_payload_sha256": sha(decoded["vertex_bytes"]),
            "bbox_min": [min(x[i] for x in coordinates) for i in range(3)],
            "bbox_max": [max(x[i] for x in coordinates) for i in range(3)],
            "max_radius_about_Y_at_X0_Z123_mm": max(math.hypot(x, z - 123) for x, y, z in coordinates),
            "closed_oriented_edge_check": topology,
            "signed_tetrahedral_volume_mm3": volume6 / 6,
            "mesh_check_scope": "Exact float32 vertex identity; every edge belongs to two oppositely directed facets, no zero-area facet. No vertex merging or mesh edits; self-intersections are not tested."}


def copy_and_crop(a: CouponAuthor, source_body: int, spec: dict) -> tuple[int, list]:
    angle = math.radians(spec.get("rotation_y_deg", 0))
    move = {"body_ids": [source_body], "translation": {"x": 0, "y": 0, "z": 0},
            "pivot": {"x": 0, "y": 0, "z": 123}, "copy": True}
    if angle:
        move["rotation"] = [0, math.sin(angle / 2), 0, math.cos(angle / 2)]
    a.call("solid_move_copy", move)
    body = a.added()
    if "box_low" in spec:
        low, high = spec["box_low"], spec["box_high"]
        mask = a.box(spec["id"] + " literal crop", low,
                     [b - x for x, b in zip(low, high)])
        shape = {"box_low": low, "box_high": high}
    else:
        y0, y1 = spec["y_range"]
        mask = a.ring(spec["id"] + " literal crop", spec["cylinder_od"], 0, y0, y1)
        shape = {"cylinder_axis": "Y", "center_xz": [0, 123],
                 "diameter_mm": spec["cylinder_od"], "y_range": [y0, y1]}
    a.combine(body, mask, operation="intersect")
    return body, [{"tool": "solid_move_copy", "arguments": move},
                  {"native_crop_shape": shape},
                  {"tool": "solid_combine", "arguments": {
                      "target_body_id": body, "tool_body_ids": [mask],
                      "operation": "intersect", "keep_tools": False}}]


def check_bounds(metrics: dict, spec: dict) -> None:
    low, high = metrics["bbox_min"], metrics["bbox_max"]
    require(low is not None and high is not None and metrics["triangle_count"] > 0,
            f"{spec['id']}: empty native crop")
    if "box_low" in spec:
        lo, hi = spec["box_low"], spec["box_high"]
    else:
        radius = spec["cylinder_od"] / 2
        lo = [-radius, spec["y_range"][0], 123 - radius]
        hi = [radius, spec["y_range"][1], 123 + radius]
    require(all(lo[i] - 1e-3 <= low[i] <= high[i] <= hi[i] + 1e-3 for i in range(3)),
            f"{spec['id']}: native crop escaped its declared envelope")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-project-sha256", required=True,
                        help="Final NIW3 hash supplied after the native build completes")
    parser.add_argument("--expected-validation-sha256", required=True,
                        help="Final native-validation.json hash supplied with NIW3")
    args = parser.parse_args()
    script_bytes = Path(__file__).read_bytes()
    binding_path = STUDY / "native-validation.json"
    binding_bytes = binding_path.read_bytes()
    require(sha(binding_bytes) == args.expected_validation_sha256,
            "NIW3 validation differs from the explicitly supplied final hash")
    binding = json.loads(binding_bytes)
    require(binding.get("revision") == "NIW3", "Final NIW3 validation is not available")
    source = (ROOT / binding["project"]).resolve()
    require(source.is_relative_to(STUDY / "native"), "Source escapes the study native directory")
    source_bytes = source.read_bytes()
    require(sha(source_bytes) == args.expected_project_sha256 == binding["project_sha256"],
            "NIW3 source differs from the explicitly supplied final hash")
    canonical = ROOT / "Roller-300.nbcad"
    canonical_bytes = canonical.read_bytes()
    require(sha(canonical_bytes) == SOURCE_HASH, "S31 canonical source changed")
    with zipfile.ZipFile(io.BytesIO(source_bytes)) as archive:
        require(archive.testzip() is None, "NIW3 native ZIP CRC failed")
        manifest = json.loads(archive.read("manifest.json"))
        model_text = archive.read(manifest["model"]).decode("utf-8")
    require(not OUTPUT.exists() or not any(OUTPUT.iterdir()),
            "Coupon directory already contains outputs; inspect before replacing them")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    records, coupon_ids = [], []
    with NativeCadClient(timeout_seconds=180) as client:
        loaded = client.call("cad_load_project_model", {"model_json": model_text})
        require(not loaded["scene"]["errors"], "NIW3 source replay contains errors")
        a = CouponAuthor(client)
        a.ids = {b["id"] for b in a.bodies()}
        a.call("cad_set_document_name", {"name": "NIW3 small receiving coupons - unsliced physical HOLD"})
        for spec in SPECS:
            source_body = binding["parts"][spec["part"]]
            body, operations = copy_and_crop(a, source_body, spec)
            metrics = next(b for b in a.bodies() if b["id"] == body)
            check_bounds(metrics, spec)
            step = find_base64(a.call("solid_export_step", {"body_ids": [body]}))[1]
            closed = closed_step(step, body)
            export_args = {"body_ids": [body], "scope": "definition",
                           "linear_deflection": 0.03, "angular_deflection": 0.15}
            stl = find_base64(a.call("solid_export_stl", export_args))[1]
            mesh = inspect_stl(stl)
            print(json.dumps({"coupon_bounds": spec["id"],
                              "native": {k: metrics[k] for k in ("bbox_min", "bbox_max")},
                              "STL": {k: mesh[k] for k in ("bbox_min", "bbox_max")}}), flush=True)
            # Scene extrema are tessellated display bounds. The source scene
            # samples C03's circular edge inward by 0.0731mm whereas the finer
            # native STL reaches the exact clipping circle. Bound both against
            # the literal crop, then record (rather than hide) this discrepancy.
            check_bounds(mesh, spec)
            if "cylinder_od" in spec:
                require(mesh["max_radius_about_Y_at_X0_Z123_mm"] <= spec["cylinder_od"] / 2 + 1e-3,
                        f"{spec['id']}: native STL vertex escaped the clipping cylinder")
            bound_deltas = {k: [mesh[k][i] - metrics[k][i] for i in range(3)]
                            for k in ("bbox_min", "bbox_max")}
            require(all(abs(v) <= 0.2 for delta in bound_deltas.values() for v in delta),
                    f"{spec['id']}: fine export and native scene bounds differ over0.2mm")
            path = OUTPUT / (spec["id"] + ".stl")
            path.write_bytes(stl)
            records.append({**spec, "source_body_id": source_body, "native_coupon_body_id": body,
                            "native_operations": operations, "native_metrics": metrics,
                            "fine_STL_minus_scene_bounds_mm": bound_deltas,
                            "bound_comparison": "Native scene AABB and finer native STL remain inside the crop AABB within0.001mm, and matching-axis extrema differ by at most0.2mm. Every fine STL vertex also passes literal cylinder radius containment where applicable. Scene extrema are not exact BRep dimensions.",
                            "native_closed_solid_check": {**closed, "in_memory_STEP_sha256": sha(step)},
                            "STL": {"path": path.relative_to(ROOT).as_posix(), "bytes": len(stl),
                                    "sha256": sha(stl), **mesh},
                            "physical_fit_qualified": False})
            coupon_ids.append(body)
            visible = coupon_ids[:2] if spec["id"] == "C02-TPU-key" else [body]
            center = [(x + y) / 2 for x, y in zip(metrics["bbox_min"], metrics["bbox_max"])]
            a.call("upsert_named_view", {"name": "Coupon " + spec["id"],
                    "camera": {"position": [center[0] + 45, center[1] + 70, center[2] + 45],
                               "target": center, "up": [0, 0, 1]}, "visible_body_ids": visible})
            print(json.dumps({"coupon": spec["id"], "triangles": mesh["triangle_count"],
                              "STL_bytes": len(stl)}), flush=True)
        project = OUTPUT / "Roller-300-NIW3-receiving-coupons.limo"
        a.save(project)
        require(not a.call("cad_compare_solids", {})["error_count"], "Coupon project has replay errors")
        executable = Path(client._process.args[0])
        report = {"schema_version": 1, "record_kind": "Native exact-source NIW3 receiving coupons",
                  "created_at_utc": datetime.now(timezone.utc).isoformat(),
                  "source_project": source.relative_to(ROOT).as_posix(),
                  "source_project_sha256": sha(source_bytes),
                  "source_validation": binding_path.relative_to(ROOT).as_posix(),
                  "source_validation_sha256": sha(binding_bytes),
                  "canonical_S31_sha256": SOURCE_HASH,
                  "authoring_tool": "tools/prepare_indoor_wheel_coupons.py",
                  "authoring_tool_sha256": sha(script_bytes),
                  "native_executable_sha256": sha(executable.read_bytes()),
                  "coupons": records, "native_feature_errors": 0,
                  "native_project": {"path": project.relative_to(ROOT).as_posix(),
                                     "sha256": sha(project.read_bytes()),
                                     "bytes": project.stat().st_size},
                  "scope": "Saved source copied and cropped only by native BRep intersection; Python inspects STL serialization without editing mesh geometry. Source-datum unsliced exports need deliberate slicer orientation and bed placement.",
                  "physical_print_or_fit_performed": False, "sound_or_grip_qualified": False,
                  "full_wheel_or_chassis_release": False,
                  "output_owner": "Roller-300 NIW3 receiving-fit gate",
                  "output_budget_bytes": BUDGET,
                  "output_release_condition": "Retain while NIW3 fit gate is referenced; replace superseded owned coupon outputs only after review"}
    require(canonical.read_bytes() == canonical_bytes and source.read_bytes() == source_bytes,
            "A protected source changed during isolated coupon preparation")
    require(binding_path.read_bytes() == binding_bytes, "NIW3 validation changed during coupon preparation")
    require(Path(__file__).read_bytes() == script_bytes, "Coupon authoring script changed during preparation")
    report["protected_source_bytes_unchanged"] = True
    report_path = OUTPUT / "coupon-review.json"
    report_bytes = (json.dumps(report, indent=2) + "\n").encode("utf-8")
    budget_used = sum(p.stat().st_size for p in OUTPUT.rglob("*") if p.is_file()) + len(report_bytes)
    require(budget_used <= BUDGET, f"Coupon outputs exceed {BUDGET}-byte budget: {budget_used}")
    report["output_bytes_including_report"] = budget_used + 100
    # Fixed-point calculation keeps the recorded byte total exact after adding itself.
    for _ in range(3):
        report_bytes = (json.dumps(report, indent=2) + "\n").encode("utf-8")
        report["output_bytes_including_report"] = sum(p.stat().st_size for p in OUTPUT.rglob("*")
            if p.is_file()) + len(report_bytes)
    report_bytes = (json.dumps(report, indent=2) + "\n").encode("utf-8")
    require(report["output_bytes_including_report"] <= BUDGET, "Final coupon report exceeds budget")
    report_path.write_bytes(report_bytes)
    require(json.loads(report_path.read_text()) == report, "Coupon evidence readback differs")
    require(sum(p.stat().st_size for p in OUTPUT.rglob("*") if p.is_file()) == report["output_bytes_including_report"],
            "Actual coupon output byte total differs from the recorded budget")
    print(json.dumps({"source_revision": "NIW3", "coupons": len(records),
                      "bytes": report["output_bytes_including_report"],
                      "native_errors": 0, "physical_fit": "HOLD"}), flush=True)


if __name__ == "__main__":
    main()
