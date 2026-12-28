"""Refresh current holder exports and verify retained print-gate native meshes.

Load the saved native model text unchanged in one owned headless CAD helper.
Never route to a desktop, author geometry, save the model, or run a migration.
All native checks finish before current holder files and their register change.
The final JSON contains only current qualification metadata, never geometry.

Example:
  python -B tools/validate_current_native_exports.py --revision S28 \
    --expected-source-sha256 SHA256
"""

from __future__ import annotations

import argparse
import copy
from datetime import datetime
import hashlib
import io
import json
import math
from pathlib import Path
import re
import sys
import tempfile
import zipfile

sys.dont_write_bytecode = True
from native_cad_client import DEFAULT_EXECUTABLE, NativeCadClient, compact, find_base64
from native_stl_payload import compare, payload


REFIT = Path("design/interior-refit-2026-10-10")
MODEL = Path("Roller-300.nbcad")
REGISTRY = REFIT / "native-exports.json"
VALIDATION = REFIT / "validation-summary.json"
MESH_MANIFEST = Path("first-prints/meshes/manifest.json")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def owned_path(root: Path, relative: str | Path, directory: Path) -> Path:
    target = (root / relative).resolve()
    boundary = (root / directory).resolve()
    require(boundary.is_relative_to(root) and target.is_relative_to(boundary),
            f"Current artifact path escapes its owned directory: {relative}")
    return target


def checked_call(client: NativeCadClient, operation: str, arguments: dict) -> dict:
    try:
        result = client.call(operation, arguments)
    except RuntimeError as error:
        raise RuntimeError(f"{operation} {json.dumps(compact(arguments), separators=(',', ':'))}: {error}") from error
    require(isinstance(result, dict), f"{operation}: expected an object response")
    require(result.get("ok") is not False and result.get("success") is not False
            and result.get("status") not in {"failed", "error", "pending", "busy"},
            f"{operation}: native operation did not complete: {json.dumps(compact(result))[:900]}")
    return result


def native_bytes(client: NativeCadClient, operation: str, arguments: dict) -> bytes:
    _, data = find_base64(checked_call(client, operation, arguments))
    require(bool(data), f"{operation}: native export is empty")
    return data


def verify_3mf(data: bytes) -> None:
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        require(archive.testzip() is None, "Current native 3MF has a failed ZIP CRC")
        require("[Content_Types].xml" in archive.namelist()
                and any(name.lower().endswith(".model") for name in archive.namelist()),
                "Current native 3MF has no model/content-type entries")


def closed_step(data: bytes, body_id: int) -> dict:
    text = data.decode("ascii")
    require(text.lstrip().startswith("ISO-10303-21;"), f"Body {body_id}: not a STEP export")
    counts = {
        "manifold_solid_brep_count": len(re.findall(r"\bMANIFOLD_SOLID_BREP\s*\(", text)),
        "closed_shell_count": len(re.findall(r"\bCLOSED_SHELL\s*\(", text)),
    }
    require(all(count == 1 for count in counts.values()),
            f"Body {body_id}: expected one manifold solid/closed shell, got {counts}")
    return {**counts, "native_operation": "solid_export_step", "bytes": len(data)}


