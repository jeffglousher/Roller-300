"""K33 removable receiver shelf and installation gauges, in K30 assembly coordinates."""
from pathlib import Path
import json
import sys

D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'roller-k32'))
from carrier32 import k,h,prior,cylinder_z

BASE=prior.K30
F=D/'review'
G=D/'shelf'
FIX=[(x,y) for x in (-11,11) for y in (-49,49)]
SHA='a96ebf51ab9d5ebab6aabd7b1c17f8266b5be4f8f57cf986d1e4d10955cb6fc5'


def source():
    assert __debug__ and BASE['model']['sha256']==SHA
    k.read(BASE['model'])
    assert BASE['runtime']==k.runtime_receipt()
    return k.ref(Path(__file__))


def shelf(a):
    b=a.box('Receiver wing', [12,-56,79],[63,112,3])
    for s in (-1,1):
        tag='R' if s<0 else 'L'
        a.combine(b,a.box(tag+' foot',[-19,40 if s>0 else -56,79],[31,16,3]))
        a.combine(b,a.box(tag+' trim',[26,28 if s>0 else -57,78],[50,29,5]),'cut')
        for x in (40,61):
            a.combine(b,a.box(tag+' strap '+str(x),[x-5.5,20.5*s-1.75,78],[11,3.5,5]),'cut')
    for x,y in FIX:
        a.zhole(b,'Clear '+str((x,y)),4.5,x,y,78,83)
    assert a.ids=={b}
    return b


def hardware(a,x,y):
    # Conservative occupied envelopes, with the nut drawn up to the slot floor.
    b=cylinder_z(a,'Cap '+str((x,y)),7,74.2,78.2,x,y)
    a.combine(b,cylinder_z(a,'Washer '+str((x,y)),9,78.2,79,x,y))
    a.combine(b,cylinder_z(a,'M4 '+str((x,y)),4,78.2,90.2,x,y))
    a.combine(b,h.nut(a,'AF7 '+str((x,y)),x,y,89.2))
    return b


def build():
    script=source()
    G.mkdir()
    with k.NativeCadClient(timeout_seconds=170) as c:
        c.call('cad_new_project',{})
        a=h.ExactMaker(c)
        b=shelf(a)
        part=a.output(G,'Shelf',b,'assembly Z down')
        assert k.read(part['step']).count(b'MANIFOLD_SOLID_BREP(')==1
        k.view(c,'Mounting feet',[b],[-110,135,200],[26,0,80])
        k.view(c,'Strap slots',[b],[27,-1,299],[27,0,80])
        path=G/'Shelf.limo'
        doc=json.loads(a.save(path))
        met=a.bodies()
    with k.NativeCadClient(timeout_seconds=170) as c:
        k.open_model(c,k.native(k.ref(path)))
        again=json.loads(c.call('cad_project_model',{})['value'])
        for key in ('body_features','sketches','extrudes','document','views'):
            assert again[key]==doc[key],key
        assert k.Maker(c).bodies()==met
        def export(name,b):
            return a.output(G,name,b)['step']
        c.call('cad_new_project',{})
        a=h.ExactMaker(c)
        files={'Shelf':part['step']}
        files['Receiver']=export('Receiver',a.box('Case allowance',[32,-18,82],[38,36,30]))
        for i,(x,y) in enumerate(FIX):
            name='Fix'+str(i)
            files[name]=export(name,hardware(a,x,y))
        for s,key in [(-1,'Right'),(1,'Left')]:
            files[key]=export(key,a.box(key+' exit',[-4,3*s-2,93],[8,4,68]))
        # Full straight insertion volumes. Nut travels from outside the housing.
        pocket=h.nut(a,'Nut nose',11,49,89.2)
        a.combine(pocket,a.box('Nut travel',[11,45.5,86],[23,7,3.2]))
        files['NutSweep']=export('NutSweep',pocket)
        files['Driver']=export('Driver',cylinder_z(a,'Access',10,48,78.2,11,49))
        for x in (40,61):
            for y in (-20.5,20.5):
                key='Tie'+str((x,y))
                files[key]=export(key,a.box('Tie passage '+key,[x-4,y-1,73],[8,2,18]))
    assert source()==script
    k.save(G/'build.json',dict(script=script,base=BASE['model'],runtime=BASE['runtime'],part=part,
           native=k.ref(path),replayed=met,features=len(doc['document']['history']['features']),files=files))


if __name__=='__main__':
    build()
