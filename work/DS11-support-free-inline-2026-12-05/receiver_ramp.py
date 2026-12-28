"""Replace the socket roof step with a 45-degree taper; retain the checked rear interfaces."""
import json
from pathlib import Path
import sys

WORK=Path(__file__).resolve().parent
sys.path.insert(0,str(WORK.parent/"DS10-review-2026-12-05"))
from inline_native import Layout, file_ref
from native_review import import_part, runtime_receipt
from slice_review import sha
from design_organic_wheel import mesh_review
from finish_organic_wheel_hardware import compact_native_stl
from native_cad_client import NativeCadClient, find_base64
from verify_drive_stack_chassis_complete import Audit


def main():
    revised="--continuous" in sys.argv
    folder=WORK/("receiver-ramp-r2" if revised else "receiver-ramp")
    folder.mkdir()
    record={"status":"in progress","native_runtime":runtime_receipt(),"native_boolean_ledger":[],
            "checks":[],"print_parts":{},"physical_release":False,
            "scope":"Rebuild receiver as native feature history with no abrupt socket-to-nut roof reduction."}
    donor=json.loads((WORK/"r3/native-receipt.json").read_text())
    def save():
        (folder/"native-receipt.json").write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8")
    try:
        with NativeCadClient(timeout_seconds=60) as c:
            a=Layout(c)
            audit=Audit(c,record)
            audit.metrics()
            body=a.ring("Axial receiver 38 mm main shell",38,0,55.9,92.2)
            a.combine(body,a.ring("D33.5 bearing inner race land",33.5,0,92.1,94))
            a.combine(body,a.rounded_square("Axial auger receiver 14.4 R1.2",1.2,55.8,67.21),"cut")
            end,diameter=(72.36,10.28) if revised else (71.2,12.6)
            taper=a.cone("Socket 45 degree print ramp",67.19,end,20.62,diameter)
            a.combine(taper,a.rounded_square("Retain square flank limits in transition",1.2,67.15,end+.1),"intersect")
            a.combine(body,taper,"cut")
            a.combine(body,a.hexagonal("M6 nylon locknut cell",10.3,67.85,74.4),"cut")
            a.combine(body,a.cone("M6 nut rear roof taper",74.35,77.65,12.2,5.6),"cut")
            a.bore(body,"M6 clearance past captive nut",6.6,74.35,78.1)
            a.combine(body,a.hexagonal("Retained 25.8 AF hub socket",25.8,78,92.02),"cut")
            a.bore(body,"Retained 30.3 journal entry",30.3,91.99,94.1)
            name="ramped-inline-receiver"
            _,raw=find_base64(c.call("solid_export_stl",{"body_ids":[body],
                "scope":"definition","linear_deflection":.03,"angular_deflection":.15}))
            raw,_=compact_native_stl(raw)
            mesh=mesh_review(raw)
            assert mesh["connected_components"]==1 and mesh["boundary_edge_count"]==0 and mesh["nonmanifold_edge_count"]==0
            stl=folder/(name+".stl")
            stl.write_bytes(raw)
            _,step=find_base64(c.call("solid_export_step",{"body_ids":[body]}))
            step_file=folder/(name+".step")
            step_file.write_bytes(step)
            record["print_parts"][name]={"stl":file_ref(stl),"step":file_ref(step_file),"mesh":mesh,
                                         "orientations":["inboard down"]}
            c.call("upsert_named_view",{"name":"Ramped auger receiver","visible_body_ids":[body],
                "camera":{"position":[65,-40,182],"target":[0,70,123],"up":[0,0,1]}})
            c.call("recall_named_view",{"name":"Ramped auger receiver"})
            native=folder/"DS11-ramped-inline-receiver.limo"
            a.save(native)
            record["model"]=file_ref(native)
            save()
            audit.metrics()
            ref=donor["print_parts"]["inline-drive-receiver"]["step"]
            previous=(WORK/ref["file"]).read_bytes()
            assert sha(previous)==ref["sha256"]
            old=audit.import_step("Original inline receiver",previous,{"path":ref["file"],"sha256":ref["sha256"]})
            ref=donor["print_parts"]["inline-horn-adapter"]["step"]
            previous=(WORK/ref["file"]).read_bytes()
            assert sha(previous)==ref["sha256"]
            peg=audit.import_step("Original horn adapter",previous,{"path":ref["file"],"sha256":ref["sha256"]})
            hub=import_part(audit,"rotating-hub")
            a.ids=set(audit.ids)
            sweep=a.rounded_square("Complete peg axial sweep inside socket",1,55.38,67.101)
            nut_sweep=a.hexagonal("M6 nut insertion and removal envelope",10,55.7,74.05)
            # Locate native intersection above the peg tip so the remaining
            # section and all checked rear-side interfaces can be compared.
            trim=a.box("Allowed ramp change only",[-12,67.19,111],[24,5.2 if revised else 4.03,24])
            def check(label,one,two,op="intersect",empty=True):
                audit.metrics()
                row=audit.boolean(one,two,op,label)
                ok=row["empty_native_topology"]==empty
                record["checks"].append({"label":label,"ledger":row["id"],"pass":ok})
                print("PASS" if ok else "FINDING",label,flush=True)
                return row["scratch_body_id"]
            check("Positive new receiver control",body,body,empty=False)
            check("Seated horn adapter",peg,body)
            check("Continuous withdrawal of rounded square",sweep,body)
            check("M6 nut continuous straight entry",nut_sweep,body)
            check("Seated retained hub",hub,body)
            for one,two in ((body,old),(old,body)):
                difference=check("Ramp geometry differs from installed r3",one,two,"cut",False)
                check("Changes confined to socket-to-nut transition",difference,trim,"cut")
            record["imports"]=audit.imports
            record["status"]="geometry screened" if all(q["pass"] for q in record["checks"]) else "recorded with findings"
    except BaseException as e:
        record.update(status="incomplete",failure=repr(e)[:1800])
        raise
    finally:
        save()


if __name__=="__main__":
    main()
