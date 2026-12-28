"""DS11 one-drive native experiment. All changes are confined to this directory."""
import json
import math
from pathlib import Path
import sys
import zipfile

WORK = Path(__file__).resolve().parent
sys.path.insert(0, str(WORK.parent / "DS10-review-2026-12-05"))
from native_review import EXPORTS, import_part, runtime_receipt
from slice_review import ROOT, STUDY, read_ref, sha
from design_organic_wheel import mesh_review
from finish_organic_wheel_hardware import compact_native_stl
from native_cad_client import NativeCadClient, find_base64
from verify_drive_stack_chassis_complete import Audit
from verify_drive_stack_ds9_hardware import ExactWitnessAuthor


class Layout(ExactWitnessAuthor):
    def rectangle(self, name, points, plane):
        self.call("sketch_begin", {"name":name,"plane":{"type":"origin_plane","plane":plane}})
        for i, point in enumerate(points):
            other=points[(i+1)%len(points)]
            self.call("sketch_add_line_locked", {"from":dict(zip("xy",point)),"to_hint":dict(zip("xy",other))})
        self.call("sketch_finish",{})

    def cone(self, name, y0, y1, d0, d1):
        self.rectangle(name,[(0,y0),(d0/2,y0),(d1/2,y1),(0,y1)],"xy")
        self.call("solid_revolve", {"sketch_name":name,"profile_indices":[0],"axis_origin":{"x":0,"y":0},
            "axis_direction":{"x":0,"y":1},"angle_deg":360,"flip":False,"operation":"new_body","target_body_ids":[]})
        body=self.added()
        self.move(body,[0,0,123])
        return body

    def rounded_square(self, name, radius, near, far):
        half=6+radius
        span=far-near
        body=self.box(name+" vertical web",[-6,near,123-half],[12,span,2*half])
        other=self.box(name+" horizontal web",[-half,near,117],[2*half,span,12])
        self.combine(body,other)
        for x in (-6,6):
            for z in (117,129):
                self.combine(body,self.ring(f"{name} corner {x} {z}",2*radius,0,near,far,(x,z)))
        self.move(body,[0,0,0],math.pi/4)
        return body

    def hexagonal(self, name, af, near, far):
        tool=None
        for index,angle in enumerate((0,math.pi/3,-math.pi/3)):
            strip=self.box(f"{name} flat pair {index}",[-af,near,123-af/2],[2*af,far-near,af],angle)
            if tool is None:
                tool=strip
            else:
                self.combine(tool,strip,"intersect")
        return tool


def file_ref(path):
    raw=path.read_bytes()
    return {"file":str(path.relative_to(WORK)),"sha256":sha(raw),"bytes":len(raw)}


