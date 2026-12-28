"""Support-free bed-datum experiment on the exact DS10 wheel core."""
import json
from pathlib import Path
import sys

WORK=Path(__file__).resolve().parent
sys.path.insert(0,str(WORK.parent/"DS10-review-2026-12-05"))
from native_review import import_part, runtime_receipt, EXPORTS
from slice_review import read_ref
from inline_native import Layout, file_ref
from design_organic_wheel import mesh_review
from finish_organic_wheel_hardware import compact_native_stl
from native_cad_client import NativeCadClient, find_base64
from verify_drive_stack_chassis_complete import Audit


def main():
    target=WORK/"wheel-plane"
    target.mkdir()
    report={"status":"in progress","native_runtime":runtime_receipt(),"native_boolean_ledger":[],
            "print_parts":{},"checks":{},"physical_release":False,
            "scope":"Trim the outer wheel face to the existing ring seat plane Y145.3. Pure cut. Preserve all inboard geometry; compare supports-off toolpaths."}
    out=target/"native-receipt.json"
    source=EXPORTS["selected_native"]
    read_ref(source)
    report["DS10"]=source
    report["script"]=file_ref(Path(__file__))

    def save():
        out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")

    try:
        with NativeCadClient(timeout_seconds=100) as c:
            audit=Audit(c,report)
            audit.metrics()
            parent=import_part(audit,"wheel-core")
            wheel=audit.copy(parent)
            a=Layout(c)
            a.ids=set(audit.ids)
            trim=a.box("Wheel bed datum Y145.3",[-124,145.3,-1],[248,3,248])
            a.combine(wheel,trim,"cut")
            metrics=audit.metrics()
            assert abs(metrics[wheel]["bbox_max"][1]-145.3)<.00001
            label="coplanar-wheel-core"
            _,raw=find_base64(c.call("solid_export_stl",{"body_ids":[wheel],"scope":"definition",
                "linear_deflection":.03,"angular_deflection":.15}))
            raw,_=compact_native_stl(raw)
            mesh=mesh_review(raw)
            assert mesh["connected_components"]==1 and mesh["boundary_edge_count"]==0 and mesh["nonmanifold_edge_count"]==0, mesh
            _,step=find_base64(c.call("solid_export_step",{"body_ids":[wheel]}))
            (target/(label+".stl")).write_bytes(raw)
            (target/(label+".step")).write_bytes(step)
            report["print_parts"][label]={"stl":file_ref(target/(label+".stl")),
                "step":file_ref(target/(label+".step")),"mesh":mesh,"orientations":["outboard down"]}
            c.call("upsert_named_view",{"name":"Coplanar wheel and rim print face","visible_body_ids":[wheel],
                "camera":{"position":[170,445,308],"target":[0,127,123],"up":[0,0,1]}})
            c.call("recall_named_view",{"name":"Coplanar wheel and rim print face"})
            native=target/"DS11-coplanar-wheel-study.limo"
            a.save(native)
            report["model"]=file_ref(native)
            save()

            def check(label,u,v,operation,expect_empty):
                audit.metrics()
                row=audit.boolean(u,v,operation,label)
                report["checks"][label]={"ledger":row["id"],"pass":row["empty_native_topology"]==expect_empty}
                print(label,report["checks"][label]["pass"],flush=True)

            check("positive native wheel control",wheel,wheel,"intersect",False)
            check("candidate adds no interfering material",wheel,parent,"cut",True)
            a.ids=set(audit.ids)
            block=a.box("Installed interfaces below bed plane",[-124,109,-1],[248,36.3,248])
            audit.metrics()
            cut=audit.boolean(parent,block,"intersect","Required original inboard material")
            old_inboard=cut["scratch_body_id"]
            check("all original material through Y145.3 retained",old_inboard,wheel,"cut",True)
            for role in ("tread","tread-ring","rotating-hub"):
                audit.metrics()
                body=import_part(audit,role)
                check("seated "+role,wheel,body,"intersect",True)
            report["imports"]=audit.imports
            read_ref(source)
            report["status"]="geometry screened" if all(row["pass"] for row in report["checks"].values()) else "recorded with findings"
    except BaseException as exc:
        report.update(status="incomplete",failure=repr(exc)[:1800])
        raise
    finally:
        save()


if __name__=="__main__":
    main()
