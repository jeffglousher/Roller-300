"""Isolate retained STEP housing identity-copy Common without replaying historical authoring."""
import json
from verify_drive_stack_chassis_complete import *
from native_cad_client import find_base64
OUTPUT = STUDY/"native-roundtrip-control-2026-11-07.json"
def main():
    need(not OUTPUT.exists(), "Existing evidence")
    proof = json.loads((STUDY/"native-DS4-export-handoff.json").read_text())
    ref = proof["exports"]["bearing-housing"]["STEP"]
    source = bound_path(ref)
    record = {"run_complete":False, "physical_release":"HOLD", "native_boolean_ledger":[],
        "source":bind(source), "saved_models_written":False, "native_runtime_sha256":sha(DEFAULT_EXECUTABLE)}
    try:
        with NativeCadClient(timeout_seconds=300) as client:
            native = bound_path(proof["native_project"])
            model, raw = project(native)
            record["DS4_replay"] = replay(client, model, raw, "DS4 roundtrip")
            _, payload = find_base64(client.call("solid_export_step", {"body_ids":[proof["parts"]["bearing-housing"]]}))
            fresh = STUDY/"native/DS4-bearing-housing-runtime-2026-11-07.step"
            need(not fresh.exists(), "Existing export")
            need(sum(p.stat().st_size for p in STUDY.rglob("*") if p.is_file())+len(payload)+BUDGET <= STUDY_BUDGET, "Export budget")
            with fresh.open("xb") as stream: stream.write(payload)
            record["fresh_native_export"] = bind(fresh)
            client.call("cad_new_project", {})
            audit = Audit(client, record)
            audit.metrics()
            current = audit.import_step("current-housing", payload, bind(fresh))
            old = audit.import_step("retained-housing", source.read_bytes(), ref)
            common = audit.boolean(current,current,"intersect","fresh-roundtrip-identity")
            record["fresh_roundtrip_positive_pass"] = not common["empty_native_topology"]
            for label, first, second in (("current_minus_retained",current,old),("retained_minus_current",old,current)):
                cut = audit.boolean(first,second,"cut",label)
                record[label+"_empty"] = cut["empty_native_topology"]
        record.update(run_complete=True, source_preserved=sha(source)==ref["sha256"], status="DIAGNOSTIC COMPLETE; no installation claim")
    except BaseException as error:
        record.update(status="FAILED/INCOMPLETE",failure={"type":type(error).__name__,"message":str(error)[:1600]})
        raise
    finally:
        save_report(record, OUTPUT)
if __name__ == "__main__": main()
