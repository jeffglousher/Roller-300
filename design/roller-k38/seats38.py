"""Regenerate just the four race sections with native sketches, then replay the K30 histories."""
import base64
import json
import math
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent/'roller-k36'))
from wheel36 import k, h

P = D/'parts'
V = k.load(D.parent/'roller-k32/review/views.json')
B = k.load(D.parent/'roller-k31/integrated/build.json')
SRC = {n:k.load(h.D/n/'build.json') for n in ('frame','lid')}
R = 27.54    # 55.00 OD gauge, 0.04 radial. Trial value, pending printed gauge.


def sources():
    assert __debug__ and k.runtime_receipt() == V['runtime'] == B['runtime']
    refs = [V['model'],B['model'],SRC['frame']['model'],SRC['lid']['model']]
    for ref,sha in zip(refs,[
        '99b37025c7cec86c10553b9a1387ceae3a0bb0c5115d5c7fd272f770f32a8069',
        '16e2092e0608f51014b6e3fc095091475b6f58424470d5fff706d2dd9fe11d73',
        'a789167d69e4933d69442859b621471721957a87c0adecb90b43eb2f2d3c9ef2',
        '9a4e7b79b9340a409251ed78e963b6100f7110e5ac989d3a629f4527caad4849'],strict=True):
        assert ref['sha256']==sha
        k.read(ref)
    assert h.SEATS == [(83,93.8),(113.5,124.3)] and h.OFFSET==.22 and h.RELIEF==.4
    return refs


def save_model(c,a,doc,folder,title,outputs):
    k.open_model(c,doc)
    a.ids={b['id'] for b in a.bodies()}
    assert set(outputs.values())<=a.ids
    parts={n:a.output(folder,n,i,'assembly Z up') for n,i in outputs.items()}
    c.call('recall_named_view',dict(name=doc['views'][0]['name']))
    path=folder/(title+'.limo')
    saved=json.loads(a.save(path))
    assert saved['views']==doc['views']
    poses=a.bodies()
    reopen(path,saved,poses)
    return dict(model=k.ref(path),parts=parts,replayed=True,poses=poses,
                features=len(saved['document']['history']['features']),views=[s['name']for s in saved['views']])


def reopen(path,saved,poses):
    with k.NativeCadClient(timeout_seconds=200) as c:
        k.open_model(c,k.native(k.ref(path)))
        replay=json.loads(c.call('cad_project_model',{})['value'])
        for n in ('views','sketches','body_features','extrudes','document'):
            assert replay[n]==saved[n],n
        assert k.Maker(c).bodies()==poses


def build():
    refs=sources()
    P.mkdir()
    with k.NativeCadClient(timeout_seconds=200)as c:
        c.call('cad_new_project',{})
        a=h.ExactMaker(c)
        for i,(lo,hi) in enumerate(h.SEATS):
            h.roof(a,'6907 pocket '+str(i),R,lo,hi)
            for x in (-h.OFFSET,h.OFFSET):
                a.ring('Race '+str((i,x)),2*R,0,lo-h.RELIEF,hi+h.RELIEF,(x,123))
        fresh=json.loads(c.call('cad_project_model',{})['value'])
        replacements={s['name']:s for s in fresh['sketches']}
        out={}
        for n,source in SRC.items():
            doc=k.native(source['model'])
            changed=[]
            for s in doc['sketches']:
                if s['name'] in replacements:
                    new=replacements.pop(s['name'])
                    assert new['plane']==s['plane'] and new['basis']==s['basis']
                    for field in ('snapshot','profile_identities','entity_id_high_water'):
                        s[field]=new[field]
                    changed.append(s['name'])
            assert len(changed)==4
            for ext in doc['extrudes']:
                if ext['sketch_name'].startswith('Crown tangent '):
                    assert ext['extent']==dict(type='distance',distance=27.6)
                    ext['extent']['distance']=R
                    changed.append(ext['sketch_name'])
            assert len(changed)==(6 if n=='lid' else 4)
            out[n]=save_model(c,a,doc,P,n,{n:1})|dict(changed=changed)
            print('Replayed',n,flush=True)
        assert not replacements
    assert sources()==refs
    k.save(P/'seats.json',dict(sources=refs,script=k.ref(Path(__file__)),runtime=V['runtime'],
           radius=R,**out))


if __name__=='__main__':
    build()
