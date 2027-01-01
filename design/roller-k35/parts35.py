"""Coupon only. Open the webs between working stations without moving the joints."""
from pathlib import Path
import json
import sys

D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'roller-k34'))
import coupon34 as base
from coupon34 import k,h,K30
P=D/'parts'
F=D/'review'
B=k.load(base.P/'build.json')
L=k.load(h.D/'lid/build.json')
V=k.load(base.F/'views.json')
STOCK={'frame':B['frame'],'lid':L['parts']['lid']}
PARENTS={'frame':B['model'],'lid':L['model']}


def sources():
    assert __debug__ and B['runtime']==L['runtime']==k.runtime_receipt()
    assert V['model']['sha256']=='f7ee0a1212226bd71ad4425473cf334e626d990580988952c3667415ddd3f777'
    assert B['model']['sha256']=='00fcc1d03835c4ce5601211267c9c606b41bb86253bbb4f01c6c3b5fe00df015'
    assert L['model']['sha256']=='9a4e7b79b9340a409251ed78e963b6100f7110e5ac989d3a629f4527caad4849'
    refs=[k.ref(Path(__file__)),V['model'],*PARENTS.values(),*[part['step']for part in STOCK.values()]]
    for ref in refs:
        k.read(ref)
    return refs


def through(a,name,p,z0,z1):
    # A vertical prism with clipped corners. Every wall is parallel to the print axis.
    a.call('sketch_begin',dict(name=name,plane=dict(type='origin_plane',plane='xy')))
    for first,last in zip(p,p[1:]+p[:1]):
        a.call('sketch_add_line_locked',{'from':dict(zip('xy',first)),'to_hint':dict(zip('xy',last))})
    a.call('sketch_finish',{})
    sk=json.loads(a.call('cad_project_model',{})['value'])['sketches'][-1]
    pts=[(e['position']['x'],e['position']['y'])for _,e in sk['snapshot']['entities']if e['type']=='point']
    assert pts==p or pts==p+p[:1],pts
    a.call('solid_extrude',dict(sketch_name=name,profile_indices=[0],operation='new_body',
           extent=dict(type='symmetric',distance=z1-z0),taper_angle_deg=0,flip=False,target_body_ids=[]))
    b=a.added()
    a.move(b,[0,0,(z0+z1)/2])
    return b


def window(x,y0,y1,chamfer=3):
    d=chamfer
    return [(-x+d,y0),(x-d,y0),(x,y0+d),(x,y1-d),(x-d,y1),(-x+d,y1),(-x,y1-d),(-x,y0+d)]


def tools(a,role):
    if role=='lid':
        edge=[(6,31),(10,35),(10,43),(14,47),(14,57),(20,63),(20,71),(16,75)]
        return [through(a,'Inspection opening',edge+[(-x,y)for x,y in reversed(edge)],121,156),
                through(a,'Between races',window(21,98,109),121,156)]
    # Leave the full R94 outline. Remove unused arch screw bosses and relieve from
    # the free (last printed) edge. The 9 mm crosspiece starts directly on the bed.
    tools=[]
    for name,p in [('Hub',window(19,60,75)),('Spacer',window(21,98,109))]:
        t=through(a,name+' view',p,78,125)
        tools.extend([t,h.rotate(a.c,a,t)])
    for s,label in [(-1,'Rear'),(1,'Front')]:
        ear=a.box(label+' omit arch post',[55 if s>0 else -78,65,80],[23,13.5,46])
        tools.extend([ear,h.rotate(a.c,a,ear)])
        pts=[(48,-47),(78,-47),(78,-14),(73,-9),(53,-9),(48,-14)]
        if s<0:
            pts=[(-x,y)for x,y in reversed(pts)]
        relief=h.prism(a,label+' open cheek',pts,77,84)
        tools.extend([relief,h.rotate(a.c,a,relief)])
    return tools


def build(role):
    src=sources()
    doc=k.native(PARENTS[role])
    path=P/(role+'.limo')
    assert not path.exists() and not (P/(role+'.json')).exists()
    P.mkdir(exist_ok=True)
    with k.NativeCadClient(timeout_seconds=200)as c:
        k.open_model(c,doc)
        a=h.ExactMaker(c)
        ids={b['id']for b in a.bodies()}
        a.ids=ids
        b=STOCK[role]['body']
        cutters=tools(a,role)
        a.combine_many(b,cutters,'cut')
        assert a.ids==ids
        poses=a.bodies()
        part=a.output(P,role,b,'assembly Z up')
        assert k.read(part['step']).count(b'MANIFOLD_SOLID_BREP(')==1
        m=part['mesh']
        for key in ('bbox_min_mm','bbox_max_mm'):
            assert m[key]==STOCK[role]['mesh'][key]
        lo=m['absolute_signed_mesh_volume_mm3']
        hi=STOCK[role]['mesh']['absolute_signed_mesh_volume_mm3']
        print(role,hi,lo,flush=True)
        assert 0<lo<hi
        center=[0,0,102]if role=='frame'else[0,64,137]
        eye=[220,290,-138]if role=='frame'else[98,135,274]
        k.view(c,'K35 coupon openings',[b],eye,center)
        c.call('recall_named_view',dict(name='K35 coupon openings'))
        written=json.loads(a.save(path))
        assert written['views'][:-1]==doc['views']
        assert written['body_features'][:len(doc['body_features'])]==doc['body_features']
    with k.NativeCadClient(timeout_seconds=190)as c:
        k.open_model(c,k.native(k.ref(path)))
        replay=json.loads(c.call('cad_project_model',{})['value'])
        for key in ('document','body_features','sketches','views','extrudes'):
            assert written[key]==replay[key],key
        assert poses==k.Maker(c).bodies()
    assert sources()==src
    k.save(P/(role+'.json'),dict(sources=src,model=k.ref(path),part=part,runtime=B['runtime'],
           views=[v['name']for v in written['views']],features=len(written['document']['history']['features']),
           removed_mm3=hi-lo,poses=poses,cutters=len(cutters),replayed=True))


def stock():
    src=sources()
    parts={}
    for n in STOCK:
        entry=k.load(P/(n+'.json'))
        assert entry['sources']==src and entry['replayed']
        k.read(entry['model'])
        parts[n]=entry['part']
        for key in ('step','stl'):
            k.read(parts[n][key])
    return parts


if __name__=='__main__':
    for key in sys.argv[1:]:
        build(key)
