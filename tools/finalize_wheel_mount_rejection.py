"""Finalize the retained NM1 rejection without changing native geometry."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import zipfile


ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "design/wheel-mount-review-2026-10-18"
REPORT = STUDY / "native-NM1-final.json"
TABLES = ("sketches", "extrudes", "revolves", "sweeps", "lofts", "ribs",
          "fillets", "chamfers", "holes", "datum_planes", "body_features")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def model(path: Path) -> dict:
    with zipfile.ZipFile(path) as archive:
        assert archive.testzip() is None
        return json.loads(archive.read("model.json"))


def main() -> None:
    record = json.loads(REPORT.read_text(encoding="utf-8"))
    for key in ("R2_native_source", "canonical", "authoring_tool", "native_client"):
        binding = record["inputs"][key]
        assert sha(ROOT / binding["path"]) == binding["sha256"], key
    rejected_binding = record["rejected_native_project"]
    assert sha(ROOT / rejected_binding["path"]) == rejected_binding["sha256"]
    saved = model(ROOT / rejected_binding["path"])
    source = model(ROOT / record["inputs"]["R2_native_source"]["path"])
    prefixes = {key: saved[key][:len(source[key])] == source[key] for key in TABLES}
    assert all(prefixes.values())
    assert saved["views"] == source["views"] and len(source["views"]) == 15
    assert saved["visibility"] == source["visibility"]
    errors = [f for f in saved["document"]["history"]["features"]
              if f["status"]["state"] != "ok"]
    assert not errors

    # The actual section is eight straight boundary segments, not its bbox.
    section = record["native_sections"][0]
    assert section["arguments"]["plane"] == "xy"
    assert section["arguments"]["offset_mm"] == 100
    actual = section["result"]["section"]
    expected = []
    for lo, hi in ((-21, -12), (12, 21)):
        corners = [(lo, 30), (hi, 30), (hi, 61), (lo, 61)]
        expected.extend((corners[i], corners[(i + 1) % 4]) for i in range(4))
    assert len(actual) == len(expected)
    for segment in actual:
        points = segment["points"]
        assert len(points) == 2
        for i, candidate in enumerate(expected):
            if any(all(abs(points[k][axis] - candidate[order[k]][axis]) < 1e-6
                       for k in range(2) for axis in range(2))
                   for order in ((0, 1), (1, 0))):
                expected.pop(i)
                break
        else:
            raise AssertionError("Unexpected native upper-section segment")
    assert not expected

    record.update(
        run_complete=True,
        inspection_complete=True,
        candidate_geometry_accepted=False,
        print_ready=False,
        status="REJECTED: native support export has four invalid links; inspection complete, candidate not printable or assembly-qualified",
        completed_at_utc=datetime.now(timezone.utc).isoformat(),
        native_feature_count=len(saved["document"]["history"]["features"]),
        native_error_count=0,
        native_feature_errors=errors,
        source_saved_file_unchanged=True,
        canonical_saved_file_unchanged=True,
        source_view_objects_preserved=True,
        native_saved_view_count=len(saved["views"]),
        new_named_views_added=False,
        source_geometry_table_prefixes_preserved=prefixes,
        saved_visibility_unchanged=True,
        historical_body_policy="Rejected diagnostic file retains source stator61 and new stator137, both visible. No physical replacement assembly or final view was published.",
        native_operation_suffix=saved["body_features"][len(source["body_features"]):],
        native_support_export={
            "attempted": True, "body_id": 137, "native_export_succeeded": False,
            "arguments": {"body_ids": [137], "scope": "definition",
                          "linear_deflection": 0.03, "angular_deflection": 0.15},
            "native_error_preview": "Native export topology is not a closed oriented mesh: 4 invalid links; 1 native shells; export boundary attempts/repaired/added triangles 0/0/0",
            "invalid_links": 4, "native_shells": 1,
            "boundary_repair_attempts": 0, "boundaries_repaired": 0,
            "repair_added_triangles": 0,
            "original_error_text_characters": 3864,
            "full_error_text_in_author_record": False,
            "error_retention_note": "NativeCadClient compacted the long error. The independent fresh replay is requested to retain the exact raw native error without changing geometry.",
            "scene_triangle_count_is_not_a_closed_export_proof": True,
        },
        actual_Z100_section={
            "method": "All eight actual native section segments matched the two expected rectangles within 0.000001mm",
            "section_record_index": 0, "plane": "xy", "Z_mm": 100,
            "rectangles_X_mm": [[-21, -12], [12, 21]], "Y_mm": [30, 61],
            "total_area_mm2": 558, "centroid_Y_mm": 45.5,
            "ideal_gross_Ix_mm4": 44686.5,
            "ideal_gross_Sx_mm3": 2883.0,
            "scope": "This one actual geometric cross-section is verified. The rejected export prevents acceptance of the whole printed mount; no allowable load or strength is certified.",
        },
        final_M3_receiving_repairs_performed=False,
        final_M3_entry_extensions_performed=False,
        final_component_pair_screen_performed=False,
        final_hardware_void_screen_performed=False,
        full_chassis_screen_performed=False,
        input_travel_qualified=False,
        closed_mesh_qualified=False,
        frame_connected_printable_solid_qualified=False,
        support_connected_printable_solid_qualified=False,
        washer_floor_actual_thickness_qualified=False,
        owned_native_author_helper_closed=True,
    )
    record["inputs"]["rejection_finalizer"] = {
        "path": Path(__file__).relative_to(ROOT).as_posix(),
        "sha256": sha(Path(__file__)), "bytes": Path(__file__).stat().st_size,
    }
    raw = (json.dumps(record, indent=2) + "\n").encode()
    assert len(raw) < 2 * 1024 * 1024
    native_bytes = sum(p.stat().st_size for p in (STUDY / "native").rglob("*") if p.is_file())
    study_bytes = sum(p.stat().st_size for p in STUDY.rglob("*") if p.is_file())
    assert native_bytes <= 26 * 1024 * 1024
    final_study_bytes = study_bytes - REPORT.stat().st_size + len(raw)
    assert final_study_bytes <= 32 * 1024 * 1024
    REPORT.write_bytes(raw)
    print(json.dumps({"report": REPORT.relative_to(ROOT).as_posix(),
                      "sha256": sha(REPORT), "native_bytes": native_bytes,
                      "study_bytes": final_study_bytes,
                      "status": record["status"]}))


if __name__ == "__main__":
    main()
