"""Bounded read-only replay/control probe of installed native runtime."""
import json
from datetime import datetime, timezone
from verify_drive_stack_chassis_complete import *

OUTPUT = STUDY/"native-control-isolation-2026-11-07.json"
def main():
    need(not OUTPUT.exists(), "Existing evidence")
    record = {"created_at_utc": datetime.now(timezone.utc).isoformat(), "run_complete": False,
              "physical_release": "HOLD", "native_boolean_ledger": [], "saved_models_written": False}
    def save():
        save_report(record, OUTPUT)
    try:
        manifest_path = DEFAULT_EXECUTABLE.parent/"runtime-manifest.json"
        manifest = json.loads(manifest_path.read_text())
        for row in manifest["payload"]:
            path = (DEFAULT_EXECUTABLE.parent/row["path"]).resolve()
            need(path.is_relative_to(DEFAULT_EXECUTABLE.parent.resolve()) and sha(path) == row["sha256"], "Payload mismatch")
        record["native_runtime"] = {"path": str(DEFAULT_EXECUTABLE), "sha256": sha(DEFAULT_EXECUTABLE),
            "manifest_sha256": sha(manifest_path), "payload_count": len(manifest["payload"]), "all_payloads_verified": True,
            "source": manifest["source"]}
        proof = json.loads((STUDY/"native-DS4-export-handoff.json").read_text())
        source = bound_path(proof["native_project"])
        record["source"] = bind(source)
        model, raw = project(source)
        save()
        with NativeCadClient(timeout_seconds=300) as client:
            record["owned_helper_pid"] = client._process.pid
            record["DS4_replay"] = replay(client, model, raw, "DS4")
            save()
            audit = Audit(client, record)
            metrics = audit.metrics()
            housing = proof["parts"]["bearing-housing"]
            record["housing_source_metrics"] = metrics[housing]
            copy_id = audit.copy(housing)
            record["copy_metrics_before_common"] = audit.metrics()[copy_id]
            record["source_metrics_before_common"] = audit.metrics()[housing]
            record["source_copy_boundary"] = client.call("assembly_interference_check", {
                "body_ids": [housing,copy_id], "clearance_mm": 0.01})
            save()
            positive = audit.boolean(housing, housing, "intersect", "identical-housing")
            record["positive_housing_control_pass"] = not positive["empty_native_topology"]
            save()
            # Independent primitive control discriminates a source/copy problem from all Common operations.
            box = audit.primitive("runtime Common control", [1000,1000,1000], [2,2,2])
            positive_box = audit.boolean(box, box, "intersect", "identical-filled-box")
            record["positive_box_control_pass"] = not positive_box["empty_native_topology"]
            ref = proof["exports"]["bearing-housing"] if "exports" in proof else None
            record["proof_export_structure"] = list(proof)
            record["owned_helper_completed"] = True
        record["source_preserved"] = sha(source) == record["source"]["sha256"]
        record["run_complete"] = True
        record["status"] = "PROBE COMPLETE; controls determine eligibility; no installation claim"
        save()
    except BaseException as error:
        record.update(status="FAILED/INCOMPLETE", failure={"type":type(error).__name__,"message":str(error)[:1600]})
        save()
        raise
if __name__ == "__main__":
    main()
