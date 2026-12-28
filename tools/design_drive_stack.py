"""Author a separate DS1 wheel-to-servo study through installed native CAD.

Never edits canonical, R2, NM1, historical views or first-print projects. All
geometry is authored by the installed application; native JSON is persistence.
DS1 is a fit/architecture candidate, not a print or child-use strength release.
"""
from __future__ import annotations
import hashlib
import json
import math
from pathlib import Path
import sys
import time
import zipfile
from datetime import datetime, timezone

sys.dont_write_bytecode = True
from native_cad_client import NativeCadClient, DEFAULT_EXECUTABLE, find_base64
from inspect_wheel_mount_local import Inspector
from refine_indoor_wheel import cylinder_z
from finish_organic_wheel_hardware import compact_native_stl
from design_organic_wheel import mesh_review
from check_battery_corridors import occurrences, query
from check_wheel_mount_common import topology_receipt, IDENTITY

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "design/drive-stack-redesign-2026-10-18"
SOURCE = ROOT / "design/wheel-mount-review-2026-10-18/native/Roller-300-NM1-wheel-mount-final2.limo"
EXPECTED = "9d8365d85b70d7030a7da85fae603c1d7e9c99178b50b5ee0602002419e78c10"
CANONICAL = ROOT / "Roller-300.nbcad"
CANONICAL_SHA = "36d1d909325a91d280ef30f454e5e84f53d507e59b0661adcdc77852c77a1f36"
BUDGET = 64 * 1024 * 1024

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def bind(p):
    p = Path(p)
    return {"path": p.relative_to(ROOT).as_posix(), "sha256": sha(p), "bytes": p.stat().st_size}
def need(ok, msg):
    if not ok: raise RuntimeError(msg)
def budget():
    need(sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file()) < BUDGET, "Study output ceiling")
def hex_prism(a, name, af, y0, y1): return a.hex_cell(name, af, y0, y1, 0, 123)
class TraceClient(NativeCadClient):
    def call(self, name, arguments=None):
        start=time.monotonic()
        result=super().call(name,arguments)
        if time.monotonic()-start>3:
            print(f"DS2 native {name}: {time.monotonic()-start:.1f}s",flush=True)
        return result
def copy_body(a, body):
    a.call("solid_move_copy", {"body_ids": [body], **IDENTITY})
    return a.added()

