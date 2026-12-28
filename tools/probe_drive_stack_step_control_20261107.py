"""Isolate retained STEP housing identity-copy Common without replaying historical authoring."""
import json
from verify_drive_stack_chassis_complete import *
OUTPUT = STUDY/"native-step-control-2026-11-07.json"
def main():
    need(not OUTPUT.exists(), "Existing evidence")
    proof = json.loads((STUDY/"native-DS4-export-handoff.json").read_text())
    ref = proof["exports"]["bearing-housing"]["STEP"]
    source = bound_path(ref)
    record = {"run_complete":False, "physical_release":"HOLD", "native_boolean_ledger":[],
        "source":bind(source), "saved_models_written":False, "native_runtime_sha256":sha(DEFAULT_EXECUTABLE)}
    try:
        with NativeCadClient(timeout_seconds=300) as client:
            audit = Audit(client, record)
            audit.metrics()
            body = audit.import_step("bearing-housing", source.read_bytes(), ref)
            record["imported_source_metrics"] = audit.metrics()[body]
            copy = audit.copy(body)
            record["copied_metrics_before_common"] = audit.metrics()[copy]
            positive = audit.boolean(body, body, "intersect", "retained-STEP-housing-identity")
            record["positive_control_pass"] = not positive["empty_native_topology"]
        record.update(run_complete=True, source_preserved=sha(source)==ref["sha256"], status="DIAGNOSTIC COMPLETE; no installation claim")
    except BaseException as error:
        record.update(status="FAILED/INCOMPLETE",failure={"type":type(error).__name__,"message":str(error)[:1600]})
        raise
    finally:
        save_report(record, OUTPUT)
if __name__ == "__main__": main()
