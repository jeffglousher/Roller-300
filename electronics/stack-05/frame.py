"""Author a single, editable lower frame from its interfaces in a private Limo process.
World mm. X forward, Y left, Z up. No old battery structure is imported.
"""
from pathlib import Path
import sys, json, inspect
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
sys.path.insert(0,str(ROOT/'design/roller-k22'))
from carrier22 import (Maker,NativeCadClient,cylinder_z,view,replay,read,ref,save,
                       runtime_receipt,POSE,POINTS,SEAT,LEGS)

GUIDE=25.7
LAND=17
WALL=2.8
BAND_CENTRES=(-91,-49)

def make(a):
    # A single cross tie carries both dock shoulders. Stop faces are outside the dock.
    b=a.box('Dock cross tie',[-120,-63,30],[10,126,6])
    def block(name,x,y,z,length,width,height,mode='join'):
        a.combine(b,a.box(name,[x,y,z],[length,width,height]),mode)
    for s,label in ((-1,'Right'),(1,'Left')):
        def side(what,x,y,z,l,w,h):
            block(label+' '+what,x,y if s>0 else -y-w,z,l,w,h)
        side('dock pad',-128,53,30,18,10,14)
        side('pack seat',-120,LAND,30,142,GUIDE-LAND,6)
        side('guide',-120,GUIDE,30,101,WALL,15)
        # Same four arm seats at Z34. Full contact under all four washers.
        side('arm and post foot',-19,25,30,38,32,4)
    block('Front tie',12,-GUIDE,30,10,2*GUIDE,6)
    block('Insertion stop',19,-GUIDE,36,3,2*GUIDE,3)
    for x in BAND_CENTRES:
        # Open-ended relief across both rails. No secondary rails or threading holes.
        block('Band relief '+str(x),x-6.5,-31,29,13,62,2.4,'cut')
    for x,y in LEGS:
        a.combine(b,cylinder_z(a,'Arm fixing '+str((x,y)),4.5,29,35,x,y),'cut')
    for x,y in POINTS:
        tag=str((x,y))
        a.combine(b,cylinder_z(a,'Mount '+tag,16,33,82,x,y))
        a.combine(b,cylinder_z(a,'Driver bore '+tag,10.4,29,SEAT,x,y),'cut')
        # Two 0.2 mm bridge layers form the flat seat without support under the washer.
        # The 4.6 x 9.2 window lies inside the 10.4 bore. Its half diagonal is 5.143.
        block('Bridge '+tag,x-2.3,y-4.6,SEAT-.2,4.6,9.2,.4,'cut')
        block('Seat '+tag,x-2.3,y-2.3,SEAT,4.6,4.6,.4,'cut')
        a.combine(b,cylinder_z(a,'M4 clearance '+tag,4.5,SEAT+.2,83,x,y),'cut')
    assert a.ids=={b}
    return b

def run():
    assert __debug__
    assert SEAT==71 and len(LEGS)==len(POINTS)==4
    inputs=[ref(Path(__file__)),ref(Path(inspect.getfile(Maker))),ref(Path(inspect.getfile(cylinder_z)))]
    model=D/'Slot.limo'
    assert not model.exists()
    with NativeCadClient(timeout_seconds=210) as c:
        a=Maker(c)
        b=make(a)
        row=a.output(D,'Slot',b,POSE)
        assert read(row['step']).count(b'MANIFOLD_SOLID_BREP(')==1
        for name,eye in [('Frame',[-269,-244,215]),('Underneath',[-290,203,-164]),('Top',[-54,-1,348]),('Dock end',[-385,0,75])]:
            view(c,name,[b],eye,[-55,0,52])
        c.call('recall_named_view',dict(name='Frame'))
        a.save(model)
        c.call('cad_new_project',{})
        doc=replay(c,model)
        assert {v['id'] for v in a.bodies()}=={b}
        features=doc['document']['history']['features']
        assert all(f['status']['state']=='ok' for f in features)
        save(D/'frame.json',dict(frame=row,model=ref(model),sources=inputs,features=len(features),
            views=[v['name'] for v in doc['views']],runtime=runtime_receipt(),release=False))
        print('Replayed',len(features),'features, one solid',row['step'],flush=True)
if __name__=='__main__':run()
