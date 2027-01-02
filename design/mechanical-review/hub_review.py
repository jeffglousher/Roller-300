"""Do the printed hub and spacer hit either housing at the low race test pose?"""
import copy
import sys
from pathlib import Path

from seat_review import D, k, SOURCES, OUT as SEATS, verify as check_seats

OUT = D/'hub.json'
BODIES = {5,6,11,12,31,32,33}


def plan():
    for n in sorted(BODIES):
        yield n,n,0,True
    for item in (5,6,11,12):
        for fixed in (31,32 if item%2 else 33):
            yield item,fixed,-.13,False
        # Intentionally displace the hub or spacer into solid material.
        yield item,31,-9,True


def inputs(rev):
    v = k.load(D.parent/f'roller-k{rev}'/'review'/'views.json')
    assert v['model']['sha256']==SOURCES[rev]
    return v,k.crop(k.native(v['model']),BODIES),{n:v['metrics'][str(n)] for n in BODIES}


def audit(r):
    seats = k.load(SEATS)
    assert seats['status']=='complete'
    check_seats(seats)
    assert r['seats']==k.ref(SEATS) and r['script']==k.ref(Path(__file__))
    assert set(r['models'])=={'32','36'}
    for rev in SOURCES:
        v,_,p = inputs(rev)
        results = r['models'][str(rev)]
        assert results['restored'] and results['model']==v['model'] and r['runtime']==v['runtime']
        for row, (a,b,dz,expected) in zip(results['rows'], plan(), strict=True):
            assert row['case']==[a,b,dz]
            m = row['metrics']
            hit = not row['empty_native_topology']
            assert hit==(m['triangle_count']>0)==(m['vertex_count']>0)==(row['native_topology_counts']['faces']>0)
            assert hit==expected,(rev,a,b,dz,hit)
            if a==b:
                for key in ('bbox_min','bbox_max'):
                    assert max(abs(x-y) for x,y in zip(m[key],p[a][key],strict=True))<.01
        print('K'+str(rev), 'hub and spacer clearance at -0.13 verified')


def run():
    assert not OUT.exists()
    r = dict(script=k.ref(Path(__file__)),seats=k.ref(SEATS),runtime=k.runtime_receipt(),models={},status='started')
    try:
        with k.NativeCadClient(timeout_seconds=160) as c:
            for rev in SOURCES:
                v,src,p = inputs(rev)
                assert r['runtime']==v['runtime']
                part = r['models'][str(rev)] = dict(model=v['model'],rows=[],restored=False)
                d = copy.deepcopy(src)
                tests = {}
                for j,(a,b,dz,_) in enumerate(plan()):
                    i = k.probe(d,j,a,b)
                    move = d['body_features'][-2]
                    assert move['body_ids']==[a] and move['result_body_ids']==[i] and move['copy']
                    move['translation']['z'] = dz
                    tests[i] = [a,b,dz]
                scene,m = k.replay(c,d,p)
                assert set(m)==BODIES|set(tests)
                for i,case in tests.items():
                    part['rows'].append(dict(case=case,metrics=m[i],**k.topology_receipt(scene[i],i)))
                assert set(k.replay(c,src,p)[1])==BODIES
                part['restored'] = True
        audit(r)
        r['status']='complete'
    except BaseException as e:
        r.update(status='failed',error=repr(e)[:350])
        raise
    finally:
        k.save(OUT,r)


if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in ([],['--record'])
    if sys.argv[1:]:
        run()
    else:
        r = k.load(OUT)
        assert r['status']=='complete'
        audit(r)
