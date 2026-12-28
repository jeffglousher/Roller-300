"""Read-only native review of the NIW4-R2 wheel support and candidate frame.

Starts only an owned installed headless helper. Never attaches to a desktop,
authors geometry, or saves a replacement model.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode = True
from native_cad_client import NativeCadClient, DEFAULT_EXECUTABLE

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "design/wheel-mount-review-2026-10-18"
SOURCE = ROOT / "design/indoor-wheel-2026-10-18/native/NIW4-organic-light-R2-prototype.limo"
SOURCE_SHA = "c20011493f53593442baf6e1f1297625723314ef2d7b7c03fa76b984d3af2319"
CANONICAL = ROOT / "Roller-300.nbcad"
CANONICAL_SHA = "36d1d909325a91d280ef30f454e5e84f53d507e59b0661adcdc77852c77a1f36"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def bind(path):
    return {"path": str(path.relative_to(ROOT)).replace("\\", "/"),
            "sha256": sha(path), "bytes": path.stat().st_size}


def main():
    assert sha(SOURCE) == SOURCE_SHA and sha(CANONICAL) == CANONICAL_SHA
    OUT.mkdir(parents=True, exist_ok=True)
    report_path = OUT / "native-mount-inspection.json"
    assert not report_path.exists(), "Refuse to overwrite a retained inspection"
    manifest_path = DEFAULT_EXECUTABLE.parent / "runtime-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert all(sha(DEFAULT_EXECUTABLE.parent/p["path"]) == p["sha256"] for p in manifest["payload"])
    with zipfile.ZipFile(SOURCE) as archive:
        source_text = archive.read("model.json").decode()
    original = json.loads(source_text)
    record = {"schema_version": 1, "status": "IN PROGRESS", "run_complete": False,
              "created_at_utc": datetime.now(timezone.utc).isoformat(),
              "owner": "Roller-300", "native_budget_bytes": 20*1024*1024,
              "study_budget_bytes": 32*1024*1024,
              "release_condition": "Retain while mounting study is referenced; preserve all source models and proofs.",
              "method": "Installed native CAD read-only replay and section review in an owned headless helper; no desktop routing and no authored geometry.",
              "inputs": {"source": bind(SOURCE), "canonical": bind(CANONICAL),
                         "inspection_tool": bind(Path(__file__)),
                         "runtime_manifest": {"path": str(manifest_path), "sha256": sha(manifest_path)},
                         "native_executable": {"path": str(DEFAULT_EXECUTABLE), "sha256": sha(DEFAULT_EXECUTABLE)}},
              "sections": [], "physical_fit_qualified": False, "strength_qualified": False}
    def save():
        data=(json.dumps(record, indent=2)+"\n").encode()
        assert len(data) <= 2*1024*1024
        report_path.write_bytes(data)
    save()
    with NativeCadClient(timeout_seconds=180) as client:
        print("Loading pinned R2 into owned headless native helper", flush=True)
        loaded = client.call("cad_load_project_model", {"model_json": source_text})
        assert not loaded["scene"]["errors"]
        record["native_feature_count"] = len(loaded["document"]["features"])
        record["native_error_count"] = len(loaded["scene"]["errors"])
        metrics = client.call("cad_compare_solids", {})
        assert metrics["error_count"] == 0
        record["native_bodies"] = metrics["bodies"]
        record["source_named_views"] = len(original["views"])
        sections = [(61, "xz", 57.5), (61, "yz", 18), (61, "xy", 50),
                    (61, "xy", 55), (61, "xy", 75), (61, "xy", 100),
                    (96, "xz", 57.5), (96, "yz", 0), (96, "yz", 19),
                    (96, "xy", 50), (96, "xz", 100), (96, "xy", 75)]
        for body, plane, offset in sections:
            arguments = {"body_id": body, "plane": plane, "offset_mm": offset,
                         "deflection_mm": .01, "include_cutaway": False}
            print(f"Native section body{body} {plane}={offset}", flush=True)
            try:
                result = client.call("solid_section_review", arguments)
                record["sections"].append({"arguments": arguments, "result": result})
            except Exception as error:
                record["sections"].append({"arguments": arguments, "error": str(error)})
            save()
        reloaded = json.loads(client.call("cad_project_model", {})["value"])
        record["source_geometry_tables_unchanged"] = all(reloaded[k] == original[k] for k in
            ["document", "sketches", "extrudes", "revolves", "sweeps", "lofts", "ribs", "fillets",
             "chamfers", "holes", "datum_planes", "body_features", "assembly", "views"])
        assert record["source_geometry_tables_unchanged"]
    record["canonical_saved_file_unchanged"] = sha(CANONICAL) == CANONICAL_SHA
    record["source_saved_file_unchanged"] = sha(SOURCE) == SOURCE_SHA
    record["run_complete"] = True
    record["status"] = "READ-ONLY NATIVE INSPECTION COMPLETE; STRENGTH UNQUALIFIED"
    save()
    print(json.dumps({"report": str(report_path.relative_to(ROOT)), "sections": len(record["sections"]),
                      "section_errors": sum("error" in row for row in record["sections"]),
                      "bytes": report_path.stat().st_size}), flush=True)


if __name__ == "__main__":
    main()
