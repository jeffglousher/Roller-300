"""K31 axle-centered end plates, in mm. The middle remains open for a later skin."""
import json
import math
from pathlib import Path
import sys

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent/'roller-k30'))
import housing30 as h
from housing30 import k
from proof17 import cylinder_z

F = D/'review'
K30 = k.load(h.F/'views.json')
S05 = k.load(k.ROOT/'electronics/stack-05/assembly.json')
R, START, END = 94, 78.5, 82.5
X, Y = 66, 73
AXLE = 123


def sources():
    assert __debug__ and k.runtime_receipt() == K30['runtime'] == S05['runtime']
    assert K30['model']['sha256'] == 'a96ebf51ab9d5ebab6aabd7b1c17f8266b5be4f8f57cf986d1e4d10955cb6fc5'
    assert h.parts() == K30['stock']
    files = {name: K30['stock'][name]['step'] for name in ('frame', 'lid', 'strap')}
    files.update({n:k.old.FILES[n] for n in ('pack','saddle','wheel','trim','tread_contact','rim-ring')})
    files.update({n:r for n,r in S05['inputs'].items() if n != 'frame'})
    for side in ('Left','Right'):
        files[side] = k.ref(k.ROOT/f'electronics/stack-03/{side}.step')
    for r in [K30['model'], *files.values()]:
        k.read(r)
    return files


def half(a, top):
    body = a.ring('Arch circle' if top else 'Base circle',2*R,0,START,END)
    a.combine(body,a.box('Upper half' if top else 'Lower half',[-100,70,23 if top else AXLE],[200,20,100]),'cut')
    if top:
        # Open from below. The lid can stay seated while the cheek lifts.
        a.combine(body,a.box('Lid allowance',[-42.5,70,120],[85,20,35]),'cut')
    else:
        # Overlap the sound K30 side rails, clear the coupling and bearing throats.
        a.combine(body,a.box('Keep journals open',[-29,70,83],[58,20,43]),'cut')
    for sign in (-1,1):
        x = sign*X
        z = AXLE if top else 105
        a.combine(body,a.box(('High ear ' if top else 'Low ear ')+str(sign),[x-8,67,z],[16,13,10 if top else 18]))
        if top:
            a.zhole(body,'M4 '+str(sign),4.5,x,Y,121,135)
        else:
            h.slot(a,body,x,Y,118.6)
    return body


def build():
    files=sources()
    dest=D/'parts'
    dest.mkdir(exist_ok=True)
    assert not any(dest.iterdir())
    with k.NativeCadClient(timeout_seconds=190) as c:
        c.call('cad_new_project',{})
        a=h.ExactMaker(c)
        lower=half(a,False)
        a.combine(lower,h.rotate(c,a,lower))
        frame=a.import_step('K30 uncut',k.ROOT/files['frame']['path'])
        a.combine(frame,lower)
        arch=half(a,True)
        assert a.ids=={frame,arch}
        parts={name:a.output(dest,name,b,pose) for name,b,pose in (
            ('base',frame,'assembly Z up'),('arch',arch,'outboard down'))}
        k.view(c,'01 Integrated lower',[frame],[310,253,329],[0,0,88])
        k.view(c,'02 Removable arch',[arch],[86,297,222],[0,79,160])
        k.view(c,'03 Joint',[frame,arch],[174,230,166],[0,64,121],{arch:[0,0,32]})
        c.call('recall_named_view',dict(name='01 Integrated lower'))
        model=dest/'Chassis.limo'
        doc=json.loads(a.save(model))
        poses=a.bodies()
    with k.NativeCadClient(timeout_seconds=190) as c:
        k.open_model(c,k.native(k.ref(model)))
        replay=json.loads(c.call('cad_project_model',{})['value'])
        for name in ('document','sketches','body_features','views','extrudes'):
            assert replay[name]==doc[name],name
        assert k.Maker(c).bodies()==poses
    assert sources()==files
    k.save(dest/'build.json',dict(model=k.ref(model),parts=parts,sources=files,
           script=k.ref(Path(__file__)),runtime=K30['runtime'],replayed=True,poses=poses,
           features=len(doc['document']['history']['features']),views=[r['name'] for r in doc['views']]))
    print('reopened',poses,flush=True)


if __name__=='__main__':
    build()
