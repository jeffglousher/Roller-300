"""Build the Roller-only, hornless 6007 bench candidate in native Limo-CAD."""
import json
from io import BytesIO
import math
from pathlib import Path
import subprocess
import sys
import zipfile

WORK = Path(__file__).resolve().parent
sys.path[:0] = [str(WORK.parent / p) for p in
                ("DS11-support-free-inline-2026-12-05", "DS10-review-2026-12-05")]
from inline_native import Layout
from native_review import EXPORTS, import_part, runtime_receipt
from slice_review import ROOT, STUDY, read_ref, sha
from design_organic_wheel import mesh_review
from finish_organic_wheel_hardware import compact_native_stl
from native_cad_client import NativeCadClient, find_base64
from verify_drive_stack_chassis_complete import Audit

AUGER = ROOT.parent / "garden-auger-technic/garden-auger.limo"
AUGER_COMMIT = "2a93fc8fa96bd387283373cf5fde2bc4b94e6e28"
AUGER_HASH = "7b6ecd80ec1dec0f6704f901a48b9a0ba792663f519f2ad6e073daa4aae96b95"
CANONICAL_HASH = "36d1d909325a91d280ef30f454e5e84f53d507e59b0661adcdc77852c77a1f36"


def binding(path):
    raw = path.read_bytes()
    return {"file": str(path.relative_to(WORK)), "sha256": sha(raw), "bytes": len(raw)}


def load_donor(cad):
    source = subprocess.check_output(["git","-C",str(AUGER.parent),"show",
                                      f"{AUGER_COMMIT}:{AUGER.name}"])
    assert sha(source)==AUGER_HASH
    with zipfile.ZipFile(BytesIO(source)) as z:
        raw = z.read("model.json").decode("utf-8")
    replay = cad.call("cad_load_project_model", {"model_json": raw})
    assert len(replay["document"]["features"]) == 110 and not replay["scene"]["errors"]
    _, step = find_base64(cad.call("solid_export_step", {"body_ids":[216]}))
    _, stl = find_base64(cad.call("solid_export_stl", {"body_ids":[216],
        "scope":"definition", "linear_deflection":.03, "angular_deflection":.15}))
    return step, compact_native_stl(stl)[0]


