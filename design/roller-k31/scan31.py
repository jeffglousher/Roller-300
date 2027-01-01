"""Exact K31 native scan with only rotating rim sets delegated to the K23 envelope."""
import copy
from review31 import *


def run():
    v=k.load(F/'views.json')
    assert v['files']==get_stock()|{n:k.ref(F/(n+'.step'))for n in ('hub','board')}
    doc=k.native(v['model'])
    p={int(i):r for i,r in v['metrics'].items()}
    assert set(p)==set(WHOLE)-WHEELS
    pairs=k.candidates(p,p,.501)
    todo=sorted(pairs|{(i,i)for i in p})
    out=F/'scan.json'
    assert not out.exists()
    r=dict(script=k.ref(Path(__file__)),runtime=k.runtime_receipt(),model=v['model'],views=k.ref(F/'views.json'),
           controls=len(p),pairs=math.comb(len(p),2),padding_mm=.501,close=len(pairs),rows=[],flags=[],restored=False)
    try:
        with k.NativeCadClient(timeout_seconds=220) as c:
            src=k.crop(doc,set(p))
            for start in range(0,len(todo),40):
                stage=copy.deepcopy(src)
                probes={k.probe(stage,j,x,y):(x,y) for j,(x,y) in enumerate(todo[start:start+40])}
                scene,met=k.replay(c,stage,p)
                assert set(met)==set(p)|set(probes)
                for i,(x,y) in probes.items():
                    rec=k.topology_receipt(scene[i],i)
                    hit=not rec['empty_native_topology']
                    assert (met[i]['triangle_count']>0)==(met[i]['vertex_count']>0)==hit
                    if x==y:
                        assert hit and all(math.dist(met[i][key],p[x][key])<.01 for key in ('bbox_min','bbox_max'))
                    elif hit:
                        r['flags'].append([x,y])
                    r['rows'].append(dict(block=start//40,pair=[x,y],hit=hit,metrics=met[i],
                                     topology=rec['full_topology_sha256'],**rec['native_topology_counts']))
                print(len(r['rows']),len(todo),r['flags'],flush=True)
            assert set(k.replay(c,src,p)[1])==set(p)
        k.read(v['model'])
        assert len(r['rows'])==len(todo)
        r['restored']=True
    except BaseException as e:
        r['error']=repr(e)[:320]
        raise
    finally:
        k.save(out,r)


if __name__=='__main__':
    run()
