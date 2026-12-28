"""Check the saved frame/cap adjustment stroke in an owned native CAD helper.

Exact native distances and their translation bounds qualify only the four cap
versus frame pairs. The saved project and shared desktop are never changed.
An optional candidate comparison explains retained material without assuming
that a previous candidate certificate transfers to the saved frame.
"""

from __future__ import annotations

import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode = True
from native_cad_client import NativeCadClient
from validate_service_access import checked, require, separation

CAPS = (377, 378, 381, 382)
NEUTRAL = {"translation": [0, 0, 0], "rotation": [0, 0, 0, 1]}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def import_one(client, path):
    data = path.read_bytes()
    before = {body["id"] for body in checked(client, "cad_compare_solids")["bodies"]}
    checked(client, "solid_import_step", {
        "file_name": path.name, "data_base64": base64.b64encode(data).decode("ascii")})
    after = {body["id"] for body in checked(client, "cad_compare_solids")["bodies"]}
    require(len(after - before) == 1, "Expected one native imported solid")
    return (after - before).pop()


def geometry_record(value, body):
    if isinstance(value, dict):
        if value.get("id", value.get("body_id")) == body and {"faces", "edges", "mesh"}.issubset(value):
            return value
        for key, item in value.items():
            if key != "mesh":
                found = geometry_record(item, body)
                if found is not None:
                    return found
    elif isinstance(value, list):
        for item in value:
            found = geometry_record(item, body)
            if found is not None:
                return found
    return None


def difference(actual, candidate, timeout):
    records = []
    for target, tool in ((candidate, actual), (actual, candidate)):
        with NativeCadClient(timeout_seconds=timeout) as client:
            target_id, tool_id = import_one(client, target), import_one(client, tool)
            result = checked(client, "solid_combine", {
                "target_body_id": target_id, "tool_body_ids": [tool_id],
                "operation": "cut", "keep_tools": True})
            geometry = geometry_record(result, target_id)
            require(geometry is not None, "Native result did not expose target BRep topology")
            compare = checked(client, "cad_compare_solids")
            require(compare["error_count"] == 0, "Native difference contains geometry errors")
            metrics = next(body for body in compare["bodies"] if body["id"] == target_id)
            features = checked(client, "cad_document")["features"]
            require(all(feature["status"]["state"] == "ok" for feature in features),
                    "Native difference feature failed")
            counts = {"faces": len(geometry["faces"]), "edges": len(geometry["edges"])}
            records.append({"target_sha256": digest(target.read_bytes()),
                            "tool_sha256": digest(tool.read_bytes()),
                            "operation": "cut", "keep_tools": True,
                            "native_topology_counts": counts, "native_result_metrics": metrics,
                            "empty_native_topology": all(count == 0 for count in counts.values()),
                            "native_feature_errors": 0})
            print(json.dumps({"difference": records[-1]}), flush=True)
    return records


