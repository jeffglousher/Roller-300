"""One removable K36 traction band. Millimetres, axle Y, outboard positive."""
import json
import math
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / 'roller-k36'))
import wheel36 as w
from wheel36 import k, h

T = D / 'tire'
F = D / 'review'
V = k.load(w.F / 'views.json')
FREE = 122.4
SEAT = w.R
GAUGE = 1.2
HOOK = 1.0
LEFT, RIGHT = w.Y0 - .25, w.Y1 + .25
START, END = LEFT - 1, RIGHT + 1.4


def sources():
    assert __debug__ and V['runtime'] == k.runtime_receipt()
    assert V['model']['sha256'] == 'e0bc7fb74b8ff5b910178b4025e685c04fd27a5665a44de2e618664fa10c23e7'
    refs = dict(script=k.ref(Path(__file__)), model=V['model'], wheel=w.wheel()['step'],
                views=k.ref(w.F/'views.json'))
    assert refs['wheel'] == V['files']['wheel']
    for ref in refs.values():
        k.read(ref)
    return refs


def profile(r):
    # One square bed-side fence. Opposite fence starts with 0.2 mm,
    # followed by a 1:1 ramp and three full layers at the narrowest ID.
    return [[round(x, 5), round(y, 5)] for x, y in (
        (r+GAUGE, START), (r+GAUGE, END), (r-HOOK, END),
        (r-HOOK, RIGHT+.8), (r-.2, RIGHT), (r, RIGHT),
        (r, LEFT), (r-HOOK, LEFT), (r-HOOK, START))]


def revolve(a, name, r):
    a.rectangle(name, profile(r), 'xy')
    a.call('solid_revolve', dict(sketch_name=name, profile_indices=[0],
           axis_origin=dict(x=0,y=0), axis_direction=dict(x=0,y=1),
           angle_deg=360, flip=False, operation='new_body', target_body_ids=[]))
    b = a.added()
    a.move(b, [0,0,123])
    return b


def paint(c, b):
    c.call('set_body_appearance', dict(body_id=b, color=dict(r=248,g=153,b=43,a=255),
           color_name='Removable tread', material_name='TPU for AMS', filament_type='TPU',
           brand='Bambu Lab', filament_id=None, density_g_cm3=None, diameter_mm=1.75))


def make():
    src = sources()
    assert not T.exists()
    with k.NativeCadClient(timeout_seconds=160) as c:
        c.call('cad_new_project', {})
        a = h.ExactMaker(c)
        b = revolve(a, 'Print relaxed', FREE)
        paint(c,b)
        k.view(c,'01 Free tire',[b],[191,399,246],[0,135,123])
        k.view(c,'02 Upper ramp',[b],[0,163,258],[0,136,246])
        c.call('recall_named_view',dict(name='01 Free tire'))
        T.mkdir()
        dest = T/'K37-Tire.limo'
        saved = json.loads(a.save(dest))
        free = a.output(T, 'K37-tire', b, 'inboard down')
        poses = a.bodies()
        # Separate nominal interface gauge. This is never a print body.
        c.call('cad_new_project', {})
        a = h.ExactMaker(c)
        seated = a.output(T, 'seated-gauge', revolve(a,'Seated contact',SEAT))
        for part in (free,seated):
            assert k.read(part['step']).count(b'MANIFOLD_SOLID_BREP(') == 1
    with k.NativeCadClient(timeout_seconds=160) as c:
        k.open_model(c, k.native(k.ref(dest)))
        readback = json.loads(c.call('cad_project_model',{})['value'])
        for key in ('document','sketches','revolves','body_features','views'):
            assert saved[key] == readback[key]
        assert k.Maker(c).bodies() == poses
    assert src == sources()
    k.save(T/'build.json',dict(sources=src, runtime=V['runtime'], model=k.ref(dest),
           print_part=free, contact=seated, replayed=True, poses=poses,
           free_section=profile(FREE), seated_section=profile(SEAT)))
    print(free['mesh'])


def stock():
    r = k.load(T/'build.json')
    assert r['sources']==sources() and r['replayed'] and r['runtime']==V['runtime']
    for ref in (r['model'],r['print_part']['step'],r['print_part']['stl'],r['contact']['step']):
        k.read(ref)
    return r


if __name__ == '__main__':
    make()
