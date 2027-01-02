"""Bound vertical room at the four outer race envelopes in K32 and K36.

No regenerated solids or file changes in the source assembly. Use --record
only once. With no arguments, check retained results without launching CAD.
"""
import copy
import json
import math
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent/'roller-k36'))
from wheel36 import k

SOURCES = {
    32: '99b37025c7cec86c10553b9a1387ceae3a0bb0c5115d5c7fd272f770f32a8069',
    36: 'e0bc7fb74b8ff5b910178b4025e685c04fd27a5665a44de2e618664fa10c23e7',
}
PARTS = {13,14,15,16,31,32,33}
OUT = D/'seats.json'


def cases():
    for part in sorted(PARTS):
        yield part, part, 0., True
    for race in range(13,17):
        lid = 32 if race%2 else 33
        for dz in (-.17, -.13, 0., .09, .20):
            # Check both bounding solids at all free poses and the limiting
            # solid at each positive interference control.
            if dz < .20:
                yield race,31,dz,dz==-.17
            if dz > -.17:
                yield race,lid,dz,dz==.20


def inputs(rev):
    path = D.parent/f'roller-k{rev}'/'review'/'views.json'
    v = k.load(path)
    assert v['model']['sha256']==SOURCES[rev]
    src = k.crop(k.native(v['model']),PARTS)
    p = {i:v['metrics'][str(i)] for i in PARTS}
    for i in range(13,17):
        lo,hi = p[i]['bbox_min'],p[i]['bbox_max']
        assert abs((hi[2]+lo[2])/2-123)<.001
        assert abs(abs((hi[1]+lo[1])/2)-(88 if i<=14 else 119))<.001
    return dict(model=v['model'],views=k.ref(path),runtime=v['runtime']),src,p


def measure(c, rev, record):
    refs,src,p = inputs(rev)
    assert refs['runtime']==record['runtime']
    out = dict(**refs,rows=[],restored=False)
    record['models'][str(rev)] = out
    test = copy.deepcopy(src)
    probes = {}
    for n,(a,b,dz,_) in enumerate(cases()):
        body = k.probe(test,n,a,b)
        move = test['body_features'][-2]
        assert move['body_ids']==[a] and move['result_body_ids']==[body] and move['copy']
        move['translation']['z'] = dz
        probes[body] = [a,b,dz]
    scene,met = k.replay(c,test,p)
    assert set(met)==PARTS|set(probes)
    for body,query in probes.items():
        out['rows'].append(dict(query=query,metrics=met[body],**k.topology_receipt(scene[body],body)))
    assert set(k.replay(c,src,p)[1])==PARTS
    assert refs==inputs(rev)[0]
    out['restored']=True
    print('K',rev,len(probes),'operations',flush=True)


def verify(record):
    assert record['script']==k.ref(Path(__file__)) and set(record['models'])=={'32','36'}
    for rev in SOURCES:
        refs,src,p = inputs(rev)
        m = record['models'][str(rev)]
        assert m['restored'] and all(m[key]==ref for key,ref in refs.items())
        assert m['runtime']==record['runtime']
        for (a,b,dz,hit),row in zip(cases(),m['rows'],strict=True):
            assert row['query']==[a,b,dz]
            metrics = row['metrics']
            actual = not row['empty_native_topology']
            assert actual==(row['native_topology_counts']['faces']>0)
            assert actual==(metrics['triangle_count']>0)==(metrics['vertex_count']>0)
            assert hit==actual,(rev,a,b,dz,actual)
            if a==b:
                assert all(math.dist(p[a][key],metrics[key])<.01 for key in ('bbox_min','bbox_max'))
            elif hit:
                assert metrics['bbox_max'][2]<123 if dz<0 else metrics['bbox_min'][2]>123
        print('K'+str(rev),'four races, both lids and lower verified')


def record():
    assert not OUT.exists()
    r = dict(script=k.ref(Path(__file__)),runtime=k.runtime_receipt(),models={},status='started')
    try:
        with k.NativeCadClient(timeout_seconds=180) as c:
            for rev in SOURCES:
                measure(c,rev,r)
        verify(r)
        r['status']='complete'
    except BaseException as e:
        r.update(status='failed',error=repr(e)[:350])
        raise
    finally:
        with OUT.open('x',encoding='utf8') as f:
            json.dump(r,f,indent=1)
            f.write('\n')


if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in ([],['--record'])
    if sys.argv[1:]:
        record()
    else:
        result = k.load(OUT)
        assert result['status']=='complete'
        verify(result)
