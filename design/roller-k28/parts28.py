"""K28 changes to the K26 INJORA drive. Millimetres, shared wheel axis X0 Z123."""
import base64
import json
import math
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / 'roller-k26'))
import wheel26 as k
from k14 import rotate, shifted, edges, bevel

BASE = k.load(k.F / 'views.json')
OLD = {n: k.STOCK[n]['step'] for n in ('frame', 'lid')}
OLD['frame-coupon'] = k.load(D.parent/'roller-k21/core/build.json')['parts']['frame-coupon']['step']
PART = D/'parts'
F = D/'review'
RACES = [(83., 93.), (114., 124.)]
LANDS = [(79.8, 83.), (93.8, 113.5), (124.3, 127.5)]
FIT = {'cushion': (6, 58.1, 65.7, 4.55, .95, 10, 7.5, 2.5, .6),
       'liner': (6.5, 124.35, 129.9, 8.55, 5.95, 15.8, 13.55, 3.5, 1.15)}


def preflight():
    assert __debug__ and k.runtime_receipt() == BASE['runtime']
    k.read(BASE['model'])
    src = k.native(BASE['model'])
    for name, i in [('frame', 31), ('lid', 32), ('frame-coupon', 34)]:
        assert k.read(OLD[name]) == base64.b64decode(src['body_features'][i-1]['data_base64'])
    return src


def frame(a):
    b = a.import_step('K26 lower', k.ROOT/OLD['frame']['path'])
    for i, (lo, hi) in enumerate(LANDS):
        # Overlap the existing 27.6 radius by 0.8. Stop at the parting plane.
        # Only the outside walls bound the 41.30 stack. Keep the center web
        # clear of both inner faces throughout 0.30 axial travel.
        label = 'Lower shoulder ' + str(i+1)
        land = a.ring(label, 56.8, 51., lo, hi)
        a.combine(land, a.box(label+' half', [-30,lo-1,90], [60,hi-lo+2,33]), 'intersect')
        a.combine(b, rotate(a.c, a, land))
        a.combine(b, land)
    return b


def lid(a):
    b = a.import_step('K26 lid', k.ROOT/OLD['lid']['path'])
    # Remove both upper stops. The lid can now descend without catching
    # either outer ring. Preserve the full transverse web from 95 to 112.
    a.bore(b, 'Inboard upper relief', 55.4, 79., 94.5)
    a.bore(b, 'Outboard upper relief', 55.4, 112.5, 129.)
    for s in (-1, 1):
        # Primary pocket leads in X and Y. Secondary floats in X.
        x = s * 34.5
        g = .25 if s > 0 else .55
        tool = a.box('Pad pocket '+str(s), [x-3.5-g,97.75,122], [7+2*g,12.5,4.8])
        a.combine(b, tool, 'cut')
        # Stop the screw on the frame rails. Keep center servo contact unchanged.
        x = s * 16.5
        foot = a.box('Rail foot '+str(s), [x-4.5,13,133.2], [9,12,1.8])
        a.zhole(foot,'Through foot '+str(s),4.5,x,19,132,136)
        a.combine(b, foot)
    return b


def insert(a, name):
    # Keep the jacket, reliefs, 45 degree leads and seated geometry from K14.
    c, lo, hi, od, bore, split, floor, w, rad = FIT[name]
    b = k.old.square(a,name+' jacket',c,od,lo,hi)
    a.combine(b,k.old.square(a,name+' bore',c,bore,lo-.2,hi+.2),'cut')
    bevel(a,b,hi,.45,split,lo)
    t = a.box(name+' relief',[floor-2.5,lo-.25,123-w],[2.5,hi-lo+.5,2*w])
    ids = [i for s in (-1,1) for i in edges(a,t,lambda x,y,z:abs(x-floor)<1e-4 and abs(z-s*w)<1e-4)]
    assert len(ids) == 2
    a.call('solid_fillet',dict(body_id=t,edge_ids=ids,radius=rad,tangent_chain=False))
    a.move(t,[0,0,0],math.pi/4)
    a.repeats(b,t,n=4)
    return b


def part(name):
    preflight()
    folder = PART/name
    folder.mkdir(parents=True)
    with k.NativeCadClient(timeout_seconds=180) as c:
        c.call('cad_new_project', {})
        a = k.Maker(c)
        b = (frame(a) if name=='frame' else lid(a) if name=='lid' else insert(a,name))
        assert a.ids == {b}
        if name=='frame':
            eye, focus = [172,154,252], [0,0,102]
        elif name=='lid':
            eye, focus = [98,121,20], [0,69,135]
        else:
            eye, focus = [40,FIT[name][1]-66,158], [0,FIT[name][1],123]
        primary = '01 '+name
        k.view(c,primary,[b],eye,focus)
        data = {name:a.output(folder,name,b,k.STOCK[name]['pose'])}
        if name=='frame':
            h = shifted(c,a,b,[0,0,0])
            a.combine(h,a.box('Production center cut',[-55,0,45],[110,140,130]),'intersect')
            data['frame-coupon'] = a.output(folder,'frame-coupon',h)
            k.view(c,'02 Lower seats',[h],[86,166,182],[0,87,106])
        c.call('recall_named_view',dict(name=primary))
        path = folder/(name+'.limo')
        doc = json.loads(a.save(path))
        poses = {r['id']:r for r in a.bodies()}
        assert set(poses)=={u['body'] for u in data.values()}
    with k.NativeCadClient(timeout_seconds=210) as c:
        k.open_model(c,k.native(k.ref(path)))
        saved = json.loads(c.call('cad_project_model',{})['value'])
        for field in ('views','body_features','extrudes','sketches','document'):
            assert saved[field]==doc[field],field
        assert {r['id']:r for r in k.Maker(c).bodies()} == poses
    preflight()
    k.save(folder/'build.json',dict(parts=data,poses=poses,model=k.ref(path),source=BASE['model'],
           script=k.ref(Path(__file__)),runtime=BASE['runtime'],replayed=True,
           features=len(doc['document']['history']['features']),views=[v['name'] for v in doc['views']]))


def parts():
    out = {}
    for name in ('lid','frame','cushion','liner'):
        data = k.load(PART/name/'build.json')
        assert data['runtime']==BASE['runtime'] and data['replayed']
        k.read(data['script'])
        k.read(data['model'])
        for key, item in data['parts'].items():
            k.read(item['step'])
            if 'stl' in item:
                k.read(item['stl'])
            out[key] = item
    return out


if __name__=='__main__':
    for name in sys.argv[1:]:
        part(name)
