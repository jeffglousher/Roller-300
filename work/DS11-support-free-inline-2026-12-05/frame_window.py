"""Independent fit screen for the inline servo corridor on both sides."""
import json
from pathlib import Path
import sys
import zipfile

WORK=Path(__file__).resolve().parent
sys.path.insert(0,str(WORK.parent/"DS10-review-2026-12-05"))
from inline_native import Layout, file_ref
from native_review import import_part, runtime_receipt
from slice_review import ROOT, STUDY, sha
from native_cad_client import NativeCadClient
from verify_drive_stack_chassis_complete import Audit


def main():
    folder=WORK/"frame-window-r2"
    folder.mkdir()
    report={"status":"in progress","native_runtime":runtime_receipt(),"native_boolean_ledger":[],
            "checks":[],"scope":"Both servo bodies relocated coaxially. Check the smallest rectangular process proof used here for one-side staged removal. Frame trim is a comparison witness and has no structural or print release."}
    dest=folder/"native-receipt.json"
    def save():
        dest.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    try:
        with NativeCadClient(timeout_seconds=90) as c:
            audit=Audit(c,report)
            audit.metrics()
            original=import_part(audit,"candidate-frame")
            frame=audit.copy(original)
            r3=json.loads((WORK/"r3/native-receipt.json").read_text())
            donors=json.loads((STUDY/"native-DS10-authoring.json").read_text())
            refs={x["s31_source_body_id"]:x for x in donors["retained_S31_native_imports"]}
            ids={}
            a=Layout(c)
            with zipfile.ZipFile(ROOT/"work/native-verifier-cache/S31-36d1d909-95eed7b2.zip") as archive:
                for label,index,shift in (("left servo",12,[-49.67225647,7.8,0]),
                                           ("right servo",29,[-49.67225647,-7.8,0])):
                    ref=refs[index]
                    raw=archive.read(ref["member"])
                    assert sha(raw)==ref["payload_sha256"]
                    ids[label]=import_part(audit,label,raw)
                    a.move(ids[label],shift)
                    audit.metrics()
            def native_file(role):
                data=next(x["step"] for k,x in r3["print_parts"].items() if k==role)
                raw=(WORK/data["file"]).read_bytes()
                assert sha(raw)==data["sha256"]
                return import_part(audit,role,raw)
            adapter=native_file("inline-horn-adapter")
            receiver=native_file("inline-drive-receiver")
            solid_metrics=audit.metrics()
            report["imports"]=audit.imports
            for label in ("left servo","right servo"):
                bbox=solid_metrics[ids[label]]
                assert max(abs(bbox[x][0]) for x in ("bbox_min","bbox_max"))<10.01, bbox

            # Up to 13 mm of disengagement plus a staged open bay for the body.
            # With the opposite servo seated, case clearance on centerline is
            # still positive. For one-side removal the opposite drive stays fixed.
            a.ids=set(audit.ids)
            window=a.box("Low-spine bypass packaging study",[-11,-17,84],[22,34,59])
            a.combine(frame,window,"cut")
            audit.metrics()
            for name,visible in (("Inline servos or center-web interference", [original,*ids.values()]),
                                 ("Inline servos with local window witness",[frame,*ids.values(),adapter,receiver])):
                c.call("upsert_named_view",{"name":name,"visible_body_ids":visible,
                    "camera":{"position":[161,191,237],"target":[0,15,112],"up":[0,0,1]}})
            c.call("recall_named_view",{"name":"Inline servos with local window witness"})
            model=folder/"DS11-inline-servo-corridor-study.limo"
            a.save(model)
            report["model"]=file_ref(model)
            save()

            def check(label,x,y,operation="intersect",empty=True):
                audit.metrics()
                row=audit.boolean(x,y,operation,label)
                ok=row["empty_native_topology"]==empty
                report["checks"].append({"label":label,"ledger":row["id"],"pass":ok})
                print("PASS" if ok else "FINDING",label,flush=True)
                save()
                return ok
            assert check("Left servo positive self Common",ids["left servo"],ids["left servo"],empty=False)
            assert check("Opposite seated servo cases clear",ids["left servo"],ids["right servo"])
            for side,lo,hi,other in (("left",-5,50,"right"),("right",-50,5,"left")):
                servo=ids[side+" servo"]
                check(side+" interference reproduced on DS10",servo,original,empty=False)
                check(side+" seated case versus local window",servo,frame)
                a.ids=set(audit.ids)
                sweep=a.box(side+" exact integer servo case sweep envelope",[-11,lo,84],[22,hi-lo,59])
                check(side+" case contained by sweep",servo,sweep,"cut")
                check(side+" 13 mm axial case removal vs window",sweep,frame)
                check(side+" case removal with opposite servo retained",sweep,ids[other+" servo"])
            check("Left adapter vs modified frame",adapter,frame)
            check("Left receiver vs modified frame",receiver,frame)
            report["status"]="geometry screened" if all(x["pass"] for x in report["checks"]) else "recorded with findings"
    except BaseException as exc:
        report.update(status="incomplete",failure=repr(exc)[:1600])
        raise
    finally:
        save()


if __name__=="__main__":
    main()
