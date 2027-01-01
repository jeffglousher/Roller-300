"""Cut two true R94 partial end plates from the integrated K31 lower, in mm."""
import json
import math
import sys
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'roller-k31'))
import review31 as r
from review31 import k,h,K30,Proof
P=D/'parts'
F=D/'review'
SOURCE=k.load(r.P/'build.json')
Z=82


def sources():
    assert __debug__ and SOURCE['replayed'] and SOURCE['runtime']==K30['runtime']==k.runtime_receipt()
    assert SOURCE['model']['sha256']=='16e2092e0608f51014b6e3fc095091475b6f58424470d5fff706d2dd9fe11d73'
    assert h.parts()==K30['stock']
    refs=dict(parent=SOURCE['model'],assembly=K30['model'],original=SOURCE['parts']['base']['step'],
              lid=K30['stock']['lid']['step'],script=k.ref(Path(__file__)))
    for ref in refs.values():
        k.read(ref)
    return refs


def build():
    refs=sources()
    P.mkdir()
    doc=k.native(refs['parent'])
    with k.NativeCadClient(timeout_seconds=180)as c:
        k.open_model(c,doc)
        a=h.ExactMaker(c)
        b,arch=[SOURCE['parts'][key]['body']for key in ('base','arch')]
        a.ids={b,arch}
        a.combine(b,a.box('Trim to housing underside',[-110,-150,10],[220,300,Z-10]),'cut')
        assert a.ids=={b,arch}
        frame=a.output(P,'Coupon',b,'assembly Z up')
        assert k.read(frame['step']).count(b'MANIFOLD_SOLID_BREP(')==1
        k.view(c,'05 Coupon only',[b],[233,303,286],[0,0,103])
        k.view(c,'06 Remaining true arcs',[b],[10,410,105],[0,0,103])
        c.call('recall_named_view',dict(name='05 Coupon only'))
        dest=P/'Coupon.limo'
        written=json.loads(a.save(dest))
        poses=a.bodies()
        assert written['views'][:4]==doc['views']
    with k.NativeCadClient(timeout_seconds=180)as c:
        k.open_model(c,k.native(k.ref(dest)))
        new=json.loads(c.call('cad_project_model',{})['value'])
        for name in ('document','sketches','body_features','views','extrudes'):
            assert new[name]==written[name],name
        assert k.Maker(c).bodies()==poses
    assert sources()==refs
    k.save(P/'build.json',dict(sources=refs,model=k.ref(dest),runtime=SOURCE['runtime'],poses=poses,
           cut_z=Z,replayed=True,frame=frame,features=len(written['document']['history']['features']),
           views=[v['name']for v in written['views']]))
    print(poses,frame['mesh']['absolute_signed_mesh_volume_mm3'],flush=True)


if __name__=='__main__':
    build()