def main():
    need(sha(SOURCE) == EXPECTED and sha(CANONICAL) == CANONICAL_SHA, "Native source changed")
    native = OUT / "native"
    native.mkdir(parents=True, exist_ok=True)
    report = OUT / "native-DS2.json"
    dest = native / "Roller-300-DS2-6906-rotating-hub.limo"
    need(not report.exists() and not dest.exists(), "Preserve prior DS1 run")
    manifest_path = DEFAULT_EXECUTABLE.parent / "runtime-manifest.json"
    manifest = json.loads(manifest_path.read_text())
    need(all(sha(DEFAULT_EXECUTABLE.parent / p["path"]) == p["sha256"] for p in manifest["payload"]), "Installed runtime payload mismatch")
    with zipfile.ZipFile(SOURCE) as z: text = z.read("model.json").decode()
    original = json.loads(text)
    r = {"schema_version": 1, "revision": "DS1", "run_complete": False,
         "created_at_utc": datetime.now(timezone.utc).isoformat(), "owner": "Roller-300 /root",
         "status": "AUTHORING; no completed clearance or strength claim",
         "output_budget_bytes": BUDGET, "owned_native_helper_budget_bytes": 256*1024*1024,
         "release_condition": "Retain native study, sources and evidence while referenced; release exclusive runtime only after closed/no consumers.",
         "inputs": {"NM1": bind(SOURCE), "canonical": bind(CANONICAL), "authoring_tool": bind(Path(__file__)),
                    **{p: bind(ROOT/p) for p in ("README.md", "PLAN.md", "parameters.json", "test-record.json")}},
         "native_runtime": {"path": str(DEFAULT_EXECUTABLE), "sha256": sha(DEFAULT_EXECUTABLE),
                            "manifest_sha256": sha(manifest_path), "all_payloads_verified": True},
         "architecture": "Two fixed outer-ring wheel bearings in an outboard housing support a short printed rotating30mm hub. Purchased REX input shafts/608 bearings/servo horn remain unchanged.",
         "bearing": {"designation": "6906-2RS", "ID_OD_width_mm": [30,47,9], "Y_intervals_mm": [[94,103],[119,128]],
                     "centers_Y_mm": [98.5,123.5], "span_mm": 25,
                     "nominal_rotating_journal_D_mm": 30, "journal_fit": "NOMINAL ONLY; rotating-inner-ring fit requires received-bearing coupons, not inherited0.2mm clearance",
                     "outer_locating_seat_Y_mm": [93.9,103.1], "outer_floating_seat_Y_mm": [118.6,128.4],
                     "outer_seats_D_mm": 47.2, "axial_float_is_nominal_not_measured": True},
         "belt": {"teeth": [24,48], "pitch_mm": 3, "width_mm": 9, "pitch_length_mm": 210,
                  "center_distance_mm": 49.6723, "band_Y_mm": [68,77], "status": "RETAINED CANDIDATE; capacity and flexible installation unqualified"},
         "parts": {}, "exports": {}, "native_pair_checks": [], "native_Common_checks": [],
         "physical_fit_qualified": False, "strength_qualified": False, "print_release": False}
    def checkpoint():
        budget(); data = (json.dumps(r, indent=2)+"\n").encode()
        need(len(data) < 2*1024*1024, "Record budget")
        report.write_bytes(data)
    checkpoint()
    try:
        with TraceClient(timeout_seconds=180) as c:
            print("DS1: load pinned NM1 in separately owned native helper", flush=True)
            loaded = c.call("cad_load_project_model", {"model_json": text})
            need(not loaded["scene"]["errors"], "NM1 replay error")
            a = Inspector(c); a.ids = {b["id"] for b in a.bodies()}
            c.call("cad_set_document_name", {"name": "Roller-300 DS1 6906 rotating hub - PHYSICAL HOLD"})
            # Extract the unchanged native48T tooth band, then replace its hub.
            pulley = copy_body(a, 1)
            a.combine(pulley, a.box("DS1 exact48T axial mask", [-35,65.25,88], [70,14.5,70]), "intersect")
            a.combine(pulley, a.ring("DS1 solid48T coupling web", 41.5,0,65.25,79.75))
            a.combine(pulley, a.ring("DS1 enlarged pulley boss",38,0,79.4,93.8))
            a.combine(pulley, a.ring("DS1 inner-ring contact land",35.5,0,93.6,94))
            a.combine(pulley, hex_prism(a,"DS1 pulley hex positive drive AF25.8",25.8,78,94.1),"cut")
            a.combine(pulley, hex_prism(a,"DS1 axial M6 nut access AF10.3",10.3,65,74),"cut")
            a.bore(pulley,"DS1 central M6 clearance",6.6,64.9,94.2)
            r["parts"]["wheel-pulley"] = pulley
            print("DS1: retain exact48T teeth; author removable keyed pulley",flush=True)
            # Keep the organic outer wheel, tread and sleeve retention unchanged.
            a.combine(1,a.box("DS1 retire old pulley and long torque tube",[-130,60,-7],[260,51,260]),"cut")
            a.bore(1,"DS1 retire old inboard wheel bearing hub",88,110.9,148)
            a.combine(1,a.ring("DS1 serviceable wheel coupling hub",100,48.3,138,146.8))
            a.combine(1,a.ring("DS2 deep organic-spoke root backing",100,81,132,138.2))
            rotor = a.ring("DS1 printed rotating30mm bearing journals",30,8,94,128.2)
            male = hex_prism(a,"DS1 printed positive-drive axle AF25.5",25.5,78.5,94.2)
            a.bore(male,"DS1 axle central tie clearance",8,77.9,93.9)
            a.combine(rotor,male)
            a.combine(rotor,a.ring("DS1 rotating outboard inner-ring shoulder",35.5,8,128,133.2))
            a.combine(rotor,a.ring("DS1 six-bolt wheel-drive flange",80,8,133,138))
            a.combine(rotor,a.ring("DS1 wheel locating pilot",48,8,137.8,146.6))
            a.bore(rotor,"DS1 M6 wide-washer and button-head recess",13,143.8,147)
            for i in range(6):
                theta=i*math.pi/3
                x,z=33*math.cos(theta),123-33*math.sin(theta)
                a.bore(rotor,f"DS1 wheel coupling M4 clearance {i+1}",4.4,132.9,138.3,x,z)
                a.combine(rotor,a.hex_cell(f"DS1 coupling M4 nut seat {i+1}",7.4,132.9,136.2,x,z),"cut")
                a.bore(1,f"DS1 wheel coupling bolt {i+1}",4.4,137.9,147,x,z)
                a.bore(1,f"DS1 wheel coupling button head {i+1}",8,145.3,147,x,z)
                angle=(i+.5)*math.pi/3
                key=a.box(f"DS1 broad wheel torque key {i+1}",[26,137.9,119],[9,3.1,8],angle)
                a.combine(rotor,key)
                socket=a.box(f"DS1 matching wheel torque pocket {i+1}",[25.8,137.8,118.8],[9.4,3.5,8.4],angle)
                a.combine(1,socket,"cut")
            r["parts"].update({"wheel-core":1,"rotating-hub":rotor,"tread":41,"tread-ring":48})
            spacer=a.ring("DS1 rotating inner-ring spacer",35.5,30.3,103,119)
            r["parts"]["inner-spacer"]=spacer
            print("DS1: author short printed axle and keyed removable organic wheel",flush=True)
            # Preserve the checked four-bolt curved feet; replace the long journal.
            housing=137
            a.combine(housing,a.box("DS1 remove superseded fixed journal/root",[-60,25,83],[120,130,90]),"cut")
            shell=a.ring("DS1 fixed outer-ring housing",60,47.2,93.9,128.4)
            a.combine(shell,a.ring("DS1 separated outer-race shoulders",60,41,103.1,118.6))
            for sign in [-1,1]:
                x0=20 if sign>0 else -28
                leg=a.box(f"DS1 broad bearing housing leg {sign}",[x0,90,58.8],[8,21,54.2])
                a.combine(shell,leg)
            a.combine(housing,shell)
            # Retire the old output pedestal BEFORE subtracting the frame from
            # the housing; otherwise the old end-wall cuts its bearing tube.
            a.bore(96,"DS1 new outer bearing housing aperture",62,89,105.2)
            # Match support feet to the real curved frame after new unions.
            a.combine(housing,96,"cut",keep=True)
            front=a.ring("DS1 inboard stationary outer-ring retainer",60,41,90.3,93.9)
            back=a.ring("DS1 outboard stationary outer-ring retainer",60,41,128.4,132)
            for i in range(3):
                angle=(i+.5)*2*math.pi/3
                x,z=26.3*math.cos(angle),123-26.3*math.sin(angle)
                for part,lo,hi,headlo,headhi in [(front,90.2,94,90.2,92.1),(back,128.3,132.1,130.2,132.1)]:
                    a.bore(part,f"DS1 outer cap screw {part}-{i}",3.4,lo,hi,x,z)
                    a.bore(part,f"DS1 recessed cap head {part}-{i}",6.4,headlo,headhi,x,z)
                a.bore(housing,f"DS1 front cap screw channel {i}",3.4,93.8,110,x,z)
                a.bore(housing,f"DS1 rear cap screw channel {i}",3.4,113,128.5,x,z)
                for end,lo,hi in [("front",103.8,106.6),("rear",115.7,118.5)]:
                    a.combine(housing,a.hex_cell(f"DS1 {end} radial-loaded cap nut {i}",6,lo,hi,x,z),"cut")
                    # Radial open mouth provides actual nut insertion to the hex.
                    entry=a.box(f"DS1 {end} cap nut entry {i}",[25.8,lo,119.9],[8,hi-lo,6.2],angle)
                    a.combine(housing,entry,"cut")
            r["parts"].update({"bearing-housing":housing,"inboard-housing-cap":front,"outboard-housing-cap":back})
            for i,(lo,hi) in enumerate([(94,103),(119,128)],1):
                b=a.ring(f"REF DS1 6906 bearing {i}",47,30,lo,hi)
                r["parts"][f"bearing-reference-{i}"]=b
            r["parts"]["candidate-frame"]=96
            for name,ids,pos,target in [
                ("20 DS1 complete6906 wheel support",list(r["parts"].values()),[320,390,300],[0,100,123]),
                ("21 DS1 stationary housing and rotating axle",[housing,front,back,rotor,spacer]+[v for k,v in r["parts"].items() if k.startswith("bearing-reference")],[230,270,240],[0,110,123]),
                ("22 DS1 wheel drive coupling",[1,rotor,pulley],[280,340,260],[0,123,123]),
                ("23 DS1 printed support only",[housing,front,back],[230,230,190],[0,96,95])]:
                c.call("upsert_named_view",{"name":name,"visible_body_ids":ids,"camera":{"position":pos,"target":target,"up":[0,0,1]}})
            print("DS1: save independently editable native candidate",flush=True)
            saved=json.loads(a.save(dest))
            need(saved["views"][:len(original["views"])]==original["views"],"Historical views changed")
            r["native_project"]=bind(dest)
            r["source_views_preserved"]=len(original["views"])
            r["native_feature_count"]=len(saved["document"]["history"]["features"])
            r["native_error_count"]=c.call("cad_compare_solids",{})["error_count"]
            r["new_views"]=[v["name"] for v in saved["views"][len(original["views"]):]]
            checkpoint()
            # Native exports provide independent closed-solid/connectedness checks.
            for name,b in r["parts"].items():
                if name in ("tread","tread-ring") or name.startswith("bearing-reference"): continue
                print("DS1: native export "+name,flush=True)
                _,raw=find_base64(c.call("solid_export_stl",{"body_ids":[b],"scope":"definition","linear_deflection":.03,"angular_deflection":.15}))
                binary,proof=compact_native_stl(raw)
                path=native/(name+".stl");path.write_bytes(binary)
                review=mesh_review(binary)
                _,step=find_base64(c.call("solid_export_step",{"body_ids":[b]}))
                step_path=native/(name+".step");step_path.write_bytes(step)
                r["exports"][name]={"body_id":b,"STL":bind(path),"STEP":bind(step_path),"mesh_review":review,"serialization":proof}
                checkpoint()
            # Nominal boundary witnesses and unconditional native Common for every
            # distinct physical module pair; contact is recorded, not tolerance-qualified.
            physical={k:v for k,v in r["parts"].items() if k!="candidate-frame"}
            by={o["body_id"]:o for o in occurrences(c,set(r["parts"].values()))}
            items=list(physical.items())
            for ix,(name,body) in enumerate(items):
                for other_name,other in items[ix+1:]:
                    q=query(c,by[body],by[other])
                    r["native_pair_checks"].append({"first":name,"second":other_name,"result":q})
                    scratch=copy_body(a,body)
                    result=c.call("solid_combine",{"target_body_id":scratch,"tool_body_ids":[other],"operation":"intersect","keep_tools":True})
                    a.ids={b["id"] for b in a.bodies()}
                    receipt=topology_receipt(result,scratch)
                    r["native_Common_checks"].append({"first":name,"second":other_name,"scratch_body_id":scratch,**receipt})
                print(f"DS1: module pair closure {ix+1}/{len(items)}",flush=True);checkpoint()
            r["source_saved_file_unchanged"]=sha(SOURCE)==EXPECTED
            r["canonical_saved_file_unchanged"]=sha(CANONICAL)==CANONICAL_SHA
            r["nominal_overlap_pairs"]=[{k:v for k,v in row.items() if k in ("first","second","native_topology_counts")} for row in r["native_Common_checks"] if not row["empty_native_topology"]]
            r["invalid_meshes"]=[name for name,x in r["exports"].items() if x["mesh_review"]["connected_components"]!=1 or x["mesh_review"]["boundary_edge_count"] or x["mesh_review"]["nonmanifold_edge_count"]]
            r["run_complete"]=True
            r["status"]="SCOUT COMPLETE; inspect findings before adoption; physical/strength HOLD"
            checkpoint()
    except BaseException as e:
        r["status"]="INCOMPLETE NATIVE AUTHORING; no clearance claim"
        r["error"]=str(e)[:1600];checkpoint();raise
    print(json.dumps({"native_project":r["native_project"],"overlap_pairs":r.get("nominal_overlap_pairs"),"invalid_meshes":r.get("invalid_meshes")}),flush=True)

if __name__=="__main__": main()
