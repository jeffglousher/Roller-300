"""Make vertical-hole barrel, flat caps and a split horn register in native CAD."""
import json
import math
from pathlib import Path
import sys

WORK=Path(__file__).resolve().parent
sys.path.insert(0,str(WORK.parent/"DS10-review-2026-12-05"))
from inline_native import Layout, file_ref
from native_review import EXPORTS, import_part, runtime_receipt
from slice_review import read_ref
from design_organic_wheel import mesh_review
from finish_organic_wheel_hardware import compact_native_stl
from native_cad_client import NativeCadClient, find_base64
from verify_drive_stack_chassis_complete import Audit


def main():
    countersunk="--countersunk" in sys.argv
    folder=WORK/("open-barrel-r2" if countersunk else "open-barrel")
    folder.mkdir()
    record={"status":"in progress","native_runtime":runtime_receipt(),"native_boolean_ledger":[],
            "checks":[],"print_parts":{},"physical_release":False,"DS10":EXPORTS["selected_native"],
            "axial_outer_race_stack":{"cap_contact_planes_Y_mm":[93.9,128.4],
                "bearing_widths_plus_spacer_mm":[9,16,9],"unshimmed_nominal_total_float_mm":.5,
                "receiving_gate":"Measure cap planes, two bearings, both spacers and housing. Select outer-face shims after hand rotation and endplay measurement. Do not preload through mismatched spacers."},
            "fit_scope":"Bench cartridge. Three full-length metal M3 ties replace six short cap screws. External frame mount, fastener procurement, driver approach in chassis and loads remain open."}
    read_ref(record["DS10"])
    def save():
        (folder/"native-receipt.json").write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8")
    try:
        with NativeCadClient(timeout_seconds=75) as c:
            a=Layout(c)
            audit=Audit(c,record)
            audit.metrics()
            def plate(name,od,id_,lo,hi,d,locations):
                body=a.ring(name,od,id_,lo,hi)
                for i,(x,z) in enumerate(locations):
                    a.bore(body,f"{name} axial through-hole {i}",d,lo-.2,hi+.2,x,z)
                return body
            locs=[(28.2*math.cos(t),123-28.2*math.sin(t)) for t in (math.pi/3,math.pi,math.pi*5/3)]
            barrel=plate("Straight cylindrical cartridge 47.2 through bore",64,47.2,93.9,128.4,3.6,locs)
            front=plate("Flat inboard cap",64,41,90.3,93.9,3.6,locs)
            rear=plate("Flat outboard cap",64,41,128.4,132,3.6,locs)
            if countersunk:
                record["hardware_plan"]=("Three M3 countersunk screws enter from outboard with the hub absent, "
                    "seat flush or below Y132, and engage retained inboard nuts. "
                    "Actual fastener head, thread and axial wrench access are receiving gates.")
                for i,(x,z) in enumerate(locs):
                    pocket=a.cone(f"Outboard 90 degree countersink {i}",130.5,132.1,3.4,6.6)
                    a.move(pocket,[x,0,z-123])
                    a.combine(rear,pocket,"cut")
            spacer=a.ring("Outer-race spacer",47,41,103,119)
            horn_locs=[(x,z) for x in (-8,8) for z in (115,131)]
            pilot=plate("Flat horn pilot register",32,14.4,49.4,51.6,4.4,horn_locs)
            adapter=plate("Horn adapter flat through-holes",32,8,51.6,55.5,4.4,horn_locs)
            a.combine(adapter,a.rounded_square("Auger square through-hole version",1,55.4,67.1))
            a.bore(adapter,"One continuous tie tip relief",8,51.4,67.3)
            ids={"straight-bearing-barrel":barrel,"flat-cap-inboard":front,"flat-cap-outboard":rear,
                 "outer-race-spacer":spacer,"flat-horn-register":pilot,"flat-horn-adapter":adapter}
            for name,body in ids.items():
                _,native_stl=find_base64(c.call("solid_export_stl",{"body_ids":[body],
                    "scope":"definition","linear_deflection":.03,"angular_deflection":.15}))
                raw,_=compact_native_stl(native_stl)
                mesh=mesh_review(raw)
                assert mesh["connected_components"]==1 and mesh["boundary_edge_count"]==0 and mesh["nonmanifold_edge_count"]==0,name
                stl=folder/(name+".stl")
                stl.write_bytes(raw)
                _,raw_step=find_base64(c.call("solid_export_step",{"body_ids":[body]}))
                step=folder/(name+".step")
                step.write_bytes(raw_step)
                record["print_parts"][name]={"stl":file_ref(stl),"step":file_ref(step),
                                            "orientations":["outboard down"] if countersunk and body==rear else ["inboard down"],"mesh":mesh}
                print("Closed native export",name,flush=True)
            save()
            audit.metrics()
            for role in ("bearing-reference-1","bearing-reference-2","inner-spacer","rotating-hub"):
                ids[role]=import_part(audit,role)
            record["imports"]=audit.imports

            def view(name,roles,camera,target,exploded=None):
                args={"name":name,"visible_body_ids":[ids[x] for x in roles],
                    "camera":{"position":camera,"target":target,"up":[0,0,1]}}
                if exploded:
                    args["part_offsets"]=[{"body_id":ids[k],"translation":[0,y,0]} for k,y in exploded.items()]
                c.call("upsert_named_view",args)
            cartridge=["straight-bearing-barrel","flat-cap-inboard","flat-cap-outboard","outer-race-spacer",
                       "bearing-reference-1","bearing-reference-2","inner-spacer","rotating-hub"]
            view("Open cartridge on axis",cartridge,[155,282,224],[0,112,123])
            view("Cartridge with axial through holes",cartridge,[155,302,234],[0,113,123],
                 {"flat-cap-inboard":-57,"bearing-reference-1":-37,"inner-spacer":-18,"outer-race-spacer":-18,
                  "flat-cap-outboard":46,"bearing-reference-2":38,"rotating-hub":80})
            view("Auger adapter and flat register",["flat-horn-adapter","flat-horn-register"],
                 [93,160,176],[0,53,123],{"flat-horn-register":-20})
            c.call("recall_named_view",{"name":"Cartridge with axial through holes"})
            native=folder/"Roller-300-DS11-open-cartridge.limo"
            model=json.loads(a.save(native))
            record["model"]=file_ref(native)|{"features":len(model["document"]["history"]["features"]),
                                                "views":len(model["views"])}
            save()

            def check(label,x,y,expect_empty=True):
                audit.metrics()
                row=audit.boolean(x,y,"intersect",label)
                ok=row["empty_native_topology"]==expect_empty
                record["checks"].append({"label":label,"pass":ok,"ledger":row["id"]})
                print("PASS" if ok else "FINDING",label,flush=True)
                save()
                return ok

            assert check("Positive barrel Common",barrel,barrel,False)
            assert check("Positive bearing Common",ids["bearing-reference-1"],ids["bearing-reference-1"],False)
            assert check("Negative separated caps Common",front,rear)
            for k in ("bearing-reference-1","bearing-reference-2","inner-spacer","outer-race-spacer","rotating-hub"):
                for m in ("straight-bearing-barrel","flat-cap-inboard","flat-cap-outboard"):
                    check(k+" vs "+m,ids[k],ids[m])
            check("Split horn register vs adapter",pilot,adapter)
            for i,(x,z) in enumerate(locs):
                a.ids=set(audit.ids)
                if countersunk:
                    tie=a.ring(f"Seated M3 tie shank {i}",3,0,84,130.7,(x,z))
                    head=a.cone(f"Seated countersunk head envelope {i}",130.5,131.9,3,5.8)
                    a.move(head,[x,0,z-123])
                    a.combine(tie,head)
                    for m in ("straight-bearing-barrel","flat-cap-inboard","flat-cap-outboard","rotating-hub"):
                        check(f"Seated M3 tie {i+1} vs "+m,tie,ids[m])
                    a.ids=set(audit.ids)
                    path=a.ring(f"Outboard tie full driver and head path {i}",6.2,0,132,147,(x,z))
                    check(f"M3 tie {i+1} driver path with hub removed",path,rear)
                    continue
                tie=a.ring(f"Full M3 tie shank and axial service {i}",3,0,84,141,(x,z))
                for m in ("straight-bearing-barrel","flat-cap-inboard","flat-cap-outboard","rotating-hub"):
                    check(f"M3 tie {i+1} vs "+m,tie,ids[m])
            read_ref(record["DS10"])
            record["status"]="geometry screened" if all(q["pass"] for q in record["checks"]) else "recorded with findings"
    except BaseException as error:
        record.update(status="incomplete",failure=repr(error)[:1800])
        raise
    finally:
        save()


if __name__=="__main__":
    main()
