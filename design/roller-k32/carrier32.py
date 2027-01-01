"""K32 mechanical pack relocation. S05 fixed interfaces in world coordinates (mm)."""
from pathlib import Path
import sys
import json
import math

D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'roller-k31'))
import review31 as prior
from review31 import k,h,cylinder_z,S05
S=k.ROOT/'electronics/stack-05'
F=D/'review'
V=k.load(prior.F/'views.json')
SHIFT=12
REAR=-128+SHIFT
FRONT=19+SHIFT
BANDS=(-91+SHIFT,-49+SHIFT)
GUIDE=25.7
WALL=-190
DATA=D/'carrier'


def sources():
    assert __debug__
    refs=[k.ref(prior.F/'views.json'),k.ref(S/'assembly.json'),V['model'],k.ref(S/'frame.py'),
          k.ref(S/'balance.json'),k.ref(S/'slices.json'),k.ref(Path(__file__))]
    assert refs[0]['sha256']=='7fd5dd1f91d77efcab0c5f6e7105ced6ae2c95e01e748cbc887b4916f7f43733'
    assert refs[1]['sha256']=='48d83cb79106fba28eac9e3781c2761ba18f6dac4a4e419c9d3c439ca5ca4de9'
    assert V['runtime']==S05['runtime']==k.runtime_receipt()
    for ref in [*refs,*V['files'].values()]:
        k.read(ref)
    return refs


def slot(a):
    # S05 rails move with the pack. Guide walls terminate at the fixed post feet.
    start=REAR+8
    b=a.box('Rear cross tie',[start,-63,30],[10,126,6])
    def block(name,x,y,z,length,width,height,op='join'):
        a.combine(b,a.box(name,[x,y,z],[length,width,height]),op)
    for s,label in ((-1,'Right'),(1,'Left')):
        def side(name,x,y,z,l,w,t):
            block(label+' '+name,x,y if s>0 else -y-w,z,l,w,t)
        side('stop',REAR,53,30,18,10,14)
        side('land',start,17,30,FRONT+3-start,GUIDE-17,6)
        side('guide',start,GUIDE,30,-19-start,2.8,15)
        side('mount',-19,25,30,38,32,4)
    block('Front tie',FRONT-7,-GUIDE,30,10,2*GUIDE,6)
    block('Insertion stop',FRONT,-GUIDE,36,3,2*GUIDE,3)
    for x in BANDS:
        block('Band relief '+str(x),x-6.5,-31,29,13,62,2.4,'cut')
    for x in (-11,11):
        for s in (-1,1):
            y=s*49
            tag=str((x,y))
            a.zhole(b,'Arm fixing '+tag,4.5,x,34*s,29,35)
            a.combine(b,cylinder_z(a,'Mount '+tag,16,33,82,x,y))
            a.zhole(b,'Driver bore '+tag,10.4,x,y,29,71)
            block('Bridge '+tag,x-2.3,y-4.6,70.8,4.6,9.2,.4,'cut')
            block('Seat '+tag,x-2.3,y-2.3,71,4.6,4.6,.4,'cut')
            a.zhole(b,'Clearance '+tag,4.5,x,y,71.2,83)
    assert a.ids=={b}
    return b


def build():
    src=sources()
    DATA.mkdir()
    with k.NativeCadClient(timeout_seconds=170) as c:
        c.call('cad_new_project',{})
        a=h.ExactMaker(c)
        b=slot(a)
        part=a.output(DATA,'Carrier',b,'assembly Z down')
        assert k.read(part['step']).count(b'MANIFOLD_SOLID_BREP(')==1
        for name,eye in [('Frame',[-269,-244,215]),('Underneath',[-290,203,-164]),
                         ('Top',[-54,-1,348]),('Dock end',[-385,0,75]),('Front stop',[240,182,192])]:
            k.view(c,name,[b],eye,[-41,0,52])
        c.call('recall_named_view',dict(name='Frame'))
        path=DATA/'Carrier.limo'
        d=json.loads(a.save(path))
        met=a.bodies()
    with k.NativeCadClient(timeout_seconds=160) as c:
        k.open_model(c,k.native(k.ref(path)))
        again=json.loads(c.call('cad_project_model',{})['value'])
        for key in ('body_features','sketches','extrudes','document','views'):
            assert again[key]==d[key],key
        assert k.Maker(c).bodies()==met
    assert src==sources()
    k.save(DATA/'build.json',dict(sources=src,runtime=V['runtime'],model=k.ref(path),part=part,
           replay=met,features=len(d['document']['history']['features']),views=[i['name']for i in d['views']]))
    print(met,flush=True)


if __name__=='__main__':
    build()
