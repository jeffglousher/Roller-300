"""K22 lower assembly. Reuse only unchanged K21 drive pairs. Recheck every close pair involving lower parts."""
from carrier22 import *
from scan21 import candidates,topology_receipt,crop,probe
def jobs(r):
    p={int(i):v for i,v in r['poses'].items()}
    dock=candidates(r['docked'],p,.501)
    bench=candidates(r['bench'],p,.501)
    inherited=load(K21/'scan.json')
    assert inherited['source_preserved'] and inherited['status']=='completed' and inherited['model']==K['model']
    assert all(p[i]==K['poses'][str(i)]for i in range(1,52))
    pairs={(v['a'],v['b'])for v in inherited['operations']}
    assert {(a,b)for a,b in dock|bench if b<=51}<=pairs
    new={(a,b)for a,b in dock|bench if b>51}|{(31,r['added'][k])for k in ('pack','boot','band-96','band-54')}
    ids={i for pair in new for i in pair}
    assert set(r['added'].values())<=ids
    return new|{(i,i)for i in ids},ids,dock,bench
def run():
    r=load(D/'review/views.json')
    doc=native(r['model'])
    p={int(i):v for i,v in r['poses'].items()}
    assert r['runtime']==runtime_receipt() and r['files']==files()
    assert doc['body_features'][:51]==native(K['model'])['body_features'][:51]
    assert len(p)==len(doc['body_features'])==len(doc['assembly']['component_structure']['occurrences'])==67
    full=r['docked']
    todo,subset,dock,bench=jobs(r)
    rr=dict(script=ref(Path(__file__)),model=r['model'],runtime=r['runtime'],source=ref(D/'review/views.json'),
            inherited=ref(K21/'scan.json'),helper=ref(K21/'scan21.py'),padding_mm=.501,docked_candidates=len(dock),
            bench_candidates=len(bench),width_mm=round(max(p[i]['bbox_max'][1]for i in full)-min(p[i]['bbox_min'][1] for i in full),4),
            tests=len(todo),operations=[],flags=[],blocks=[],status='started')
    def load_doc(c,d,ids):
        out=c.call('cad_load_project_model',dict(model_json=json.dumps(d,separators=(',',':'))))
        assert not out['scene']['errors'] and len(out['document']['features'])==len(d['body_features'])
        scene={v['id']:v for v in out['scene']['bodies']}
        state=json.loads(c.call('cad_project_model',{})['value'])
        assert state['body_features']==d['body_features'] and state['document']['history']==d['document']['history']
        comp=c.call('cad_compare_solids',{})
        assert not comp['error_count']
        m={v['id']:v for v in comp['bodies']}
        assert set(scene)==set(m) and set(m)>=ids
        for i in ids:
            assert all(m[i][k]==v for k,v in p[i].items()if k not in ('name',)),(m[i],p[i])
        return scene,m
    try:
        with NativeCadClient(timeout_seconds=240)as c:
            for take in (subset,):
                tests=sorted(t for t in todo if set(t)<=take)
                src=crop(doc,take)
                for j in range(0,len(tests),62):
                    d=copy.deepcopy(src)
                    chunk=tests[j:j+62]
                    q={probe(d,i,a,b):(a,b)for i,(a,b)in enumerate(chunk)}
                    print('block',len(q),len(todo),'remaining',flush=True)
                    scene,m=load_doc(c,d,take)
                    assert set(m)==take|set(q)
                    for i,(a,b)in q.items():
                        row=topology_receipt(scene[i],i)
                        empty=row['empty_native_topology']
                        assert (m[i]['triangle_count']==0)==(m[i]['vertex_count']==0)==empty
                        if a==b:
                            assert not empty and all(math.dist(m[i][v],p[a][v])<.01 for v in ['bbox_min','bbox_max'])
                        elif not empty:
                            print('hit',a,b,flush=True)
                            rr['flags'].append([a,b])
                        rr['operations'].append(dict(block=len(rr['blocks']),a=a,b=b,metrics=m[i],**row))
                    rr['blocks'].append(dict(sources=sorted(take),metrics_match=True,tests=len(chunk)))
                    todo.difference_update(chunk)
                assert set(load_doc(c,src,take)[1])==take
        assert not todo and rr['tests']==len(rr['operations'])
        read(r['model'])
        rr['source_preserved']=True
        rr['status']='completed'
    except BaseException as e:
        rr['error']=repr(e)[:700]
        raise
    finally:
        save(D/'scan.json',rr)
if __name__=='__main__':
    assert __debug__ and not (D/'scan.json').exists()
    run()
