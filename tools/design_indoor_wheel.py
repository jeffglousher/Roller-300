"""Author the separate indoor-wheel candidate through installed native CAD.

Never changes Roller-300.nbcad. All solids are created by CAD tools; JSON is
only the native persistence payload returned by CAD. Physical fit remains HOLD.
"""
from __future__ import annotations

import base64
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode = True
from native_cad_client import NativeCadClient, find_base64

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "design/indoor-wheel-2026-10-17"
NATIVE = OUT / "native"
SOURCE_HASH = "36d1d909325a91d280ef30f454e5e84f53d507e59b0661adcdc77852c77a1f36"


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class Author:
    def __init__(self, client):
        self.c = client
        self.ids = set()
        self.parts = {}
        self.sequence = 0

    def call(self, name, args):
        try:
            return self.c.call(name, args)
        except Exception:
            # Preserve the native state for inspection after a failed UI/tool
            # operation, instead of discarding successfully authored geometry.
            try:
                self.save(NATIVE/"NIW1-recovery-checkpoint.limo")
                (OUT/"recovery-parts.json").write_text(json.dumps(self.parts,indent=2))
            except Exception:
                pass
            raise

    def bodies(self):
        r = self.call("cad_compare_solids", {})
        if r["error_count"]:
            raise RuntimeError(f"Native replay errors: {r}")
        return r["bodies"]

    def added(self):
        records = self.bodies()
        now = {b["id"] for b in records}
        added = now - self.ids
        self.ids = now
        if len(added) != 1:
            raise RuntimeError(f"Expected one new body, got {added}")
        return added.pop()

    def move(self, body, xyz, angle=0):
        args = {"body_ids": [body], "translation": dict(zip("xyz", xyz)),
                "pivot": {"x": 0, "y": 0, "z": 123}, "copy": False}
        if angle:
            args["rotation"] = [0, math.sin(angle/2), 0, math.cos(angle/2)]
        self.call("solid_move_copy", args)

    def ring(self, name, od, inner, y0, y1, center=(0, 123)):
        self.call("sketch_begin", {"name": name, "plane": {"type": "origin_plane", "plane": "xz"}})
        for dia in [od] + ([inner] if inner else []):
            self.call("sketch_add_circle_locked", {"mode": "center_diameter",
                "anchor": {"x": center[0], "y": center[1]},
                "edge_hint": {"x": center[0]+dia/2, "y": center[1]}, "diameter_mm": dia})
        self.call("sketch_finish", {})
        self.call("solid_extrude", {"sketch_name": name, "profile_indices": [0], "operation": "new_body",
            "extent": {"type": "symmetric", "distance": y1-y0}, "taper_angle_deg": 0,
            "flip": False, "target_body_ids": []})
        body = self.added()
        self.move(body, [0, (y0+y1)/2, 0])
        return body

    def box(self, name, origin, size, angle=0):
        # The installed box UI's origin-corner lookup rounds some non-grid
        # origins. Build at exact zero, then apply an ordinary native move.
        self.call("solid_box", {"name": name, "origin": [0,0,0], "size": size})
        body = self.added()
        self.move(body, origin)
        if angle:
            self.move(body, [0, 0, 0], angle)
        return body

    def combine(self, target, tool, operation="join", keep=False):
        self.call("solid_combine", {"target_body_id": target, "tool_body_ids": [tool],
            "operation": operation, "keep_tools": keep})
        self.ids = {b["id"] for b in self.bodies()}

    def bore(self, target, name, diameter, y0, y1, x=0, z=123):
        b = self.ring(name, diameter, 0, y0, y1, (x, z))
        self.combine(target, b, "cut")

    def hex_cell(self, name, af, y0, y1, x, z):
        self.call("sketch_begin", {"name": name, "plane": {"type":"origin_plane", "plane":"xz"}})
        radius=af/math.sqrt(3)
        points=[{"x":x+radius*math.cos(i*math.pi/3),"y":z+radius*math.sin(i*math.pi/3)} for i in range(6)]
        for i in range(6):
            self.call("sketch_add_line_locked", {"from":points[i],"to_hint":points[(i+1)%6]})
        self.call("sketch_finish",{})
        self.call("solid_extrude", {"sketch_name":name,"profile_indices":[0],"operation":"new_body",
            "extent":{"type":"symmetric","distance":y1-y0},"taper_angle_deg":0,"flip":False,"target_body_ids":[]})
        body=self.added()
        self.move(body,[0,(y0+y1)/2,0])
        return body

    def import_step(self, name, path):
        self.call("solid_import_step", {"file_name": name+".step", "data_base64": base64.b64encode(path.read_bytes()).decode()})
        return self.added()

    def save(self, path):
        payload = self.c.call("cad_project_model", {})["value"]
        model = json.loads(payload)
        manifest = {"application": "Limo CAD", "application_version": "0.2.2", "container_version": 1,
                    "format": "limo-cad-project", "model": "model.json", "model_schema_version": model["schema_version"],
                    "saved_at": datetime.now(timezone.utc).isoformat()}
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("manifest.json", json.dumps(manifest, indent=2))
            z.writestr("model.json", payload)
        return payload

    def export(self, body, name, destination=None):
        destination = Path(destination) if destination else NATIVE
        destination.mkdir(parents=True,exist_ok=True)
        for kind in ["stl", "step"]:
            r = self.call(f"solid_export_{kind}", {"body_ids": [body], **({"scope": "definition", "linear_deflection": .03, "angular_deflection": .15} if kind == "stl" else {})})
            _, data = find_base64(r)
            (destination / f"{name}.{kind}").write_bytes(data)


