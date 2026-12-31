"""K27 actuator packaging, no release. Use the K26 native runtime and manufacturer STEP files."""
from pathlib import Path
import json
import math
import sys

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "roller-k26"))
import wheel26 as k

REVIEW = k.load(k.F / "views.json")
VENDOR = {
    "x330": ("xc.step", "e2f7b060801a1d6a21f23bca2554f29a402f7d73b8498cb201c9e6adf3139eb6"),
    "motor": ("gearmotor.step", "df6f9b71307e711defd4a92241e2d44404305fa574ea5836aa1d15a29da35326"),
}
BASE = {"bed": 31, "lid": 32, "hub": 5, "TPU": 7, "A": 13, "spacer": 11, "B": 15}
MODEL = "K27-input-study.limo"


def paint(a, body, label, rgb):
    a.call("set_body_appearance", dict(body_id=body, color=dict(zip("rgba", (*rgb, 255))),
           color_name=label, material_name="Study", filament_type="Reference", brand="Roller",
           filament_id=None, density_g_cm3=None, diameter_mm=1.75))


def place(a, folder, name):
    file, digest = VENDOR[name]
    src = folder / file
    assert k.sha(src.read_bytes()) == digest
    b = a.import_step(name, src)
    h = math.sqrt(.5)
    if name == "x330":
        # PCD origin on Z, horn tip +6.5. Map source XYZ to -X,Z,Y.
        rot, delta = [0,h,h,0], [0,41.5,123]
    else:
        # Gearbox face 50.50. Turn the two rear flats towards the narrow bed walls.
        rot, delta = [-h,0,0,h], [-23.8941846,50.5-45.506744,123+21.00344276]
    a.call("solid_move_copy", dict(body_ids=[b], rotation=rot, translation=dict(zip("xyz",delta)),
                                  copy=False, pivot=dict(x=0,y=0,z=0)))
    if name == "motor":
        a.move(b, [0,0,0], math.pi/2)
    return b


def shoe(a):
    # Constant X cross section. The foot keys into the former servo ear slot.
    bed = a.box("Seat", [-10,15.5,93], [20,32.75,5.5])
    for label,y,z,length,height in [
        ("Locator",31.2,86.8,2.6,7), ("Rear fence",15.5,98,6.25,10),
        ("Front fence",45.25,98,3,10)]:
        a.combine(bed, a.box(label, [-10,y,z], [20,length,height]))
    return bed


def build(folder, out):
    out.mkdir()
    current = k.native(REVIEW["model"])
    assert k.runtime_receipt() == REVIEW["runtime"]
    assert current["views"][40]["visible_body_ids"] == REVIEW["active"]
    with k.NativeCadClient(timeout_seconds=180) as c:
        c.call("cad_new_project", {})
        a = k.Maker(c)
        parts = {"seat": shoe(a)}
        a.output(out, "keyed-seat", parts["seat"], "flat X side")
        # Solid gauge only. Output fasteners and torque transfer are deliberately unresolved.
        face = a.ring("Face allowance", 24, 0, 48, 55.5)
        a.combine(face, k.old.square(a, "Input flats", 6, 1, 55.2, 67.1))
        parts["gauge"] = face
        # A lead corridor beyond the rear face. The plug itself is a separate receiving check.
        lead = a.box("Lead allowance", [6.7,2,110], [3,20.9,8])
        a.combine(lead, a.box("Up through center", [6.7,2,110], [3,8,50]))
        parts["lead"] = lead
        for name,idx in BASE.items():
            feature = current["body_features"][idx-1]
            assert feature["body_id"] == idx
            a.call("solid_import_step", dict(file_name=feature["file_name"], data_base64=feature["data_base64"]))
            parts[name] = a.added()
        for name in VENDOR:
            parts[name] = place(a, folder, name)
        colors = {"bed":(93,117,141), "lid":(79,154,142), "hub":(55,149,151),
                  "seat":(240,153,44), "x330":(55,69,94), "gauge":(140,102,191),
                  "lead":(228,104,96), "motor":(205,139,48), "TPU":(49,180,201)}
        for name,rgb in colors.items():
            paint(a, parts[name], name, rgb)
        def view(name, names, eye, focus, offsets=None):
            k.view(c, name, [parts[n] for n in names.split()], eye, focus,
                   {parts[n]:off for n,off in (offsets or {}).items()})
        view("01 X330 open bed", "bed seat x330 gauge lead hub A spacer B", [193,143,255],[0,42,115])
        view("02 Keyed seat and lead corridor", "seat x330 lead gauge TPU hub A spacer B",
             [195,108,188],[0,61,119], {"x330":[0,0,24],"lead":[0,0,24],"seat":[0,0,-14]})
        view("03 Output interface study", "x330 seat lead gauge TPU hub A spacer B",
             [230,65,125],[0,65,120])
        view("04 Existing lid", "bed seat x330 lead gauge TPU hub A spacer B lid",
             [186,126,240],[0,36,124],{"lid":[0,0,48]})
        view("05 Gearmotor loose", "bed motor hub A spacer B", [178,97,244],[0,36,119])
        view("06 Two alternatives", "x330 motor seat lead", [185,118,182],[0,30,119],
             {"motor":[0,0,41]})
        view("07 Seat side profile", "seat", [108,31,97],[0,31,97])
        c.call("recall_named_view", dict(name="01 X330 open bed"))
        path = out / MODEL
        doc = json.loads(a.save(path))
        poses = {r["id"]:r for r in a.bodies()}
        assert set(poses) == set(parts.values()) == a.ids
        for name,i in BASE.items():
            for key in ("bbox_min","bbox_max"):
                assert math.dist(poses[parts[name]][key], REVIEW["poses"][str(i)][key]) < .001
        print("poses", {n:[poses[b]["bbox_min"],poses[b]["bbox_max"]] for n,b in parts.items() if n not in BASE})
        k.save(out/"views.json", dict(model=k.ref(path), runtime=REVIEW["runtime"], source=REVIEW["model"],
               maker=k.ref(Path(__file__).resolve()), features=len(doc["document"]["history"]["features"]),
               parts=parts, poses=poses, views=[v["name"] for v in doc["views"]], seat=k.ref(out/"keyed-seat.step")))
    k.read(REVIEW["model"])


if __name__ == "__main__":
    assert __debug__
    build(Path(sys.argv[1]).resolve(), D / sys.argv[2])
