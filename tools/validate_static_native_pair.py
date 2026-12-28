"""Inspect one source-bound static native STEP pair in an owned helper.

The direct exact result is retained unchanged. If that query times out or gives
no positive separation, a second owned scene can certify the native right-body
enclosure and query its separation instead; this never invents a direct minimum.
"""

import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import time

from native_cad_client import NativeCadClient, NativeCadTimeoutError
from validate_added_material_drive_sweep import (
    VerifiedNativeSourceEnclosures, digest, exact_native_pair, occurrence_map)
from validate_frame_adjustment import import_one
from validate_service_access import checked, require, separation


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--expected-source-sha256", required=True)
    for side in ("left", "right"):
        parser.add_argument("--" + side + "-body", type=int, required=True)
        parser.add_argument("--" + side + "-occurrence", type=int, required=True)
        parser.add_argument("--" + side + "-step", type=Path, required=True)
        parser.add_argument("--" + side + "-sha256", required=True)
    parser.add_argument("--timeout-seconds", type=float, default=360)
    parser.add_argument("--padding-mm", type=float, default=.1)
    parser.add_argument("--numeric-margin-mm", type=float, default=.01)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--verified-enclosure-only", action="store_true",
                        help="Use when the same direct pair is already pending in another owned helper")
    args = parser.parse_args()
    require(all(math.isfinite(value) and value > 0 for value in
                (args.timeout_seconds, args.padding_mm, args.numeric_margin_mm)),
            "Static native proof timeout and margins must be finite and positive")
    source = args.root / "Roller-300.nbcad"
    require(digest(source) == args.expected_source_sha256, "Saved source binding differs")
    inputs = [{"semantic_body": args.left_body, "canonical_occurrence": args.left_occurrence,
               "path": args.left_step, "sha256": args.left_sha256},
              {"semantic_body": args.right_body, "canonical_occurrence": args.right_occurrence,
               "path": args.right_step, "sha256": args.right_sha256}]
    require(args.left_body != args.right_body and args.output.resolve() != source.resolve(),
            "Invalid static pair or output")
    require(all(digest(row["path"]) == row["sha256"] for row in inputs), "STEP binding differs")
    output = {"schema_version": 1, "record_kind": "Isolated exact native static semantic pair proof",
              "source": "Roller-300.nbcad", "source_sha256": args.expected_source_sha256,
              "checked_at_utc": datetime.now(timezone.utc).isoformat(),
              "canonical_semantic_body_pair": [args.left_body, args.right_body],
              "canonical_occurrence_pair": [args.left_occurrence, args.right_occurrence],
              "static_only": True, "continuous_service_qualified": False,
              "physical_fit": False, "shared_desktop_modified": False,
              "native_query_timeout_seconds": args.timeout_seconds,
              "numeric_margin_mm": args.numeric_margin_mm, "native_scenes": [],
              "inspection_complete": False}

    def checkpoint():
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")

    def imports(client, phase):
        native = {}
        for row in inputs:
            native[row["semantic_body"]] = import_one(client, row["path"])
            require(digest(row["path"]) == row["sha256"], "STEP changed during native import")
        occurrences = occurrence_map(client)
        metrics = checked(client, "cad_compare_solids")
        require(metrics["error_count"] == 0, "Imported native static scene contains body errors")
        scene = {"phase": phase, "native_executable_sha256": digest(Path(client._process.args[0])),
                 "semantic_native_correspondence": [
                     {"semantic_body": row["semantic_body"],
                      "canonical_occurrence": row["canonical_occurrence"],
                      "STEP_sha256": row["sha256"], "STEP_bytes": row["path"].stat().st_size,
                      "native_body": native[row["semantic_body"]],
                      "native_occurrence": occurrences[native[row["semantic_body"]]],
                      "native_metrics": next(metric for metric in metrics["bodies"]
                                             if metric["id"] == native[row["semantic_body"]])}
                     for row in inputs]}
        output["native_scenes"].append(scene)
        checkpoint()
        return native, scene

    positive = False
    if args.verified_enclosure_only:
        output["direct_native_query_separately_pending_at_proof_time"] = True
        output["direct_native_query_note"] = "Direct pair is handled by a separately owned scene; no direct distance is claimed here."
    else:
        try:
            with NativeCadClient(timeout_seconds=args.timeout_seconds) as client:
                native, scene = imports(client, "direct_static_pair")
                print("Direct native static pair query starting", flush=True)
                start = time.monotonic()
                pair = exact_native_pair(client, native[args.left_body], native[args.right_body])
                output["direct_native_query_elapsed_seconds"] = time.monotonic() - start
                output["direct_native_exact_pair"] = pair
                checkpoint()
                distance, collision = separation(pair)
                require(not collision, "Actual native static semantic pair has volumetric interference")
                positive = distance > args.numeric_margin_mm
                if positive:
                    output["distance_basis"] = "direct_native_exact"
                    output["verified_positive_clearance_lower_bound_mm"] = distance - args.numeric_margin_mm
            scene["owned_native_helper_closed"] = True
        except NativeCadTimeoutError as error:
            output["direct_native_query_timed_out"] = True
            output["direct_native_query_error"] = str(error)
            if output["native_scenes"]:
                output["native_scenes"][-1]["owned_native_helper_closed"] = True
    checkpoint()
    if not positive:
        with NativeCadClient(timeout_seconds=args.timeout_seconds) as client:
            native, scene = imports(client, "verified_finite_enclosure_static_pair")
            output["verified_native_source_enclosures"] = []
            enclosures = VerifiedNativeSourceEnclosures(client,
                {args.right_body: {"path": str(args.right_step), "sha256": args.right_sha256}},
                native, args.padding_mm, output["verified_native_source_enclosures"])
            enclosure = enclosures.get(args.right_body)
            checkpoint()
            print("Verified native finite enclosure/static pair query starting", flush=True)
            pair = exact_native_pair(client, native[args.left_body], enclosure)
            output["native_left_vs_verified_right_enclosure_pair"] = pair
            distance, collision = separation(pair)
            require(not collision and distance > args.numeric_margin_mm,
                    "Native finite enclosure does not prove positive separation")
            output["distance_basis"] = "verified_native_enclosure"
            output["verified_positive_clearance_lower_bound_mm"] = distance - args.numeric_margin_mm
            output["direct_native_distance_or_query_requires_anomaly_review"] = True
        scene["owned_native_helper_closed"] = True
    require(digest(source) == args.expected_source_sha256, "Saved source changed during static inspection")
    output["all_owned_native_helpers_closed"] = True
    output["canonical_saved_source_unchanged"] = True
    output["positively_clear_static_pair"] = True
    output["inspection_complete"] = True
    checkpoint()
    print(json.dumps({"output": str(args.output), "distance_basis": output["distance_basis"],
                      "verified_bound_mm": output["verified_positive_clearance_lower_bound_mm"]}), flush=True)


if __name__ == "__main__":
    main()