def main():
    folder = WORK / (sys.argv[1] if len(sys.argv)>1 else "bench")
    relieved = "--relieved" in sys.argv
    folder.mkdir()
    receipt = folder/"native-receipt.json"
    record = {"status":"running", "native_runtime":runtime_receipt(), "sources":{},
        "native_boolean_ledger":[], "checks":[], "findings":[], "print_parts":{},
        "physical_release":False, "supports_allowed":False,
        "ownership":"Roller-300 DS12 private native CAD and offline slicer. 24 MiB retained study budget.",
        "dimension_contract_mm":{
            "bearing_ID_OD_width":[35,62,14], "bearing_planes_Y":[[89,103],[114,128]],
            "inner_spacer_OD_ID_length":[41,35.3,11],
            "outer_spacer_OD_ID_length":[62,55.5,11],
            "cap_contacts_Y":[89,128.3], "nominal_unshimmed_outer_free_stack":.3,
            "bearing_centres_span":25, "barrel_OD_ID":[80,62.2],
            "wheel_seat_Y":138, "retained_outer_wheel_hardware_abs_Y":148.9,
            "cap_tie_centres_radius":35.8, "shaft_sharp_press_fit_model_D":5.9,
            "auger_bore_D":5.7, "provisional_diametric_interference":.2}}

    def save():
        raw = json.dumps(record, indent=2) + "\n"
        assert len(raw) < 400 * 1024
        receipt.write_text(raw, encoding="utf-8")

    try:
        assert sha((ROOT/"Roller-300.nbcad").read_bytes()) == CANONICAL_HASH
        read_ref(EXPORTS["selected_native"])
        record["sources"].update(auger_commit=AUGER_COMMIT, auger_sha256=AUGER_HASH, donor_body=216,
                                 donor_replay_features=110, s31_sha256=CANONICAL_HASH,
                                 ds10_model=EXPORTS["selected_native"])
        save()
        with NativeCadClient(timeout_seconds=95) as cad:
            donor_step, donor_stl = load_donor(cad)
            cad.call("cad_new_project", {})
            audit = Audit(cad, record)
            audit.metrics()
            a = Layout(cad)
            ids = {}

            def imp(name, raw):
                body = audit.import_step(name, raw, {"path":"memory/"+name+".step", "sha256":sha(raw)})
                a.ids = set(audit.ids)
                return body

            def existing(role):
                audit.metrics()
                body = import_part(audit, role)
                a.ids = set(audit.ids)
                return body

            adapter = ids["Servo adapter"] = imp("Exact garden auger servo adapter", donor_step)
            cad.call("solid_move_copy", {"body_ids":[adapter], "rotation":[0,0,1,0], "copy":False,
                "translation":{"x":0,"y":196.6,"z":123}, "pivot":{"x":0,"y":0,"z":0}})
            a.move(adapter, [0,0,0], math.pi/4)
            print("Exact donor adapter placed without geometry changes",flush=True)

            baseline = existing("rotating-hub")
            hub = ids["Wheel hub"] = audit.copy(baseline)
            a.ids = set(audit.ids)
            a.combine(hub, a.ring("35 mm wheel journals",35,8,89,128.15))
            a.combine(hub, a.ring("41 mm outboard inner-ring landing",41,8,128,133))
            key = a.hexagonal("25.5 AF hub key length extension",25.5,77.1,80.2)
            a.bore(key,"Uninterrupted center tie passage",8,77.01,80.3)
            a.combine(hub,key)

            receiver = ids["Drive receiver"] = a.ring("41 mm inline receiver and inner ring land",41,0,55.9,89)
            a.combine(receiver,a.rounded_square("Garden auger square socket",1.2,55.8,67.21),"cut")
            ramp = a.cone("Socket to nut support-free transition",67.19,72.36,20.62,10.28)
            a.combine(ramp,a.rounded_square("Limit ramp to original flanks",1.2,67.14,72.45),"intersect")
            a.combine(receiver,ramp,"cut")
            a.combine(receiver,a.hexagonal("M6 captive locknut pocket",10.3,67.85,74.4),"cut")
            a.combine(receiver,a.cone("M6 nut seat taper",74.35,77.15,12.2,6.6),"cut")
            a.bore(receiver,"Central tie clear to hub stub",6.6,74.4,77.2)
            a.combine(receiver,a.hexagonal("Hub torque socket",25.8,76.95,87.03),"cut")
            a.bore(receiver,"35 mm journal clearance at inner ring",35.3,87,89.2)

            def ring(label, name, *dimensions):
                ids[label] = a.ring(name,*dimensions)
                return ids[label]

            barrel = ring("Barrel","6007 straight bore housing",80,62.2,89,128.3)
            front = ring("Inboard cap","Flat inboard cap",80,55.5,85.4,89)
            # The rotating hub's Ø86 skirt begins at Y131. Use a flat
            # outboard cap below that plane, with its bolt heads recessed.
            outboard_end=130.75 if relieved else 132
            rear = ring("Outboard cap","Flush fastener cap",80,55.5,128.3,outboard_end)
            record["dimension_contract_mm"]["outboard_cap_end_Y"]=outboard_end
            inner = ring("Inner spacer","11 mm inner-ring spacer",41,35.3,103,114)
            outer = ring("Outer spacer","11 mm outer-ring spacer",62,55.5,103,114)
            bearing1 = ring("Inboard 6007","6007 inboard simplified solid envelope",62,35,89,103)
            bearing2 = ring("Outboard 6007","6007 outboard simplified solid envelope",62,35,114,128)
            ties = []
            for i, angle in enumerate((math.pi/3,math.pi,5*math.pi/3),1):
                radius=35.8
                x,z = radius*math.cos(angle),123-radius*math.sin(angle)
                for name,body,y0,y1 in (("barrel",barrel,88.9,128.4),("front",front,85.3,89.1),
                                       ("rear",rear,128.2,outboard_end+.1)):
                    a.bore(body,f"{name} M3 through {i}",3.6,y0,y1,x,z)
                if relieved:
                    # Continue the same 45 degree cone 2 mm beyond the cap.
                    # The shorter overrun exported three detached nested cone
                    # skins on this installed runtime despite closed edge counts.
                    cutter=a.cone(f"Outboard M3 countersink {i}",outboard_end-1.55,
                                  outboard_end+2,3.6,10.7)
                else:
                    cutter=a.cone(f"Outboard M3 countersink {i}",outboard_end-1.65,
                                  outboard_end+.05,3.3,6.7)
                a.move(cutter,[x,0,z-123])
                a.combine(rear,cutter,"cut")
                ties.append((x,z))
            print("6007 barrel, caps, spacers, enlarged journals and receiver authored",flush=True)

            specs = {"donor-servo-adapter":("Servo adapter","inboard down"),
                     "ramped-receiver":("Drive receiver","inboard down"),
                     "straight-bearing-barrel":("Barrel","inboard down"),
                     "inboard-bearing-cap":("Inboard cap","inboard down"),
                     "outboard-bearing-cap":("Outboard cap","outboard down"),
                     "inner-race-spacer":("Inner spacer","inboard down"),
                     "outer-race-spacer":("Outer spacer","inboard down"),
                     "wheel-hub-35mm":("Wheel hub","outboard down")}
            for name,(label,pose) in specs.items():
                body=ids[label]
                if body==adapter:
                    step,stl=donor_step,donor_stl
                    # The donor print definition uses reversed Y vs Roller.
                    poses=["outboard down","inboard down"]
                else:
                    _,step=find_base64(cad.call("solid_export_step",{"body_ids":[body]}))
                    _,native_stl=find_base64(cad.call("solid_export_stl",{"body_ids":[body],
                        "scope":"definition","linear_deflection":.03,"angular_deflection":.15}))
                    stl,_=compact_native_stl(native_stl)
                    poses=[pose]
                m=mesh_review(stl)
                if m["connected_components"]!=1 or m["boundary_edge_count"] or m["nonmanifold_edge_count"]:
                    record["rejected_export"]={"part":name,"mesh":m}
                    raise RuntimeError(f"Native STL for {name} is not one closed manifold component")
                stl_file,step_file=folder/(name+".stl"),folder/(name+".step")
                stl_file.write_bytes(stl)
                step_file.write_bytes(step)
                record["print_parts"][name]={"stl":binding(stl_file),"step":binding(step_file),
                                           "mesh":m,"orientations":poses}
            print("Eight closed native print definitions exported",flush=True)

            old=json.loads((STUDY/"native-DS10-authoring.json").read_bytes())
            refs={row["s31_source_body_id"]:row for row in old["retained_S31_native_imports"]}
            audit.metrics()
            with zipfile.ZipFile(ROOT/"work/native-verifier-cache/S31-36d1d909-95eed7b2.zip") as archive:
                for label,index,dy in (("Servo",12,5.8),("Opposite servo",29,-5.8)):
                    ref=refs[index]
                    raw=archive.read(ref["member"])
                    assert sha(raw)==ref["payload_sha256"]
                    servo=ids[label]=imp(label,raw)
                    a.move(servo,[-49.67225647,dy,0])
                    audit.metrics()
            # Keep the verification references out of the small bench save.
            # The verifier imports their pinned originals below.
            record["imports"]=audit.imports

            def view(name,labels,eye,target,offsets=None):
                args={"name":name,"visible_body_ids":[ids[label] for label in labels],
                      "camera":{"position":eye,"target":target,"up":[0,0,1]}}
                if offsets:
                    args["part_offsets"]=[{"body_id":ids[label],"translation":[0,y,0]} for label,y in offsets.items()]
                cad.call("upsert_named_view",args)
            drive=["Servo","Servo adapter","Drive receiver"]
            cartridge=["Inboard cap","Inboard 6007","Barrel","Outer spacer","Inner spacer",
                       "Outboard 6007","Outboard cap","Wheel hub"]
            view("01 Hornless 6007 bench assembly",drive+cartridge,[165,247,225],[0,87,123])
            view("02 Direct auger servo attachment",drive,[102,110,206],[0,52,123],
                 {"Servo":-43,"Servo adapter":-13,"Drive receiver":19})
            view("03 Wheel cartridge exploded",cartridge,[176,277,227],[0,111,123],
                 {"Inboard cap":-62,"Inboard 6007":-42,"Barrel":-5,"Outer spacer":33,"Inner spacer":33,
                  "Outboard 6007":58,"Outboard cap":76,"Wheel hub":112})
            view("04 Wheel mounting interface",["Wheel hub","Outboard cap","Barrel"],
                 [114,228,201],[0,129,123])
            cad.call("recall_named_view",{"name":"02 Direct auger servo attachment"})
            model=folder/"Roller-300-DS12-6007-inline.limo"
            saved=json.loads(a.save(model))
            record["model"]=binding(model)|{"features":len(saved["document"]["history"]["features"]),
                                           "native_error_count":0,"named_views":len(saved["views"])}
            save()
            ids["DS10 frame"]=existing("candidate-frame")
            ids["Wheel core"]=existing("wheel-core")
            record["imports"]=audit.imports

            def check(name, one, two, op="intersect", expect=True, finding=None):
                audit.metrics()
                result=audit.boolean(one,two,op,name)
                ok=result["empty_native_topology"]==expect
                row={"name":name,"empty_expected":expect,"pass":ok,"ledger":result["id"]}
                if finding is not None:
                    row["interpretation"]=finding
                    record["findings"].append(row)
                else:
                    record["checks"].append(row)
                print("PASS" if ok else "FINDING",name,flush=True)
                save()
                return result["scratch_body_id"]

            check("Adapter positive Common control",adapter,adapter,expect=False)
            check("Bearing positive Common control",bearing1,bearing1,expect=False)
            check("Separated caps negative Common control",front,rear)
            check("Exact auger adapter seated in Roller receiver",adapter,receiver)
            a.ids=set(audit.ids)
            sweep=a.rounded_square("Complete axially swept 14 mm peg",1,55.4-12.4,67.1001)
            # The rest of the adapter stays inboard of the mouth throughout
            # the sweep. Include full round sections in a conservative cover.
            upper=a.ring("Full donor flange and hub axial envelope",28.02,0,44.19-12.4,55.501)
            a.combine(sweep,upper)
            check("Native donor lies inside service envelope",adapter,sweep,op="cut")
            check("Continuous 12.4 mm adapter withdrawal from receiver",sweep,receiver)
            a.ids=set(audit.ids)
            nut=a.hexagonal("M6 locknut full insertion envelope",10,55.7,74.05)
            check("Continuous M6 nut insertion into receiver",nut,receiver)
            a.ids=set(audit.ids)
            twist=a.ring("M6 sharp tie tip envelope",6,0,64.6,68)
            check("M6 tip and adapter",adapter,twist)
            check("Hub hex and new receiver",hub,receiver)
            check("Enlarged hub and original wheel",hub,ids["Wheel core"])
            for label in ("Inboard 6007","Outboard 6007","Inner spacer","Outer spacer","Wheel hub","Drive receiver"):
                for support in ("Barrel","Inboard cap","Outboard cap"):
                    check(label+" vs "+support,ids[label],ids[support])
            for rotating in (hub,inner,receiver):
                for bearing in (bearing1,bearing2):
                    check(f"Rotating part {rotating} vs bearing {bearing}",rotating,bearing)
            check("Inner- and outer-race spacers",inner,outer)
            for idx,(x,z) in enumerate(ties,1):
                a.ids=set(audit.ids)
                bolt=a.ring(f"M3 shank {idx}",3,0,78,outboard_end-1.35,(x,z))
                head=a.cone(f"M3 seated countersunk head {idx}",outboard_end-1.51,outboard_end-.11,3,5.8)
                a.move(head,[x,0,z-123])
                a.combine(bolt,head)
                for stationary in (barrel,front,rear,bearing1,bearing2,hub):
                    check(f"M3 tie {idx} vs body {stationary}",bolt,stationary)
                if relieved:
                    a.ids=set(audit.ids)
                    access=a.ring(f"Outboard driver and M3 head approach {idx}",6.2,0,outboard_end,148,(x,z))
                    check(f"M3 tie {idx} open approach with hub removed",access,rear)

            check("Servo press-fit reference Common",adapter,ids["Servo"],expect=False,
                finding="Contains deliberate spline interference. Inspect whether any overlap reaches servo case.")
            a.ids=set(audit.ids)
            spline=a.ring("Envelope of intentional spline engagement",5.93,0,43.75,47.85)
            common=record["native_boolean_ledger"][-1]["scratch_body_id"]
            check("No CAD interference outside intentional spline engagement",common,spline,op="cut")
            check("New barrel versus existing frame",barrel,ids["DS10 frame"],expect=False,
                finding="New frame saddle and aperture required. This is retained interference evidence.")
            check("Servo versus existing center web",ids["Servo"],ids["DS10 frame"],expect=False,
                finding="Separate removable servo mount / corridor required.")
            a.ids=set(audit.ids)
            motion=a.box("12.4 mm occupied servo case withdrawal envelope",[-10.1,-6.2,85.1],[20.2,54.1,56.3])
            check("Servo contained by continuous envelope",ids["Servo"],motion,op="cut")
            check("One-side servo case service with opposite servo seated",motion,ids["Opposite servo"],
                  finding="Filled cover test against opposite servo; mount, hornless adapter combined motion and wire still open.")

        assert sha((ROOT/"Roller-300.nbcad").read_bytes())==CANONICAL_HASH
        read_ref(EXPORTS["selected_native"])
        record["sources_preserved"] = True
        record["status"] = "bench geometry screened; chassis hold" if all(x["pass"] for x in record["checks"]) else "findings in bench geometry"
    except BaseException as error:
        record.update(status="incomplete",failure=repr(error)[:1400])
        raise
    finally:
        save()


if __name__=="__main__":
    main()
