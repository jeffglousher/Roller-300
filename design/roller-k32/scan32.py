"""Delta scan against K31 with native boolean controls in fresh, disposable copies."""
from review32 import *

CHANGED={61,62,*range(71,N+1)}


def pairs(p):
    contacts={ab for ab in k.candidates(p,p,.501) if CHANGED.intersection(ab)}
    return sorted(contacts|{(i,i)for i in TAKE})


def run():
    v=k.load(F/'views.json')
    assert __debug__ and v['files']==stock()
    p={int(i):t for i,t in v['metrics'].items()}
    assert set(p)==TAKE
    out=F/'scan.json'
    assert not out.exists()
    plan=pairs(p)
    r=dict(script=k.ref(Path(__file__)),runtime=k.runtime_receipt(),model=v['model'],
           source=k.ref(F/'views.json'),pairs=math.comb(len(p),2)-math.comb(len(p)-len(CHANGED),2),
           controls=len(p),padding=.501,close=len(plan)-len(p),rows=[],hits=[],restored=False)
    try:
        with k.NativeCadClient(timeout_seconds=200)as c:
            base=k.crop(k.native(v['model']),TAKE)
            for start in range(0,len(plan),32):
                d=copy.deepcopy(base)
                tasks={k.probe(d,i,a,b):(a,b)for i,(a,b) in enumerate(plan[start:start+32])}
                scene,met=k.replay(c,d,p)
                assert set(met)==TAKE|set(tasks)
                for i,(a,b) in tasks.items():
                    info=k.topology_receipt(scene[i],i)
                    hit=not info['empty_native_topology']
                    assert (met[i]['triangle_count']>0)==(met[i]['vertex_count']>0)==hit
                    if a==b:
                        assert hit and all(math.dist(p[a][key],met[i][key])<.01 for key in ('bbox_min','bbox_max'))
                    elif hit:
                        r['hits'].append([a,b])
                    r['rows'].append(dict(pair=[a,b],block=start//32,result_metrics=met[i],**info))
                print(len(r['rows']),r['hits'],flush=True)
            assert set(k.replay(c,base,p)[1])==TAKE
        k.read(v['model'])
        assert len(r['rows'])==len(plan)
        r['restored']=True
    except BaseException as e:
        r['error']=repr(e)[:300]
        raise
    finally:
        k.save(out,r)


if __name__=='__main__':
    run()