def load_inputs(root: Path, expected_sha: str, expected_features: int, expected_views: int) -> dict:
    source = root / MODEL
    source_bytes = source.read_bytes()
    require(digest(source_bytes) == expected_sha, "Canonical source SHA256 differs from the requested snapshot")
    with zipfile.ZipFile(io.BytesIO(source_bytes)) as archive:
        require(archive.testzip() is None, "Canonical native container has a failed ZIP CRC")
        manifest = json.loads(archive.read("manifest.json"))
        require(manifest.get("format") == "limo-cad-project", "Unexpected native container format")
        raw_model = archive.read(manifest["model"]).decode("utf-8")
    model = json.loads(raw_model)
    features = model["document"]["history"]["features"]
    require(len(features) == expected_features and len({f["id"] for f in features}) == expected_features,
            "Saved feature count/IDs differ from the expected current model")
    require(all(f.get("status", {}).get("state") == "ok" for f in features),
            "Saved model contains a non-ok feature")
    require(len(model["views"]) == expected_views
            and len({view["name"] for view in model["views"]}) == expected_views,
            "Saved named-view count/uniqueness differs from the expected current model")
    registry_path = owned_path(root, REGISTRY, REFIT)
    registry_bytes = registry_path.read_bytes()
    registry = json.loads(registry_bytes)
    require(isinstance(registry, list) and len(registry) == 9, "Expected nine current holder export entries")
    require(len({entry["file"] for entry in registry}) == 9, "Holder export paths are duplicated")
    stl_entries = [entry for entry in registry if entry["operation"] == "solid_export_stl"]
    three_mf_entries = [entry for entry in registry if entry["operation"] == "solid_export_3mf"]
    require(len(stl_entries) == 5 and len(three_mf_entries) == 4,
            "Current holder export register must contain five STLs and four 3MFs")
    require({tuple(entry["arguments"]["body_ids"]) for entry in stl_entries}
            == {(505,), (558,), (575,), (591,), (664,)}, "Current holder body IDs differ")
    definition_args = copy.deepcopy(stl_entries[0]["arguments"])
    require(definition_args.get("scope") == "definition", "Holder STL arguments must use definition scope")
    definition_args.pop("body_ids")
    holders = {}
    for entry in registry:
        operation, arguments = entry["operation"], entry["arguments"]
        require("session_id" not in arguments, "Desktop sessions are forbidden in current exports")
        expected_suffix = ".stl" if operation == "solid_export_stl" else ".3mf"
        require(Path(entry["file"]).suffix.lower() == expected_suffix, "Holder export suffix/operation differs")
        path = owned_path(root, entry["file"], REFIT / "native")
        retained = path.read_bytes()
        require(digest(retained) == entry["sha256"], f"Retained holder bytes differ: {entry['file']}")
        holders[entry["file"]] = retained
        if operation == "solid_export_stl":
            other = copy.deepcopy(arguments)
            other.pop("body_ids")
            require(other == definition_args, "Holder definition STL arguments differ")
        else:
            require(arguments.get("named_view") in {view["name"] for view in model["views"]},
                    f"Holder print named view is missing: {entry['file']}")
    validation_bytes = (root / VALIDATION).read_bytes()
    validation = json.loads(validation_bytes)
    meshes = validation["checks"]["current_native_definition_meshes"]
    manifest_bytes = (root / MESH_MANIFEST).read_bytes()
    mesh_manifest = json.loads(manifest_bytes)
    retained_manifest = {entry["native_body_id"]: entry for entry in mesh_manifest["meshes"]}
    expected_ids = {10, 13, 301, 367, 373, 376, 377, 378, 383, 437, 9}
    require(len(meshes) == 11 and {entry["body_id"] for entry in meshes} == expected_ids
            and len(retained_manifest) == 11 and set(retained_manifest) == expected_ids,
            "Current print-gate mesh set differs from its eleven retained definitions")
    gate_meshes = {}
    for entry in meshes:
        retained_entry = retained_manifest[entry["body_id"]]
        require(entry["file"] == retained_entry["file"], "Print-gate mesh path differs between registers")
        data = owned_path(root, entry["file"], Path("first-prints/meshes")).read_bytes()
        require(digest(data) == retained_entry["sha256"], f"Retained print-gate bytes differ: {entry['file']}")
        decoded = payload(data)
        vertex_sha = digest(decoded["vertex_bytes"])
        require(vertex_sha == retained_entry["ordered_float32_vertex_payload_sha256"]
                == entry["retained_vertex_payload_sha256"], "Retained print-gate vertex binding differs")
        require(decoded["triangle_count"] == retained_entry["triangles"], "Retained print-gate triangle count differs")
        gate_meshes[entry["body_id"]] = data
    return {
        "raw_model": raw_model, "model": model, "registry": registry, "registry_bytes": registry_bytes,
        "definition_args": definition_args, "holders": holders, "meshes": meshes,
        "gate_meshes": gate_meshes, "validation_bytes": validation_bytes,
        "manifest_bytes": manifest_bytes,
    }


