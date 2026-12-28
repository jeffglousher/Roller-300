"""Inspect the actual native first-article fixture against both adjusting caps.

The fixture is an alternative to the full chassis frame. Its print mesh being
unchanged does not establish that the new frame's clearance fixes also exist
in the fixture. Only an owned installed-CAD helper is used; the desktop and
canonical file are never modified.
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
from native_cad_client import NativeCadClient, find_base64
from validate_frame_adjustment import bound_intervals
from validate_service_access import checked, require, separation


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--source-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--fixture-step", type=Path)
    parser.add_argument("--fixture-body", type=int, default=373)
    parser.add_argument("--timeout-seconds", type=float, default=180)
    args = parser.parse_args()
    root = args.root.resolve()
    source = root / "Roller-300.nbcad"
    original = source.read_bytes()
    require(hashlib.sha256(original).hexdigest() == args.source_sha256,
            "Canonical source identity changed")
    with zipfile.ZipFile(source) as archive:
        require(archive.testzip() is None, "Native container CRC failed")
        raw = archive.read("model.json").decode("utf-8")
    model = json.loads(raw)
    structure = model["assembly"]["component_structure"]
    definitions = {d["id"]: d for d in structure["definitions"]}
    occurrences = {body: occurrence for occurrence in structure["occurrences"]
                   for body in definitions[occurrence["component_id"]]["body_ids"]}
    fixture_occurrence = occurrences[args.fixture_body]["id"]
    result = {
        "schema": "roller300.first-article-fixture-clearance.v1",
        "source": "Roller-300.nbcad", "source_sha256": args.source_sha256,
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "fixture_body_id": args.fixture_body,
        "fixture_occurrence_id": fixture_occurrence,
        "scope": "Left input retainer caps versus the actual alternative first-article fixture only.",
        "continuous_domain_X_mm": [-2, 1], "numeric_margin_mm": 0.01,
        "physical_fit": False, "complete_first_article_qualified": False,
        "canonical_and_shared_desktop_modified": False, "caps": [],
    }

    with NativeCadClient(timeout_seconds=args.timeout_seconds) as client:
        result["native_executable_sha256"] = hashlib.sha256(
            Path(client._process.args[0]).read_bytes()).hexdigest()
        loaded = checked(client, "cad_load_project_model", {"model_json": raw})
        features = loaded["document"]["features"]
        require(all(f["status"]["state"] == "ok" for f in features),
                "Native replay contains failed features")
        result["native_feature_count"] = len(features)
        result["native_feature_errors"] = 0
        require(checked(client, "cad_compare_solids")["error_count"] == 0,
                "Native saved bodies contain geometry errors")
        if args.fixture_step:
            export = checked(client, "solid_export_step", {"body_ids": [args.fixture_body],
                                                            "scope": "definition"})
            _, step = find_base64(export)
            args.fixture_step.parent.mkdir(parents=True, exist_ok=True)
            args.fixture_step.write_bytes(step)
            result["fixture_step_export"] = {
                "path": str(args.fixture_step), "bytes": len(step),
                "sha256": hashlib.sha256(step).hexdigest()}
        for body in (377, 378):
            occurrence = occurrences[body]
            original_pose = occurrence["local_pose"]
            samples = []
            try:
                for dx in (-2, -1.5, -1, 0, 0.5, 1):
                    pose = {"translation": list(original_pose["translation"]),
                            "rotation": list(original_pose["rotation"])}
                    pose["translation"][0] += dx
                    changed = checked(client, "assembly_set_occurrence_pose", {
                        "occurrence_id": occurrence["id"], "local_pose": pose})
                    require(next(item for item in changed["component_structure"]["occurrences"]
                                 if item["id"] == occurrence["id"])["local_pose"] == pose,
                            "Trial cap pose differs")
                    reply = checked(client, "assembly_interference_check", {
                        "occurrence_ids": [occurrence["id"], fixture_occurrence],
                        "clearance_threshold_mm": 1000})
                    require(reply.get("exact") is True and len(reply.get("pairs", [])) == 1,
                            "Native fixture pair omitted or duplicated")
                    pair = reply["pairs"][0]
                    distance, overlap = separation(pair)
                    samples.append({"X_mm": dx, "native_pair": pair})
                    print(json.dumps({"cap": body, "X_mm": dx,
                                      "distance_mm": distance, "overlap": overlap}), flush=True)
            finally:
                if not client._closed and client._process.poll() is None:
                    checked(client, "assembly_set_occurrence_pose", {
                        "occurrence_id": occurrence["id"], "local_pose": original_pose})
            intervals = []
            reason = None
            try:
                require(not any(separation(sample["native_pair"])[1] for sample in samples),
                        "At least one sampled cap/fixture pose overlaps")
                intervals = bound_intervals(samples, 0.01)
            except ValueError as error:
                reason = str(error)
            result["caps"].append({"body_id": body, "occurrence_id": occurrence["id"],
                                   "samples": samples, "continuous_intervals": intervals,
                                   "continuously_clear": reason is None,
                                   "unqualified_reason": reason, "trial_pose_restored": True})
    require(source.read_bytes() == original, "Canonical source changed during inspection")
    result["all_two_cap_fixture_pairs_continuously_clear"] = all(
        cap["continuously_clear"] for cap in result["caps"])
    result["native_sample_count"] = sum(len(cap["samples"]) for cap in result["caps"])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.output),
                      "continuously_clear": result["all_two_cap_fixture_pairs_continuously_clear"]}),
          flush=True)


if __name__ == "__main__":
    main()
