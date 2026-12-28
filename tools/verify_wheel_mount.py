"""Independently replay a saved mounting candidate in the installed native CAD.

Read-only source checks and an owned headless helper; never routes to a desktop.
The caller supplies the candidate's expected SHA, so a changed file cannot be
silently substituted between authoring and verification.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode = True
from native_cad_client import NativeCadClient, DEFAULT_EXECUTABLE

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "design/wheel-mount-review-2026-10-18"
SOURCE = ROOT / "design/indoor-wheel-2026-10-18/native/NIW4-organic-light-R2-prototype.limo"
SOURCE_SHA = "c20011493f53593442baf6e1f1297625723314ef2d7b7c03fa76b984d3af2319"
CANONICAL = ROOT / "Roller-300.nbcad"
CANONICAL_SHA = "36d1d909325a91d280ef30f454e5e84f53d507e59b0661adcdc77852c77a1f36"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bind(path: Path) -> dict:
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path),
            "bytes": path.stat().st_size}


def model(path: Path) -> tuple[str, dict]:
    with zipfile.ZipFile(path) as archive:
        assert archive.testzip() is None, "Native project ZIP CRC failure"
        text = archive.read("model.json").decode("utf-8")
    return text, json.loads(text)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--export-body", type=int,
                        help="Also reproduce the native STL export gate, retaining a bounded raw error")
    args = parser.parse_args()
    candidate = args.candidate.resolve()
    assert candidate.is_relative_to(STUDY.resolve()), "Candidate outside owned study"
    assert sha(candidate) == args.sha256.lower(), "Candidate hash differs"
    assert sha(SOURCE) == SOURCE_SHA and sha(CANONICAL) == CANONICAL_SHA
    output = STUDY / "verification-native-replay.json"
    assert not output.exists(), "Retained verification must not be overwritten"
    text, saved = model(candidate)
    _, donor = model(SOURCE)
    assert all(view in saved["views"] for view in donor["views"]), "Donor view lost/changed"
    manifest_path = DEFAULT_EXECUTABLE.parent / "runtime-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert all(sha(DEFAULT_EXECUTABLE.parent / row["path"]) == row["sha256"]
               for row in manifest["payload"]), "Installed runtime payload differs"
    result = {"schema_version": 1, "run_complete": False,
              "status": "Independent replay check only; topology, assembly and strength acceptance are separate gates",
              "created_at_utc": datetime.now(timezone.utc).isoformat(),
              "method": "Fresh saved-project replay in an independently owned installed native CAD headless helper; no desktop session routing.",
              "inputs": {"candidate": bind(candidate), "donor": bind(SOURCE),
                         "canonical": bind(CANONICAL), "verifier": bind(Path(__file__)),
                         "budget_reallocation": bind(STUDY / "budget-reallocation.json")},
              "runtime": {"executable": str(DEFAULT_EXECUTABLE),
                          "executable_sha256": sha(DEFAULT_EXECUTABLE),
                          "manifest_sha256": sha(manifest_path),
                          "payload_files_verified": len(manifest["payload"])},
              "saved_features": len(saved["document"]["history"]["features"]),
              "saved_named_views": len(saved["views"]),
              "all_donor_views_preserved": True,
              "geometry_acceptance_claim": False,
              "physical_fit_qualified": False, "strength_qualified": False}
    print("Independent saved mounting candidate native replay", flush=True)
    with NativeCadClient(timeout_seconds=180) as client:
        loaded = client.call("cad_load_project_model", {"model_json": text})
        assert not loaded["scene"]["errors"], loaded["scene"]["errors"]
        result["replayed_features"] = len(loaded["document"]["features"])
        assert result["replayed_features"] == result["saved_features"]
        result["replay_errors"] = loaded["scene"]["errors"]
        metrics = client.call("cad_compare_solids", {})
        assert metrics["error_count"] == 0
        result["native_body_metrics"] = metrics["bodies"]
        result["native_error_count"] = metrics["error_count"]
        if args.export_body is not None:
            export_args = {"body_ids": [args.export_body], "scope": "definition",
                           "linear_deflection": .03, "angular_deflection": .15}
            raw = client._request("tools/call", {"name": "solid_export_stl", "arguments": export_args})
            raw_bytes = json.dumps(raw, separators=(",", ":")).encode("utf-8")
            result["native_export_gate"] = {"arguments": export_args,
                                            "is_error": bool(raw.get("isError")),
                                            "response_sha256": hashlib.sha256(raw_bytes).hexdigest(),
                                            "response_bytes": len(raw_bytes)}
            if raw.get("isError"):
                assert len(raw_bytes) < 64 * 1024, "Native export error exceeds bounded record budget"
                result["native_export_gate"]["raw_response"] = raw
            else:
                result["native_export_gate"]["note"] = "Fresh export unexpectedly succeeded; inspect payload before any acceptance claim"
        replayed = json.loads(client.call("cad_project_model", {})["value"])
        assert all(view in replayed["views"] for view in donor["views"])
        result["replayed_named_views"] = len(replayed["views"])
    assert sha(candidate) == args.sha256.lower()
    assert sha(SOURCE) == SOURCE_SHA and sha(CANONICAL) == CANONICAL_SHA
    result["all_saved_input_files_unchanged"] = True
    result["study_bytes_at_verification"] = sum(p.stat().st_size for p in STUDY.rglob("*") if p.is_file())
    result["native_bytes_at_verification"] = sum(p.stat().st_size for p in (STUDY / "native").rglob("*") if p.is_file())
    assert result["native_bytes_at_verification"] <= 26 * 1024 * 1024
    payload = (json.dumps(result, indent=2) + "\n").encode("utf-8")
    assert result["study_bytes_at_verification"] + len(payload) < 32 * 1024 * 1024
    result["run_complete"] = True
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"result": str(output.relative_to(ROOT)),
                      "features": result["replayed_features"],
                      "views": result["replayed_named_views"], "errors": 0}), flush=True)


if __name__ == "__main__":
    main()
