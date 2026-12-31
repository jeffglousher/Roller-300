"""K29 lid on the unchanged K28 twin frame. Coordinates and sizes in mm."""
import sys
import json
import math
from pathlib import Path

D = Path(__file__).resolve().parent
K28 = D.parent / 'roller-k28'
sys.path.insert(0, str(K28))
import parts28
from parts28 import k
from lid17 import holes
from proof20 import STATIONS

F = D / 'review'
L = D / 'lid'
BASE = k.load(K28 / 'review/views.json')
FRAME = parts28.parts()
SEATS = [(parts28.LANDS[i][1],parts28.LANDS[i+1][0]) for i in range(2)]
START, END = parts28.LANDS[0][0], parts28.LANDS[-1][1]
RELIEF = .40
RACE = 55.4
LAND = 51.
MOTOR = .4  # clearance per lid from the vehicle midplane


def preflight():
    assert __debug__ and k.runtime_receipt()==BASE['runtime']
    assert BASE['model']['sha256']=='456465b2790461c05a01b6ee508009dbd8afe2b64bb77fdbc97bdd29ab4c6282'
    assert SEATS==[(83.,93.8),(113.5,124.3)] and (START,END)==(79.8,127.5)
    assert BASE['stock']==FRAME and len(BASE['views'])==48
    k.read(BASE['model'])
    return k.native(BASE['model'])


def form(a):
    # Both faces are keyed to the lower seat intervals. The base locates the races.
    b=a.box('Saddle roof',[-41.5,START,123],[83,END-START,31])
    a.bore(b,'Clear hub and spacer',LAND,START-1,END+1)
    for i,(lo,hi) in enumerate(SEATS,1):
        a.bore(b,'Floating seat '+str(i),RACE,lo-RELIEF,hi+RELIEF)
    a.combine(b,a.box('Coupling roof',[-19.7,41,144],[39.4,40,10]))
    a.combine(b,a.box('Case roof',[-23,MOTOR,144],[46,42-MOTOR,10]))
    a.combine(b,a.box('Open lead slot',[-12,-1,143],[24,7,12]),'cut')
    # Full-length side lands stop on the rails. Keep a 0.30 step at the clamp.
    for s in (-1,1):
        x=s*34.5
        gx=.25 if s>0 else .55
        a.combine(b,a.box('Socket '+str(s),[x-3.5-gx,97.75,122],[7+2*gx,12.5,4.8]),'cut')
        a.combine(b,a.box('Rail '+str(s),[12 if s>0 else -23,MOTOR,133.2],[11,42-MOTOR,11.8]))
    a.combine(b,a.box('Case contact',[-13,12,133.5],[26,14,11.5]))
    holes(a,b,STATIONS)
    return b


def build():
    preflight()
    L.mkdir()
    with k.NativeCadClient(timeout_seconds=210)as c:
        c.call('cad_new_project',{})
        a=k.Maker(c)
        b=form(a)
        assert a.ids=={b}
        k.view(c,'01 Mating face',[b],[48,82,-26],[0,65,137])
        k.view(c,'02 Print roof',[b],[110,160,270],[0,65,137])
        c.call('recall_named_view',dict(name='01 Mating face'))
        row=a.output(L,'lid',b,'assembly Z up')
        pose=a.bodies()
        p=L/'lid.limo'
        doc=json.loads(a.save(p))
    with k.NativeCadClient(timeout_seconds=210)as c:
        k.open_model(c,k.native(k.ref(p)))
        copy=json.loads(c.call('cad_project_model',{})['value'])
        for field in ('views','body_features','extrudes','sketches','document'):
            assert doc[field]==copy[field],field
        assert pose==k.Maker(c).bodies()
    preflight()
    k.save(L/'build.json',dict(model=k.ref(p),source=BASE['model'],frame=FRAME['frame']['step'],
           script=k.ref(Path(__file__)),helpers=[k.ref(Path(sys.modules[n].__file__))for n in
           ('parts28','lid17','proof20')],runtime=BASE['runtime'],features=len(doc['document']['history']['features']),
           views=[v['name']for v in doc['views']],lid=row,replayed=True,pose=pose))
    print('Reopened',row['mesh']['triangle_count'],row['mesh']['absolute_signed_mesh_volume_mm3'])


def parts():
    v=k.load(L/'build.json')
    assert v['runtime']==BASE['runtime'] and v['source']==BASE['model'] and v['replayed']
    for f in [v['script'],v['model'],*v['helpers'],v['lid']['step'],v['lid']['stl']]:
        k.read(f)
    return FRAME|{'lid':v['lid']}


if __name__=='__main__':
    build()