def bound_intervals(samples, margin):
    terminals = []
    for low, high in zip(samples, samples[1:]):
        a, b = low["X_mm"], high["X_mm"]
        da, db = separation(low["native_pair"])[0], separation(high["native_pair"])[0]
        width = b - a
        if max(da, db) > width + margin:
            witness = low if da >= db else high
            terminals.append({"interval_X_mm": [a, b], "witness_X_mm": witness["X_mm"],
                              "witness_native_distance_mm": max(da, db),
                              "maximum_translation_from_witness_mm": width,
                              "positive_clearance_lower_bound_mm": max(da, db) - width - margin})
        else:
            cut = max(a, min(b, (a + b + da - db) / 2))
            for start, end, x, distance in ((a, cut, a, da), (cut, b, b, db)):
                radius = max(abs(start - x), abs(end - x))
                bound = distance - radius - margin
                require(bound > 0, "Additional native witnesses are needed for continuous coverage")
                terminals.append({"interval_X_mm": [start, end], "witness_X_mm": x,
                                  "witness_native_distance_mm": distance,
                                  "maximum_translation_from_witness_mm": radius,
                                  "positive_clearance_lower_bound_mm": bound})
    return terminals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--expected-features", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--actual-frame-step", type=Path)
    parser.add_argument("--candidate-frame-step", type=Path)
    parser.add_argument("--timeout-seconds", type=float, default=300)
    args = parser.parse_args()
    source = args.root.resolve() / "Roller-300.nbcad"
    original = source.read_bytes()
    require(digest(original) == args.expected_sha256, "Canonical binding changed")
    require(args.output.resolve() != source, "Evidence cannot replace the saved project")
    with zipfile.ZipFile(source) as archive:
        require(archive.testzip() is None, "Native archive CRC failed")
        raw = archive.read("model.json").decode("utf-8")
    model = json.loads(raw)
    features = model["document"]["history"]["features"]
    require(len(features) == args.expected_features
            and all(feature["status"]["state"] == "ok" for feature in features),
            "Saved feature count or status differs")
    structure = model["assembly"]["component_structure"]
    definitions = {definition["id"]: definition for definition in structure["definitions"]}
    occurrences = {body: occurrence for occurrence in structure["occurrences"]
                   for body in definitions[occurrence["component_id"]]["body_ids"]}
    require(all(occurrences[body]["local_pose"] == NEUTRAL for body in (32, *CAPS)),
            "Saved cap/frame datums are not neutral")
    output = {"schema_version": 1, "revision": args.revision,
              "source": "Roller-300.nbcad", "source_sha256": args.expected_sha256,
              "features": args.expected_features, "feature_errors": 0,
              "native_named_views": len(model["views"]),
              "checked_at_utc": datetime.now(timezone.utc).isoformat(),
              "scope": "Four rigid retainer-cap/frame pairs only; native saved model replay.",
              "continuous_domain_X_mm": [-2, 1], "numeric_margin_mm": 0.01,
              "full_adjusting_module_or_other_obstacles_qualified": False,
              "real_clamps_tools_wiring_or_physical_fit_qualified": False,
              "physical_fit": False, "shared_desktop_modified": False,
              "canonical_saved_file_unchanged": True}
    if args.actual_frame_step or args.candidate_frame_step:
        require(args.actual_frame_step and args.candidate_frame_step,
                "Both actual and candidate STEP paths are required")
        output["native_frame_difference"] = difference(
            args.actual_frame_step, args.candidate_frame_step, args.timeout_seconds)
    with NativeCadClient(timeout_seconds=args.timeout_seconds) as client:
        executable = Path(client._process.args[0])
        output["native_executable_sha256"] = digest(executable.read_bytes())
        loaded = checked(client, "cad_load_project_model", {"model_json": raw})
        replayed = loaded["document"]["features"]
        require(len(replayed) == args.expected_features
                and all(feature["status"]["state"] == "ok" for feature in replayed),
                "Native replay failed")
        del loaded
        require(checked(client, "cad_compare_solids")["error_count"] == 0,
                "Native saved scene contains body errors")
        output["caps"] = []
        for body in CAPS:
            cap_id, frame_id = occurrences[body]["id"], occurrences[32]["id"]
            samples = []
            try:
                for x in (-2, -1.5, -1, 0, 0.5, 1):
                    pose = {"translation": [x, 0, 0], "rotation": [0, 0, 0, 1]}
                    changed = checked(client, "assembly_set_occurrence_pose", {
                        "occurrence_id": cap_id, "local_pose": pose})
                    actual = next(item for item in changed["component_structure"]["occurrences"]
                                  if item["id"] == cap_id)
                    require(actual["local_pose"] == pose, "Native trial pose differs")
                    reply = checked(client, "assembly_interference_check", {
                        "occurrence_ids": [cap_id, frame_id], "clearance_threshold_mm": 1000})
                    require(reply.get("exact") is True and len(reply.get("pairs", [])) == 1,
                            "Native exact cap/frame pair omitted or duplicated")
                    pair = reply["pairs"][0]
                    require(not separation(pair)[1], f"Actual frame interferes with cap {body} at X{x}")
                    samples.append({"X_mm": x, "native_pair": pair})
                    print(json.dumps({"cap": body, "X_mm": x,
                                      "distance_mm": separation(pair)[0]}), flush=True)
            finally:
                if not client._closed and client._process.poll() is None:
                    restored = checked(client, "assembly_set_occurrence_pose", {
                        "occurrence_id": cap_id, "local_pose": NEUTRAL})
                    require(next(item for item in restored["component_structure"]["occurrences"]
                                 if item["id"] == cap_id)["local_pose"] == NEUTRAL,
                            "Native cap trial pose was not restored")
            output["caps"].append({"source_body": body, "source_occurrence": cap_id,
                                   "native_exact_samples": samples,
                                   "continuous_interval_certificate": bound_intervals(samples, 0.01),
                                   "poses_restored": True})
    require(source.read_bytes() == original, "Canonical changed during isolated check")
    output["native_exact_sample_count"] = sum(len(cap["native_exact_samples"]) for cap in output["caps"])
    output["terminal_interval_count"] = sum(len(cap["continuous_interval_certificate"]) for cap in output["caps"])
    output["minimum_native_sampled_clearance_mm"] = min(
        separation(sample["native_pair"])[0] for cap in output["caps"] for sample in cap["native_exact_samples"])
    output["minimum_positive_interval_bound_mm"] = min(
        interval["positive_clearance_lower_bound_mm"] for cap in output["caps"]
        for interval in cap["continuous_interval_certificate"])
    output["all_four_cap_frame_pairs_continuously_clear"] = True
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.output), "sample_count": output["native_exact_sample_count"],
                      "minimum_positive_bound_mm": output["minimum_positive_interval_bound_mm"]}), flush=True)


if __name__ == "__main__":
    main()