def ensure_sources():
    source = ROOT / "Roller-300.nbcad"
    if digest(source) != SOURCE_HASH:
        raise RuntimeError("Canonical source changed; review before using this authoring pass")
    NATIVE.mkdir(parents=True, exist_ok=True)
    paths = [NATIVE / "source-s31-pulley.step", NATIVE / "source-s31-frame.step"]
    if all(p.exists() for p in paths):
        return
    with NativeCadClient(timeout_seconds=180) as c:
        with zipfile.ZipFile(source) as z:
            text = z.read("model.json").decode()
        r = c.call("cad_load_project_model", {"model_json": text})
        assert len(r["document"]["features"]) == 2818 and not r["scene"]["errors"]
        for body, path in zip([9, 32], paths):
            _, data = find_base64(c.call("solid_export_step", {"body_ids": [body]}))
            path.write_bytes(data)
            print(f"Native S31 reference exported: {path.name}", flush=True)


def author():
    ensure_sources()
    with NativeCadClient(timeout_seconds=180) as c:
        a = Author(c)
        a.call("cad_set_document_name", {"name": "Roller-300 indoor wheel NIW1 - physical HOLD"})
        # Retain exact native 48T tooth geometry; remove the old metal-hub interface.
        core = a.import_step("S31 native 48T reference", NATIVE / "source-s31-pulley.step")
        a.bore(core, "NIW1 output bearing bore", 37, 64, 81)
        for name, od, inner, lo, hi in [
            ("NIW1 rotor tube", 42, 38, 75.8, 137.2),
            ("NIW1 inboard bearing seat", 42, 37, 68.5, 76),
            ("NIW1 inboard outer-race shoulder", 42, 35, 76, 78),
            ("NIW1 wheel hub", 60, 37, 132, 144),
            ("NIW1 outboard outer-race shoulder", 42, 35, 134.8, 137),
        ]:
            a.combine(core, a.ring(name, od, inner, lo, hi))
        print("Native rotor and bearing seats authored", flush=True)
        rim = a.ring("NIW1 thin PETG rim", 241.6, 235.2, 111, 147)
        a.combine(rim, a.ring("NIW1 inboard tread stop", 244, 235.2, 110, 111.2))
        # Six radial spokes sit near the outboard print face, keeping both faces open.
        for i in range(6):
            theta = i * math.pi / 3
            spoke = a.box(f"NIW1 spoke {i+1}", [23, 141, 118], [97, 6, 10], theta)
            a.combine(core, spoke)
        a.combine(core, rim)
        # Nuts load from the open inboard face. Outboard screws remain within Y150.
        for i in range(6):
            theta = i * math.pi / 3
            x, z = 115*math.cos(theta), 123-115*math.sin(theta)
            boss = a.ring(f"NIW1 flange nut boss {i+1}", 10, 0, 139.8, 147, (x,z))
            a.combine(core, boss)
            a.bore(core, f"NIW1 flange screw {i+1}", 3.4, 139, 148, x,z)
            cell = a.hex_cell(f"NIW1 open nut cell {i+1}", 6, 139.7, 143.5, x,z)
            a.combine(core, cell, "cut")
        # Broad sleeve keys slide through open-ended pockets; no stretched flange assembly.
        for i in range(6):
            theta = (i+.5)*math.pi/3
            pocket = a.box(f"NIW1 tread key pocket {i+1}", [119.9, 111, 119.8], [2, 36.2, 6.4], theta)
            a.combine(core, pocket, "cut")
        a.parts["wheel-core"] = core
        a.bore(core,"NIW1 outboard bearing-cap recess",60.4,144,147.3)
        print("Native lightweight rim, spokes and sleeve pockets authored", flush=True)

        tire = a.ring("NIW1 continuous quiet contact skin", 246, 242, 111.35, 146.85)
        for i in range(6):
            key = a.box(f"NIW1 TPU axial key {i+1}", [120.2, 113.1, 120], [1.1, 32, 6], (i+.5)*math.pi/3)
            a.combine(tire, key)
        a.parts["tread"] = tire
        flange = a.ring("NIW1 removable tread flange", 244, 220, 147, 150)
        for i in range(6):
            t=i*math.pi/3
            x,z=115*math.cos(t),123-115*math.sin(t)
            a.bore(flange, f"NIW1 flange clearance {i+1}", 3.4, 146.9, 150.1, x,z)
            a.bore(flange, f"NIW1 recessed button head {i+1}", 6.2, 148.2, 150.1, x,z)
        a.parts["retaining-ring"] = flange
        print("Native 2 mm keyed skin and recessed retaining ring authored", flush=True)

        # Stationary hollow journal. D12 bore leaves room for three M3 axial ties.
        stator = a.ring("NIW1 fixed root flange", 50, 8, 54, 61)
        a.combine(stator, a.ring("NIW1 fixed hollow journal", 24.8, 12, 60.8, 144.1))
        a.combine(stator, a.ring("NIW1 inboard inner stop", 27.5, 12, 61, 69))
        for i in range(3):
            t=(i+.5)*2*math.pi/3
            x,z=9.25*math.cos(t),123-9.25*math.sin(t)
            a.bore(stator, f"NIW1 axial tie bore {i+1}", 3.4, 53.9, 144.2, x,z)
            a.bore(stator, f"NIW1 tie head access {i+1}", 6.2, 53.9, 58.5, x,z)
        a.parts["fixed-spindle"] = stator
        spacer = a.ring("NIW1 inner-race spacer", 27.5, 25.2, 76, 137)
        a.parts["inner-spacer"] = spacer
        cap = a.ring("NIW1 fixed inner-race end cap", 27.5, 12, 144.1, 145.9)
        for i in range(3):
            t=(i+.5)*2*math.pi/3
            a.bore(cap, f"NIW1 fixed cap tie {i+1}", 3.4, 144, 146.1, 9.25*math.cos(t),123-9.25*math.sin(t))
        a.parts["fixed-end-cap"] = cap
        outercap = a.ring("NIW1 outboard outer-race retainer", 60, 35, 144, 147)
        for i in range(3):
            t=i*2*math.pi/3
            x,z=25*math.cos(t),123-25*math.sin(t)
            a.bore(outercap, f"NIW1 bearing cap bore {i+1}", 3.4, 144, 147.4, x,z)
            a.bore(core, f"NIW1 bearing cap screw {i+1}", 3.4, 130, 144.1, x,z)
            cell=a.hex_cell(f"NIW1 bearing cap nut {i+1}",6,131.9,135.8,x,z)
            a.combine(core,cell,"cut")
        a.parts["bearing-retainer"] = outercap
        for i,(lo,hi) in enumerate([(69,76),(137,144)]):
            b=a.ring(f"REF purchased 6805-2RS {i+1}",37,25,lo,hi)
            a.parts[f"bearing-reference-{i+1}"]=b
        print("Native fixed hollow spindle and independent bearing retention authored", flush=True)

        a.save(NATIVE/"NIW1-geometry-checkpoint.limo")
        (OUT/"checkpoint-parts.json").write_text(json.dumps(a.parts,indent=2))

        colors={"tread":(35,135,135),"fixed-spindle":(235,160,40)}
        for name,body in a.parts.items():
            rgb=colors.get(name,(120,125,135) if name.startswith("bearing-reference") else (55,95,170))
            a.call("set_body_appearance", {"body_id":body,"color":{**dict(zip("rgb",rgb)),"a":255},
                "material_name":"TPU for AMS" if name=="tread" else "Steel reference" if name.startswith("bearing-reference") else "PETG",
                "brand":"Bambu Lab" if not name.startswith("bearing-reference") else "Generic", "color_name":"NIW1 study",
                "filament_type":"TPU" if name=="tread" else "REFERENCE" if name.startswith("bearing-reference") else "PETG",
                "filament_id":None,"density_g_cm3":1.26 if name=="tread" else 1.28 if not name.startswith("bearing-reference") else None,
                "diameter_mm":1.75})
        allids=list(a.parts.values())
        for name,visible,pos in [
            ("01 NIW1 assembled indoor wheel",allids,[350,460,330]),
            ("02 NIW1 open inboard belt and spindle",allids,[-320,-340,310]),
            ("03 NIW1 replaceable smooth tread",[tire,flange,core],[350,400,270]),
        ]:
            a.call("upsert_named_view", {"name":name,"camera":{"position":pos,"target":[0,110,123],"up":[0,0,1]},"visible_body_ids":visible})
        payload=a.save(NATIVE/"Roller-300-indoor-wheel-NIW1.limo")
        metrics=a.bodies()
        for name,body in a.parts.items():
            if not name.startswith("bearing-reference"):
                a.export(body,name)
                print(f"Native export: {name}",flush=True)
        report={"revision":"NIW1","source_s31":"Roller-300.nbcad","source_sha256":SOURCE_HASH,
            "native_executable":str(c._process.args[0]),"native_executable_sha256":digest(c._process.args[0]),
            "authored_at_utc":datetime.now(timezone.utc).isoformat(),"authoring_tool":"tools/design_indoor_wheel.py",
            "authoring_tool_sha256":digest(__file__),"parts":a.parts,"native_body_metrics":metrics,
            "native_project_sha256":digest(NATIVE/"Roller-300-indoor-wheel-NIW1.limo"),
            "native_model_sha256":hashlib.sha256(payload.encode()).hexdigest(),"native_errors":0,
            "physical_fit_qualified":False,"sound_or_grip_tested":False,"chassis_integration_qualified":False,
            "owner":"Roller-300 indoor wheel NIW1","generated_output_budget_bytes":100*1024*1024,
            "release_condition":"Retain candidate and its evidence while referenced; release superseded exclusive slices only after review"}
        (OUT/"native-authoring.json").write_text(json.dumps(report,indent=2)+"\n")
    assert digest(ROOT/"Roller-300.nbcad")==SOURCE_HASH


if __name__=="__main__":
    author()
