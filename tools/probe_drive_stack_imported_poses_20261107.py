"""Early housing-only path rejection scout; sampled poses never prove motion."""
import json
from verify_drive_stack_chassis_complete import *
OUTPUT=STUDY/"native-imported-poses-2026-11-07.json"
def main():
    need(not OUTPUT.exists(),"Existing evidence")
    proof=json.loads((STUDY/"native-DS4-export-handoff.json").read_text())
    record={"run_complete":False,"physical_release":"HOLD","installation_qualified":False,
        "scope":"Bare housing only. No caps, bearings, hardware or intervening motion qualified.",
        "native_runtime_sha256":sha(DEFAULT_EXECUTABLE),"native_boolean_ledger":[],"poses":[],"sources":[]}
    try:
        with NativeCadClient(timeout_seconds=300) as client:
            audit=Audit(client,record);audit.metrics()
            parts={}
            for role in ("bearing-housing","candidate-frame"):
                ref=proof["exports"][role]["STEP"];path=bound_path(ref)
                record["sources"].append(bind(path))
                parts[role]=audit.import_step(role,path.read_bytes(),ref)
                control=audit.boolean(parts[role],parts[role],"intersect","identity:"+role)
                need(not control["empty_native_topology"],"Positive control failed:"+role)
            frame=parts["candidate-frame"]
            for side in ("left","right"):
                body=parts["bearing-housing"] if side=="left" else audit.copy(parts["bearing-housing"],mirror=True)
                for label,offset in (("seated",[0,0,0]),("lift-half-mm",[0,0,.5]),
                    ("outboard-slide-lifted",[0,34.571 if side=="left" else -34.571,.5]),
                    ("inboard-slide-lifted",[0,-34.571 if side=="left" else 34.571,.5]),("remote-negative",[1000,0,0])):
                    before=set(audit.ids)
                    client.call("solid_move_copy",{"body_ids":[body],**IDENTITY,"translation":dict(zip(("x","y","z"),offset))})
                    placed,_=audit.added(before)
                    common=audit.boolean(placed,frame,"intersect",side+":"+label)
                    record["poses"].append({"side":side,"label":label,"translation_mm":offset,
                        "native_Common_ledger_id":common["id"],"empty_Common":common["empty_native_topology"],"continuous_motion_qualified":False})
                    if label=="remote-negative":need(common["empty_native_topology"],"Negative control failed")
            record.update(run_complete=True,status="POSE OBSERVATIONS COMPLETE; populated assembly and motion unqualified")
    except BaseException as error:
        record.update(status="FAILED/INCOMPLETE",failure={"type":type(error).__name__,"message":str(error)[:1600]})
        raise
    finally:save_report(record,OUTPUT)
if __name__=="__main__":main()