def validate_and_export(args: argparse.Namespace) -> dict:
    root = args.root.resolve()
    current = load_inputs(root, args.expected_source_sha256, args.expected_features, args.expected_views)
    export_records, mesh_records, closed_solids = [], [], {}
    cassette_layout = None
    updated_registry = copy.deepcopy(current["registry"])
    # Staging is ephemeral and contains only this run's newly generated bytes.
    with tempfile.TemporaryDirectory(prefix="roller300-current-native-") as temporary:
        staging = Path(temporary)
        staged = {}
        with NativeCadClient(args.executable, timeout_seconds=args.timeout_seconds) as client:
            loaded = checked_call(client, "cad_load_project_model", {"model_json": current["raw_model"]})
            features = loaded["document"]["features"]
            feature_errors = sum(feature.get("status", {}).get("state") != "ok" for feature in features)
            require(len(features) == args.expected_features and feature_errors == 0,
                    f"Native replay feature check failed: {len(features)} features/{feature_errors} errors")
            del loaded
            metrics = checked_call(client, "cad_compare_solids", {})
            require(metrics.get("error_count") == 0 and metrics.get("body_count") == args.expected_bodies,
                    f"Native body check failed: {metrics.get('body_count')} bodies/{metrics.get('error_count')} errors")
            native_body_count = metrics["body_count"]
            active_bodies = {body["id"] for body in metrics["bodies"]}
            del metrics
            for body_id in (32, 505, 664):
                step = native_bytes(client, "solid_export_step", {"body_ids": [body_id]})
                closed_solids[str(body_id)] = closed_step(step, body_id)
            if args.verify_cassette_layout:
                moving = {269, 272, 273, 281}
                structure = current["model"]["assembly"]["component_structure"]
                definitions = {item["id"]: item for item in structure["definitions"]}
                excluded = set(args.exclude_planning_occurrence_ids)
                occurrences = {item["id"]: item for item in structure["occurrences"]}
                require(excluded.isdisjoint(moving) and excluded <= occurrences.keys(),
                        "Planning exclusions are missing or overlap the cassette")
                require(all(occurrences[item]["name"].startswith("HOLD ")
                            and definitions[occurrences[item]["component_id"]]["name"].startswith("HOLD ")
                            for item in excluded), "Only named HOLD planning reservations may be excluded")
                retained = [item["id"] for item in structure["occurrences"]
                            if item["id"] not in moving | excluded and active_bodies.intersection(
                                definitions[item["component_id"]]["body_ids"])]
                samples = []
                for occurrence_id in retained:
                    # Query only external pairs. Grouping all four references
                    # repeats their intentional internal overlaps for each
                    # obstacle and can dominate native Boolean runtime.
                    pairs = []
                    for moving_id in sorted(moving):
                        if args.static_checkpoint:
                            args.static_checkpoint.write_text(json.dumps({
                                "source_sha256": args.expected_source_sha256,
                                "completed_obstacle_samples": samples,
                                "current_obstacle_completed_pairs": pairs,
                                "pending_occurrence_ids": [moving_id, occurrence_id],
                                "inspection_complete": False,
                            }, separators=(",", ":")) + "\n", encoding="utf-8")
                        check = checked_call(client, "assembly_interference_check", {
                            "occurrence_ids": [moving_id, occurrence_id],
                            "clearance_threshold_mm": 1000})
                        require(check.get("exact") is True, "Cassette layout check is not exact")
                        require(len(check["pairs"]) == 1, "External static query pair count differs")
                        pairs.extend(check["pairs"])
                    require({frozenset((pair["occurrence_a"], pair["occurrence_b"])) for pair in pairs}
                            == {frozenset((moving_id, occurrence_id)) for moving_id in moving}
                            and len(pairs) == len(moving), "Cassette layout pair coverage is incomplete")
                    for pair in pairs:
                        distance, volume = pair["minimum_clearance_mm"], pair["overlap_volume_mm3"]
                        require(isinstance(distance, (int, float)) and math.isfinite(distance)
                                and distance >= 0 and isinstance(volume, (int, float))
                                and math.isfinite(volume) and volume == 0
                                and pair.get("interfering") is False,
                                f"Cassette layout interference or invalid result: {pair}")
                    samples.append({"stationary_occurrence_id": occurrence_id,
                                    "exact": True, "pairs": pairs})
                cassette_layout = {"moving_occurrence_ids": sorted(moving),
                    "stationary_occurrence_ids": retained, "samples": samples,
                    "excluded_planning_occurrence_ids": sorted(excluded),
                    "exact_pair_count": len(retained) * len(moving), "interference_count": 0,
                    "scope": "Assembled cassette and three board/allocation references against every other active physical/baseline-reference occurrence, including the alternative fixture as a conservative superset. Explicit named HOLD packing reservations have separate connector checks. Internal co-moving reference overlaps, complete plugs and service paths are outside this static check."}
                if args.static_checkpoint:
                    args.static_checkpoint.write_text(json.dumps({
                        "source_sha256": args.expected_source_sha256,
                        "completed_static_layout": cassette_layout,
                        "inspection_complete": True,
                    }, separators=(",", ":")) + "\n", encoding="utf-8")
            for entry in current["meshes"]:
                body_id = entry["body_id"]
                arguments = {**current["definition_args"], "body_ids": [body_id]}
                mesh = native_bytes(client, "solid_export_stl", arguments)
                comparison = compare(mesh, current["gate_meshes"][body_id])
                require(comparison["ordered_float32_vertices_match"],
                        f"Current native print-gate body {body_id} changed; no holder artifacts were committed")
                mesh_records.append({"body_id": body_id, "file": entry["file"], **comparison})
            for index, entry in enumerate(updated_registry):
                arguments = copy.deepcopy(entry["arguments"])
                exported = native_bytes(client, entry["operation"], arguments)
                record = {"file": entry["file"], "operation": entry["operation"], "bytes": len(exported)}
                if entry["operation"] == "solid_export_stl":
                    comparison = compare(exported, current["holders"][entry["file"]])
                    body_id = arguments["body_ids"][0]
                    require(body_id in args.changed_holder_body_ids or comparison["ordered_float32_vertices_match"],
                            f"Unexpected holder definition change in body {body_id}; nothing committed")
                    # Publish only current holder metadata, not the superseded
                    # cradle's payload/hash or historical export differences.
                    current_mesh = payload(exported)
                    record.update(body_id=body_id, encoding=current_mesh["encoding"],
                                  triangle_count=current_mesh["triangle_count"],
                                  ordered_vertex_payload_sha256=digest(current_mesh["vertex_bytes"]))
                    if body_id not in args.changed_holder_body_ids:
                        record["unchanged_definition_verified"] = True
                else:
                    verify_3mf(exported)
                    record["zip_crc_verified"] = True
                entry["sha256"] = digest(exported)
                record["sha256"] = entry["sha256"]
                path = staging / f"{index}{Path(entry['file']).suffix}"
                path.write_bytes(exported)
                staged[entry["file"]] = path
                export_records.append(record)
        # Refuse to overwrite files changed by another participant during replay.
        require(digest((root / MODEL).read_bytes()) == args.expected_source_sha256,
                "Canonical source changed during native qualification; nothing committed")
        require((root / REGISTRY).read_bytes() == current["registry_bytes"]
                and (root / VALIDATION).read_bytes() == current["validation_bytes"]
                and (root / MESH_MANIFEST).read_bytes() == current["manifest_bytes"],
                "Current input registers changed during native qualification; nothing committed")
        for relative, retained in current["holders"].items():
            require(owned_path(root, relative, REFIT / "native").read_bytes() == retained,
                    f"Current holder artifact changed during qualification: {relative}; nothing committed")
        for body_id, retained in current["gate_meshes"].items():
            entry = next(item for item in current["meshes"] if item["body_id"] == body_id)
            require(owned_path(root, entry["file"], Path("first-prints/meshes")).read_bytes() == retained,
                    f"Print-gate artifact changed during qualification: {entry['file']}; nothing committed")
        registry_output = staging / "native-exports.json"
        registry_output.write_text(json.dumps(updated_registry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        # Each replacement is atomic; the manifest is replaced last. A disk error
        # during this short commit is a failure, not a successful qualification.
        for relative, path in staged.items():
            path.replace(owned_path(root, relative, REFIT / "native"))
        registry_output.replace(owned_path(root, REGISTRY, REFIT))
    require(digest((root / MODEL).read_bytes()) == args.expected_source_sha256,
            "Canonical source changed while exports were committed; do not use this result as a current binding")
    return {
        "schema_version": 1, "date_local": datetime.now().astimezone().date().isoformat(),
        "revision": args.revision, "source": MODEL.as_posix(), "source_sha256": args.expected_source_sha256,
        "features": args.expected_features, "feature_errors": 0, "native_named_views": args.expected_views,
        "native_body_count": native_body_count, "native_body_errors": 0,
        "current_native_closed_solids": closed_solids,
        "current_cassette_layout": cassette_layout,
        "current_native_definition_meshes": mesh_records, "current_native_holder_exports": export_records,
        "export_register": {"path": REGISTRY.as_posix(), "sha256": digest((root / REGISTRY).read_bytes())},
        "canonical_unchanged": True, "desktop_operations": False, "physical_print": False,
        "scope": "Saved-model native replay, three STEP closed-solid counts, optional exact static cassette layout, eleven unchanged definition vertex payloads and nine current HOLD exports. No service-path, slicing, physical fit or powered qualification.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--revision", required=True, help="Current saved revision label, for example S28")
    parser.add_argument("--expected-source-sha256", required=True)
    parser.add_argument("--expected-features", type=int, default=2589)
    parser.add_argument("--expected-views", type=int, default=33)
    parser.add_argument("--expected-bodies", type=int, default=71)
    parser.add_argument("--changed-holder-body-ids", type=int, nargs="+", default=[],
                        help="Explicitly allowed changed holder definitions; all others must retain vertex payloads")
    parser.add_argument("--verify-cassette-layout", action="store_true",
                        help="Check all cassette/board references against every retained active occurrence")
    parser.add_argument("--static-checkpoint", type=Path,
                        help="Optional diagnostic output for completed static pairs and the next pair; never a qualification input")
    parser.add_argument("--exclude-planning-occurrence-ids", type=int, nargs="*", default=[],
                        help="Explicit named HOLD connector planning occurrences, checked separately")
    parser.add_argument("--executable", type=Path, default=DEFAULT_EXECUTABLE)
    parser.add_argument("--timeout-seconds", type=float, default=120)
    args = parser.parse_args()
    if re.fullmatch(r"[a-f0-9]{64}", args.expected_source_sha256) is None:
        parser.error("--expected-source-sha256 must be a lowercase SHA256")
    if not math.isfinite(args.timeout_seconds) or args.timeout_seconds <= 0:
        parser.error("--timeout-seconds must be a finite positive number")
    if any(value <= 0 for value in (args.expected_features, args.expected_views, args.expected_bodies)):
        parser.error("Expected feature/view/body counts must be positive")
    if not set(args.changed_holder_body_ids).issubset({505, 558, 575, 591, 664}):
        parser.error("--changed-holder-body-ids must be existing holder definition IDs")
    try:
        print(json.dumps(validate_and_export(args), separators=(",", ":")))
        return 0
    except (OSError, RuntimeError, ValueError, KeyError, TypeError, AssertionError,
            zipfile.BadZipFile, UnicodeError) as error:
        print(json.dumps({"status": "failed", "error": str(error)[:1800],
                          "current_qualification_complete": False}, separators=(",", ":")))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
