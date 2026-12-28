"""Bounded native DS4 housing/frame pose counterexamples; no motion qualification.

Uses an owned installed CAD helper. Preserves all saved models and prior proofs.
Three installation poses plus the seated pose are observations, never a path proof.
"""
from datetime import datetime, timezone
import json
from pathlib import Path

from native_cad_client import NativeCadClient, DEFAULT_EXECUTABLE
from refine_drive_stack_ds4 import runtime_binding
from verify_drive_stack_chassis import (
    Audit, GEOMETRY, IDENTITY, STUDY, bind, bound_path, need, project, replay, sha,
)

HANDOFF_SHA = "a6d675863536f999ac9a69656a4597676cf9052c902ca9439191a0aefd09b801"
OUTPUT = STUDY / "native-DS4-installation-scout.json"
LIMIT = 512 * 1024


def main():
    proof_path = STUDY / "native-DS4-export-handoff.json"
    need(sha(proof_path) == HANDOFF_SHA and not OUTPUT.exists(), "Changed input or existing output")
    proof = json.loads(proof_path.read_text(encoding="utf-8"))
    source = bound_path(proof["native_project"])
    model, raw = project(source)
    runtime = runtime_binding()
    need(runtime["sha256"] == proof["native_runtime"]["sha256"]
         and runtime["manifest_sha256"] == proof["native_runtime"]["manifest_sha256"],
         "Different installed runtime")
    record = {
        "schema": "roller300.drive-stack-installation-scout.v1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "run_complete": False, "status": "RUNNING; no installation path claim",
        "inputs": {"handoff": bind(proof_path), "native": bind(source), "tool": bind(__file__),
                   "shared_audit": bind(Path(__file__).with_name("verify_drive_stack_chassis.py"))},
        "native_runtime": runtime, "native_boolean_ledger": [], "poses": [], "controls": [],
        "scope": "Housing alone versus frame; failure suffices to reject a housing path. Caps, bearings and engaged hardware are not qualified by this scout.",
        "installation_path_qualified": False, "physical_release": "HOLD",
        "saved_CAD_written": False, "GUI_touched": False,
    }

    def save():
        data = (json.dumps(record, indent=2) + "\n").encode()
        need(len(data) <= LIMIT, "Scout report budget")
        existing = sum(p.stat().st_size for p in STUDY.rglob("*") if p.is_file() and p != OUTPUT)
        need(existing + len(data) <= 64 * 1024 * 1024, "Study output budget")
        OUTPUT.write_bytes(data)

    save()
    try:
        with NativeCadClient(timeout_seconds=300) as client:
            record["independent_replay"] = replay(client, model, raw, "DS4 installation scout")
            audit = Audit(client, record)
            audit.metrics()
            housing = proof["parts"]["bearing-housing"]
            frame = proof["parts"]["candidate-frame"]

            def placed(offset):
                before = set(audit.ids)
                args = {"body_ids": [housing], **IDENTITY,
                        "translation": dict(zip(("x", "y", "z"), offset))}
                client.call("solid_move_copy", args)
                body, _ = audit.added(before)
                return body

            positive = audit.boolean(housing, housing, "intersect", "control:identical-housing")
            need(positive["empty_native_topology"] is False, "Positive Common control failed")
            far = placed([1000, 0, 0])
            negative = audit.boolean(far, frame, "intersect", "control:remote-housing-frame")
            need(negative["empty_native_topology"] is True, "Disjoint Common control failed")
            record["controls"] = [positive["id"], negative["id"]]
            for label, offset in [
                ("seated", [0, 0, 0]),
                ("lift-half-mm", [0, 0, .5]),
                ("outboard-slide-lifted", [0, 34.571, .5]),
                ("inboard-slide-lifted", [0, -34.571, .5]),
            ]:
                body = placed(offset)
                common = audit.boolean(body, frame, "intersect", "pose:" + label)
                row = {"label": label, "translation_XYZ_mm": offset,
                       "actual_moving_body_id": body, "actual_frame_body_id": frame,
                       "Common_ledger_id": common["id"],
                       "literal_empty_Common": common["empty_native_topology"],
                       "continuous_motion_qualified": False}
                record["poses"].append(row)
                save()
                print(json.dumps(row), flush=True)
            final = json.loads(client.call("cad_project_model", {})["value"])
            need(all(final[k][:len(model[k])] == model[k] for k in GEOMETRY), "Source geometry changed")
            need(final["views"] == model["views"], "Source views changed")
            original_history = model["document"]["history"]["features"]
            need(final["document"]["history"]["features"][:len(original_history)] == original_history,
                 "Source history changed")
            need(client.call("cad_compare_solids", {})["error_count"] == 0, "Native feature error")
            record["source_prefixes_preserved"] = True
        record["owned_helper_closed"] = True
        need(sha(source) == proof["native_project"]["sha256"], "Saved native source changed")
        record.update(run_complete=True, status="POSE SCOUT COMPLETE; installation path remains unqualified")
        save()
    except Exception as error:
        record.update(status="FAILED/INCOMPLETE", failure={"type": type(error).__name__, "message": str(error)[:1200]})
        save()
        raise


if __name__ == "__main__":
    main()
