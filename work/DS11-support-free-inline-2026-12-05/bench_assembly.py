"""Integrate the measured DS11 experiment into a one-drive native bench study."""
import json
import math
from pathlib import Path
import sys
import zipfile

WORK=Path(__file__).resolve().parent
sys.path.insert(0,str(WORK.parent/"DS10-review-2026-12-05"))
from inline_native import Layout, file_ref
from native_review import import_part, runtime_receipt, EXPORTS
from slice_review import ROOT, STUDY, read_ref, sha
from design_organic_wheel import mesh_review
from finish_organic_wheel_hardware import compact_native_stl
from native_cad_client import NativeCadClient, find_base64
from verify_drive_stack_chassis_complete import Audit


def main():
    folder=WORK/"bench"
    folder.mkdir()
    record={"status":"in progress","native_runtime":runtime_receipt(),"native_boolean_ledger":[],
            "checks":[],"print_parts":{},"sources":{},"physical_release":False,"print_support_allowed":False}
    out=folder/"native-receipt.json"
    def save():
        out.write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8")
    try:
        ds10=EXPORTS["selected_native"]
        canonical=file_ref_external=ROOT/"Roller-300.nbcad"
        canon=sha(canonical.read_bytes())
        read_ref(ds10)
        record["sources"].update(DS10=ds10,S31_sha256=canon)
        with NativeCadClient(timeout_seconds=100) as c:
            audit=Audit(c,record)
            audit.metrics()
            a=Layout(c)
            ids={}
            def add_revision(revision,role,label):
                evidence=WORK/revision/"native-receipt.json"
                receipt=json.loads(evidence.read_text())
                ref=receipt["print_parts"][role]["step"]
                raw=(WORK/ref["file"]).read_bytes()
                assert sha(raw)==ref["sha256"]
                ids[label]=audit.import_step(label,raw,{"path":ref["file"],"sha256":ref["sha256"]})
                if revision!="r3":
                    assert receipt["status"]=="geometry screened"
                record["sources"][revision]=file_ref(evidence)
                return ids[label]
            adapter=add_revision("r3","inline-horn-adapter","Horn adapter")
            a.ids=set(audit.ids)
            for i,(x,z) in enumerate((x,z) for x in (-8,8) for z in (115,131)):
                # A protruding button head would occupy the 0.4 mm face gap.
                tool=a.cone(f"M4 countersink {i}",53.3,55.65,4,8.7)
                a.move(tool,[x,0,z-123])
                a.combine(adapter,tool,"cut")
            name="flush-horn-adapter"
            _,raw=find_base64(c.call("solid_export_stl",{"body_ids":[adapter],"scope":"definition",
                "linear_deflection":.03,"angular_deflection":.15}))
            raw,_=compact_native_stl(raw)
            mesh=mesh_review(raw)
            assert mesh["connected_components"]==1 and mesh["boundary_edge_count"]==0 and mesh["nonmanifold_edge_count"]==0
            stl=folder/(name+".stl")
            stl.write_bytes(raw)
            _,step=find_base64(c.call("solid_export_step",{"body_ids":[adapter]}))
            step_path=folder/(name+".step")
            step_path.write_bytes(step)
            record["print_parts"][name]={"stl":file_ref(stl),"step":file_ref(step_path),"mesh":mesh,
                                        "orientations":["inboard down"]}
            audit.metrics()
            for role,label in (("straight-bearing-barrel","Barrel"),("flat-cap-inboard","Inboard cap"),
                               ("flat-cap-outboard","Outboard cap"),("outer-race-spacer","Outer race spacer")):
                add_revision("open-barrel-r2",role,label)
            receiver=add_revision("receiver-ramp-r2","ramped-inline-receiver","Receiver")
            for role,label in (("rotating-hub","Hub"),("bearing-reference-1","Inboard bearing"),
                               ("bearing-reference-2","Outboard bearing"),("inner-spacer","Inner race spacer")):
                ids[label]=import_part(audit,role)
            archive=ROOT/"work/native-verifier-cache/S31-36d1d909-95eed7b2.zip"
            old=json.loads((STUDY/"native-DS10-authoring.json").read_text())
            refs={x["s31_source_body_id"]:x for x in old["retained_S31_native_imports"]}
            with zipfile.ZipFile(archive) as z:
                for name,index in (("Servo",12),("Metal horn",445)):
                    ref=refs[index]
                    raw=z.read(ref["member"])
                    assert sha(raw)==ref["payload_sha256"]
                    ids[name]=import_part(audit,name,raw)
                    a.move(ids[name],[-49.67225647,7.8,0])
                    audit.metrics()
            print("Native drive parts integrated",flush=True)
            drive=["Servo","Metal horn","Horn adapter","Receiver"]
            cart=["Inboard cap","Barrel","Inboard bearing","Outer race spacer",
                  "Inner race spacer","Outboard bearing","Outboard cap","Hub"]
            for label,rgb in {"Servo":(84,101,116),"Metal horn":(188,197,208),
                "Horn adapter":(32,157,174),"Receiver":(32,157,174),
                "Barrel":(101,116,174),"Inboard cap":(99,116,180),"Outboard cap":(99,116,180),
                "Inboard bearing":(183,192,203),"Outboard bearing":(183,192,203),
                "Hub":(213,137,59),"Outer race spacer":(145,165,200),"Inner race spacer":(225,167,99)}.items():
                c.call("set_body_appearance",{"body_id":ids[label],"color":dict(zip("rgba",(*rgb,255)))})
            def view(name,visible,eye,target,offsets=None):
                spec={"name":name,"visible_body_ids":[ids[x] for x in visible],
                      "camera":{"position":eye,"target":target,"up":[0,0,1]}}
                if offsets:
                    spec["part_offsets"]=[{"body_id":ids[k],"translation":[0,y,0]} for k,y in offsets.items()]
                c.call("upsert_named_view",spec)
            view("01 Inline bench drive",drive+cart,[160,250,231],[0,83,123])
            view("02 Torque coupling exploded",drive,[102,111,205],[0,50,123],
                 {"Servo":-49,"Metal horn":-30,"Horn adapter":-14,"Receiver":16})
            view("03 Independent bearing stack exploded",cart,[166,258,225],[0,112,123],
                 {"Inboard cap":-66,"Inboard bearing":-50,"Outer race spacer":-32,"Inner race spacer":-32,
                  "Barrel":1,"Outboard bearing":38,"Outboard cap":52,"Hub":99})
            view("04 Wheel-to-servo exploded",drive+cart,[205,220,276],[0,85,123],
                 {"Servo":-62,"Metal horn":-44,"Horn adapter":-29,"Receiver":-16,"Inboard cap":33,
                  "Inboard bearing":48,"Outer race spacer":64,"Inner race spacer":64,"Barrel":83,
                  "Outboard bearing":121,"Outboard cap":140,"Hub":190})
            c.call("recall_named_view",{"name":"02 Torque coupling exploded"})
            model=folder/"Roller-300-DS11-inline-bench.limo"
            saved=json.loads(a.save(model))
            record["native_model"]=file_ref(model)|{"features":len(saved["document"]["history"]["features"]),
                                                    "views":len(saved["views"])}
            record["imports"]=audit.imports
            save()
            def check(label,u,v,operation="intersect",expect_empty=True):
                audit.metrics()
                row=audit.boolean(u,v,operation,label)
                ok=row["empty_native_topology"]==expect_empty
                record["checks"].append({"label":label,"ledger":row["id"],"pass":ok})
                print("PASS" if ok else "FINDING",label,flush=True)
                save()
            check("Positive threaded horn reference Common",ids["Metal horn"],ids["Metal horn"],expect_empty=False)
            check("Positive recut adapter Common",adapter,adapter,expect_empty=False)
            for first,second in (("Servo","Horn adapter"),("Servo","Receiver"),("Metal horn","Horn adapter"),
                                 ("Horn adapter","Receiver"),("Receiver","Inboard cap"),("Receiver","Inboard bearing"),
                                 ("Receiver","Barrel"),("Receiver","Hub"),("Inboard cap","Barrel"),
                                 ("Outboard cap","Barrel")):
                check(first+" vs "+second,ids[first],ids[second])
            for index,(x,z) in enumerate((x,z) for x in (-8,8) for z in (115,131)):
                a.ids=set(audit.ids)
                head=a.cone(f"Provisional M4 head envelope {index}",53.4,55.45,3.9,8.0)
                a.move(head,[x,0,z-123])
                a.combine(head,a.ring(f"M4 captured through shank {index}",4,0,49.4,53.7,(x,z)))
                check(f"M4 screw {index+1} clears recut adapter",head,adapter)
                check(f"M4 screw {index+1} clears receiver",head,receiver)
                a.ids=set(audit.ids)
                tool=a.ring(f"M4 driver {index+1} unloaded service envelope",7.6,0,55.5,69,(x,z))
                check(f"M4 driver {index+1} clears peg with receiver removed",tool,adapter)
            record["keeper_screws"]="Four provisional Ø8.0 x 2.05 M4 head envelopes. Verify received heads, metal thread engagement and no screw bottoming in horn. M4x6 from DS10 does not span this adapter."
        read_ref(ds10)
        assert sha(file_ref_external.read_bytes())==canon
        record["sources_preserved"]=True
        record["status"]="geometry screened" if all(q["pass"] for q in record["checks"]) else "recorded with findings"
    except BaseException as e:
        record.update(status="incomplete",failure=repr(e)[:1800])
        raise
    finally:
        save()


if __name__=="__main__":
    main()
