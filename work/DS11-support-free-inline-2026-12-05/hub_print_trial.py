"""Maintain the hub axis and distal wheel datum while removing hidden roofs."""
import json
import math
from pathlib import Path
import sys

WORK=Path(__file__).resolve().parent
sys.path.insert(0,str(WORK.parent/"DS10-review-2026-12-05"))
from inline_native import Layout, file_ref
from native_review import import_part, runtime_receipt
from design_organic_wheel import mesh_review
from finish_organic_wheel_hardware import compact_native_stl
from native_cad_client import NativeCadClient, find_base64
from verify_drive_stack_chassis_complete import Audit


def main():
    recess_only="--recess-only" in sys.argv
    folder=WORK/("hub-recess-only" if recess_only else "hub-countersink")
    folder.mkdir()
    report={"status":"in progress","native_runtime":runtime_receipt(),"native_boolean_ledger":[],
            "checks":[],"print_parts":{},"physical_release":False,
            "scope":"Local pilot and washer-recess print experiment. Retains bearing, receiver and wheel interface datums. Structural adequacy and fastener thickness must be checked anew."}
    dest=folder/"native-receipt.json"
    def save():
        dest.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    try:
        with NativeCadClient(timeout_seconds=65) as c:
            audit=Audit(c,report)
            audit.metrics()
            previous=import_part(audit,"rotating-hub")
            body=audit.copy(previous)
            a=Layout(c)
            a.ids=set(audit.ids)
            # Print outboard down. Face recessed washer pocket through a
            # conical wall so the Ø8 stem is reached by continuous layers.
            a.combine(body,a.ring("Fill old cylindrical washer pocket locally",13.2,8,143.7,146.6))
            a.combine(body,a.cone("Self-supporting M6 washer transition",141.3,143.9,7.8,13),"cut")
            a.bore(body,"M6 washer recess broad seat",13,143.8,147)
            # The DS10 positive drive keys already touch the pilot-facing webs.
            # Add a shallow 45 degree approach to the old pilot/flange jump
            # only within allowed wheel-side space. Do not change the keys.
            if not recess_only:
                flare=a.cone("Continuous flange foot from wheel pilot",138,143,58,48)
                a.combine(body,flare)
                a.bore(body,"Restore central M6 passage",8,139,147)
                for i in range(6):
                    angle=i*math.pi/3
                    x,z=37*math.cos(angle),123-37*math.sin(angle)
                    a.bore(body,f"Retain open wheel fastener path {i}",4.4,137.9,147,x,z)
            name="hub-ramped-washer-trial"
            _,raw=find_base64(c.call("solid_export_stl",{"body_ids":[body],
                "scope":"definition","linear_deflection":.03,"angular_deflection":.15}))
            raw,_=compact_native_stl(raw)
            mesh=mesh_review(raw)
            assert mesh["connected_components"]==1 and mesh["boundary_edge_count"]==mesh["nonmanifold_edge_count"]==0, mesh
            _,step=find_base64(c.call("solid_export_step",{"body_ids":[body]}))
            stl=folder/(name+".stl")
            stl.write_bytes(raw)
            sp=folder/(name+".step")
            sp.write_bytes(step)
            report["print_parts"][name]={"stl":file_ref(stl),"step":file_ref(sp),
                "mesh":mesh,"orientations":["outboard down"]}
            c.call("upsert_named_view",{"name":"Ramped hub print trial","visible_body_ids":[body],
                "camera":{"position":[98,227,181],"target":[0,129,123],"up":[0,0,1]}})
            c.call("recall_named_view",{"name":"Ramped hub print trial"})
            project=folder/"DS11-hub-ramped-trial.limo"
            a.save(project)
            report["model"]=file_ref(project)
            audit.metrics()
            wheel=import_part(audit,"wheel-core")
            def check(label,u,v,op="intersect",empty=True):
                audit.metrics()
                r=audit.boolean(u,v,op,label)
                passed=r["empty_native_topology"]==empty
                report["checks"].append({"label":label,"pass":passed,"ledger":r["id"]})
                print("PASS" if passed else "FINDING",label,flush=True)
                save()
            check("Positive hub Common control",body,body,empty=False)
            check("Existing hub and wheel control",previous,wheel)
            check("New hub and wheel",body,wheel)
            a.ids=set(audit.ids)
            tie=a.ring("M6 tie shank",6,0,79,147)
            check("M6 tie shank clear through new hub",body,tie)
            check("Hub body changed by trial geometry",previous,body,"cut",False)
            report["imports"]=audit.imports
            report["status"]="geometry screened" if all(row["pass"] for row in report["checks"]) else "recorded with findings"
    except BaseException as e:
        report.update(status="incomplete",failure=repr(e)[:1600])
        raise
    finally:
        save()


if __name__=="__main__":
    main()
