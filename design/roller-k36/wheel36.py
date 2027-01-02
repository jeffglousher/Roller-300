"""K36 one-piece rolling-diameter coupon, built on the existing positive-Y socket."""
from pathlib import Path
import json
import math
import sys

D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'roller-k35'))
import parts35 as last
from parts35 import k,h

W=D/'wheel'
F=D/'review'
V=k.load(last.F/'views.json')
CENTER=k.STOCK['wheel-center']['installed']
R=123.
RING=112.5
ROOT=30.
SPOKES=8
HALF=7.
BLEND=10.
Y0,Y1=130.,140.3


def sources():
    assert __debug__ and V['runtime']==k.runtime_receipt()
    assert V['model']['sha256']=='cc3bf35246465cf294d74de45f1205a7ca4205e537d5007d32b1cdde1fc2485e'
    assert CENTER['sha256']=='c84c526d53a4b5224dacfa3bdfed9056ac6dc4c1daac04ceb0dd481217593b19'
    params=k.load(k.ROOT/'parameters.json')
    assert params['wheel_diameter']==2*R and params['wheel_rigid_rim_diameter']==230
    refs=[k.ref(Path(__file__)),V['model'],CENTER]
    for r in refs:
        k.read(r)
    return refs


def outline():
    # Window centered at twelve o'clock. A straight side is parallel to the
    # spoke axis and HALF away. Offset the two end-circle centers by their radii.
    q=math.pi/SPOKES
    unit=complex(math.sin(q),math.cos(q))
    normal=1j*unit
    inner=(ROOT-HALF)/(1-math.sin(q))
    small=inner-ROOT
    c=complex(0,inner)
    p=c-normal*small
    d=unit*math.sqrt((RING-BLEND)**2-(HALF+BLEND)**2)+normal*(HALF+BLEND)
    t=d-normal*BLEND
    s=d/abs(d)*RING
    mid=d+BLEND*(d/abs(d)-normal)/abs(d/abs(d)-normal)
    return p,t,mid,s,small


def opening(a):
    name='Tangent windows'
    p,t,mid,s,_=outline()
    def xy(z):
        return dict(x=z.real,y=123+z.imag)
    def mirror(z):
        return -z.conjugate()
    def arc(u,m,v):
        a.call('sketch_add_arc_3pt',dict(p1=xy(u),p2=xy(m),p3=xy(v)))
    def line(u,v):
        a.call('sketch_add_line_locked',{'from':xy(u),'to_hint':xy(v)})
    a.call('sketch_begin',dict(name=name,plane=dict(type='origin_plane',plane='xz')))
    line(p,t)
    arc(t,mid,s)
    arc(s,1j*RING,mirror(s))
    arc(mirror(s),mirror(mid),mirror(t))
    line(mirror(t),mirror(p))
    arc(mirror(p),1j*ROOT,p)
    a.call('sketch_finish',{})
    sk=json.loads(a.call('cad_project_model',{})['value'])['sketches'][-1]
    arcs=[e['radius'] for _,e in sk['snapshot']['entities'] if e['type']=='arc']
    print('radii',arcs,flush=True)
    assert all(abs(u-v)<1e-6 for u,v in zip(arcs,[BLEND,RING,BLEND,outline()[-1]],strict=True))
    a.call('solid_extrude',dict(sketch_name=name,profile_indices=[0],operation='new_body',
           extent=dict(type='symmetric',distance=14),taper_angle_deg=0,flip=False,target_body_ids=[]))
    tool=a.added()
    a.move(tool,[0,135,0])
    return tool


def make():
    src=sources()
    path=W/'K36-Wheel-246.limo'
    assert not W.exists()
    with k.NativeCadClient(timeout_seconds=200) as c:
        c.call('cad_new_project',{})
        a=h.ExactMaker(c)
        b=a.import_step('Original K26 socket',k.ROOT/CENTER['path'])
        a.combine(b,a.ring('Rolling diameter 246',2*R,46,Y0,Y1))
        tool=opening(a)
        a.repeats(b,tool,SPOKES)
        assert a.ids=={b}
        k.paint(c,b)
        k.view(c,'01 Outboard',[b],[112,384,260],[0,132,123])
        k.view(c,'02 Straight on',[b],[0,540,123],[0,132,123])
        k.view(c,'03 Liner side',[b],[201,-165,213],[0,132,123])
        c.call('recall_named_view',dict(name='01 Outboard'))
        W.mkdir()
        doc=json.loads(a.save(path))
        part=a.output(W,'wheel-246',b,'outboard down')
        assert k.read(part['step']).count(b'MANIFOLD_SOLID_BREP(')==1
        print(part['mesh'],flush=True)
        poses=a.bodies()
    with k.NativeCadClient(timeout_seconds=200) as c:
        k.open_model(c,k.native(k.ref(path)))
        result=json.loads(c.call('cad_project_model',{})['value'])
        assert all(doc[key]==result[key] for key in ('views','body_features','sketches','document'))
        assert k.Maker(c).bodies()==poses
    assert src==sources()
    k.save(W/'wheel.json',dict(sources=src,model=k.ref(path),runtime=V['runtime'],part=part,
           features=len(doc['document']['history']['features']),poses=poses,replayed=True))


def wheel():
    r=k.load(W/'wheel.json')
    assert r['sources']==sources() and r['runtime']==V['runtime'] and r['replayed']
    for ref in (r['model'],r['part']['step'],r['part']['stl']):
        k.read(ref)
    return r['part']


if __name__=='__main__':
    make()