def main():
    rev=sys.argv[1]
    assert rev in ("r1","r2","r3","r4","r5")
    folder=WORK/rev
    folder.mkdir()
    output=folder/"native-receipt.json"
    record={"revision":rev,"status":"in progress","native_runtime":runtime_receipt(),
            "native_boolean_ledger":[],"checks":[],"print_parts":{},"supports_allowed":False,
            "print_or_power_authorized":False}
    baseline=EXPORTS["selected_native"]
    read_ref(baseline)
    canonical=ROOT/"Roller-300.nbcad"
    canonical_before=sha(canonical.read_bytes())
    record["sources"]={"DS10":baseline,"S31_sha256":canonical_before,
                       "author_sha256":sha(Path(__file__).read_bytes())}

    def save_record():
        data=json.dumps(record,indent=2)+"\n"
        assert len(data)<1024*1024
        output.write_text(data,encoding="utf-8")

    try:
        with NativeCadClient(timeout_seconds=90) as cad:
            audit=Audit(cad,record)
            audit.metrics()
            ids={name:import_part(audit,name) for name in (
                "rotating-hub","bearing-reference-1","bearing-reference-2","inner-spacer",
                "bearing-housing","inboard-housing-cap","outboard-housing-cap","candidate-frame")}
            print("Exact DS10 cartridge and frame imported",flush=True)
            old=json.loads((STUDY/"native-DS10-authoring.json").read_text(encoding="utf-8"))
            retained={r["s31_source_body_id"]:r for r in old["retained_S31_native_imports"]}
            with zipfile.ZipFile(ROOT/"work/native-verifier-cache/S31-36d1d909-95eed7b2.zip") as archive:
                for label,index in (("servo",12),("metal horn",445)):
                    source=retained[index]
                    raw=archive.read(source["member"])
                    assert sha(raw)==source["payload_sha256"]
                    ids[label]=import_part(audit,label,raw)
            record["imports"]=audit.imports
            a=Layout(cad)
            a.ids=set(audit.ids)
            for label in ("servo","metal horn"):
                a.move(ids[label],[-49.67225647,7.8,0])
            # Horn pattern sits on the diagonals between the coupling flats.
            # Clocking the peg 45 degrees gives head and driver clearance.
            peg=a.ring("Horn adapter flat bed and 16 mm square mount",32,0,49.4,55.5)
            a.combine(peg,a.rounded_square("Auger male 14 mm R1",1,55.4,67.1))
            a.bore(peg,"Pilot recess straight wall",14.4,49.3,51.6)
            a.combine(peg,a.cone("Pilot recess 45 degree transition",51.5,54.7,14.4,8),"cut")
            a.bore(peg,"Axial hub tie tip and horn tool clearance",8,54.6,67.2)
            for x in (-8,8):
                for z in (115,131):
                    a.bore(peg,f"M4 horn screw axial bore {x} {z}",4.4,49.3,55.6,x,z)
            ids["horn adapter"]=peg
            print("Horn adapter authored",flush=True)

            collar=a.ring("Direct drive socket and clamp body",38,0,55.9,92.2)
            a.combine(collar,a.ring("Inboard inner race contact land",33.5,0,92.1,94))
            a.combine(collar,a.rounded_square("Auger female 14.4 mm R1.2",1.2,55.8,67.9),"cut")
            a.combine(collar,a.hexagonal("M6 nyloc anti-rotation pocket",10.3,67.85,74.4),"cut")
            a.combine(collar,a.cone("M6 nut roof transition",74.35,77.65,12.2,5.6),"cut")
            a.bore(collar,"M6 tie clearance past nut cell",6.6,74.35,78.1)
            a.combine(collar,a.hexagonal("DS10 hub hex socket 25.8 AF",25.8,78,92.02),"cut")
            a.bore(collar,"Journal lead and bearing inner land",30.3,91.99,94.1)
            ids["drive receiver"]=collar
            print("Receiver and race land authored",flush=True)

            housing=ids["bearing-housing"]
            # Caps retain both bearings axially. Removable spacer establishes
            # the outer-race gap and replaces both closed internal shoulders.
            a.bore(housing,"Axial through bearing bore 47.2",47.2,90.48,128.42)
            outer=a.ring("Outer race locator spacer 47 OD 41 ID",47,41,103,119)
            ids["outer-race locator"]=outer
            print("Through-bore housing and locator authored",flush=True)

            # Prototype envelopes, not procured hardware measurements.
            tie=a.ring("DS10 M6 tie shank envelope",6,0,64.6,145.6)
            nut=a.hexagonal("M6 nut nominal envelope",10,68,74)
            ids["M6 tie reference"]=tie
            ids["M6 nut reference"]=nut

            parts={"inline-horn-adapter":("horn adapter",["inboard down"]),
                   "inline-drive-receiver":("drive receiver",["inboard down","outboard down"]),
                   "through-bore-housing":("bearing-housing",["outboard down","inboard down"]),
                   "outer-race-locator":("outer-race locator",["inboard down"])}
            for name,(label,orientations) in parts.items():
                body=ids[label]
                _,stl=find_base64(cad.call("solid_export_stl",{"body_ids":[body],
                    "scope":"definition","linear_deflection":.03,"angular_deflection":.15}))
                raw,_=compact_native_stl(stl)
                mesh=mesh_review(raw)
                assert mesh["connected_components"]==1 and mesh["boundary_edge_count"]==0 and mesh["nonmanifold_edge_count"]==0,name
                sp=folder/(name+".stl")
                sp.write_bytes(raw)
                _,step=find_base64(cad.call("solid_export_step",{"body_ids":[body]}))
                bp=folder/(name+".step")
                bp.write_bytes(step)
                record["print_parts"][name]={"stl":file_ref(sp),"step":file_ref(bp),
                    "mesh":mesh,"orientations":orientations}
                print("Closed native exports",name,flush=True)
            save_record()

            audit.metrics()
            for name in ("wheel-core","tread","tread-ring"):
                ids[name]=import_part(audit,name)
            a.ids=set(audit.ids)

            def view(name, labels, camera, target, offsets=None):
                args={"name":name,"visible_body_ids":[ids[k] for k in labels],
                      "camera":{"position":camera,"target":target,"up":[0,0,1]}}
                if offsets:
                    args["part_offsets"]=[{"body_id":ids[k],"translation":[0,y,0]} for k,y in offsets.items()]
                cad.call("upsert_named_view",args)

            cartridge=["inboard-housing-cap","bearing-reference-1","bearing-reference-2","bearing-housing",
                       "outer-race locator","outboard-housing-cap","inner-spacer","rotating-hub"]
            drive=["servo","metal horn","horn adapter","drive receiver"]
            wheel=["wheel-core","tread","tread-ring"]
            view("Wheel to inline servo",drive+cartridge+wheel,[270,400,334],[0,103,123])
            view("Servo and auger interface",drive,[97,112,207],[0,50,123],
                 {"servo":-55,"metal horn":-36,"horn adapter":-19,"drive receiver":14})
            view("Bearings and flat spacer",cartridge,[-148,290,222],[0,125,123],
                 {"inboard-housing-cap":-65,"bearing-reference-1":-44,"outer-race locator":-26,
                  "inner-spacer":-26,"bearing-reference-2":-6,"bearing-housing":18,
                  "outboard-housing-cap":64,"rotating-hub":86})
            view("Frame context",drive+cartridge+wheel+["candidate-frame"],[310,360,380],[0,68,111])
            view("Wheel and replaceable tread",wheel,[238,457,300],[0,162,123],
                 {"tread":43,"tread-ring":86})
            cad.call("recall_named_view",{"name":"Servo and auger interface"})
            native=folder/"Roller-300-DS11-inline-study.limo"
            blob=a.save(native)
            model=json.loads(blob)
            record["native_model"]=file_ref(native)|{"features":len(model["document"]["history"]["features"]),
                                                       "views":len(model["views"])}
            sealed=audit.metrics()
            record["body_metrics"]={name:sealed[body] for name,body in ids.items()}
            save_record()

            def check(label, first, second, operation="intersect", expect_empty=True):
                audit.metrics()
                result=audit.boolean(first,second,operation,label)
                ok=result["empty_native_topology"]==expect_empty
                record["checks"].append({"label":label,"ledger":result["id"],"pass":ok})
                print(("PASS" if ok else "FINDING"),label,flush=True)
                save_record()
                return ok

            # Retest source controls on this exact owned runtime.
            for label,body in (("adapter",peg),("receiver",collar),("housing",housing),("frame",ids["candidate-frame"])):
                assert check(label+" positive self Common",body,body,expect_empty=False)
            assert check("Separated servo and housing negative Common",ids["servo"],housing)

            for left,right in (("horn adapter","metal horn"),("horn adapter","servo"),
                    ("horn adapter","drive receiver"),("drive receiver","rotating-hub"),
                    ("drive receiver","bearing-reference-1"),("drive receiver","inboard-housing-cap"),
                    ("drive receiver","bearing-housing"),("drive receiver","candidate-frame"),
                    ("metal horn","candidate-frame"),("servo","candidate-frame"),
                    ("bearing-housing","bearing-reference-1"),("bearing-housing","bearing-reference-2"),
                    ("bearing-housing","inboard-housing-cap"),("bearing-housing","outboard-housing-cap"),
                    ("outer-race locator","bearing-housing"),("outer-race locator","inner-spacer"),
                    ("outer-race locator","bearing-reference-1"),("outer-race locator","bearing-reference-2"),
                    ("M6 nut reference","drive receiver"),("M6 tie reference","drive receiver"),
                    ("M6 tie reference","horn adapter")):
                check(left+" vs "+right,ids[left],ids[right])

            a.ids=set(audit.ids)
            swept=a.rounded_square("Filled peg sweep section",1,55.38,67.101)
            check("Continuous straight peg withdrawal through receiver mouth",swept,collar)
            a.ids=set(audit.ids)
            # Include the full servo body and horn in a conservative prism for
            # a 13 mm inboard slide, with cable and mount still to be modelled.
            m=audit.metrics()[ids["servo"]]
            lo=m["bbox_min"]
            hi=m["bbox_max"]
            a.ids=set(audit.ids)
            sweep=a.box("Filled servo 13 mm inboard withdrawal cover",
                [lo[0]-.05,lo[1]-13.05,lo[2]-.05],[hi[0]-lo[0]+.1,hi[1]-lo[1]+13.1,hi[2]-lo[2]+.1])
            check("Servo lies inside service sweep cover",ids["servo"],sweep,"cut")
            check("Continuous solo servo case withdrawal vs frame",sweep,ids["candidate-frame"])
            for x in (-8,8):
                for z in (115,131):
                    a.ids=set(audit.ids)
                    head=a.ring(f"M4 screw head and driver approach witness {x} {z}",7.6,0,55.5,69,(x,z))
                    check("Horn screw access x={} z={} with receiver removed".format(x,z),head,peg)
            final_metrics=audit.metrics()
            record["native_solid_metrics_preserved"]=all(final_metrics[ids[k]]==v for k,v in record["body_metrics"].items())
            assert record["native_solid_metrics_preserved"]
        read_ref(baseline)
        assert sha(canonical.read_bytes())==canonical_before
        record["source_preservation"]=True
        record["status"]="recorded with findings" if not all(r["pass"] for r in record["checks"]) else "geometry screened"
    except BaseException as exc:
        record.update(status="incomplete",failure=repr(exc)[:1800])
        raise
    finally:
        save_record()


if __name__=="__main__":
    main()
