"""Replay both drives. Screen every pair, then intersect each close pair independently."""
from review24 import *
from scan21 import probe, crop, topology_receipt

def replay(c,d,p):
    out=c.call('cad_load_project_model',dict(model_json=json.dumps(d,separators=(',',':'))))
    assert not out['scene']['errors'] and len(out['document']['features'])==len(d['body_features'])
    state=json.loads(c.call('cad_project_model',{})['value'])
    assert state['body_features']==d['body_features'] and state['document']['history']==d['document']['history']
    scene={v['id']:v for v in out['scene']['bodies']}
    comp=c.call('cad_compare_solids',{})
    assert not comp['error_count']
    m={v['id']:v for v in comp['bodies']}
    assert set(scene)==set(m) and set(m)>=set(p)
    for i,v in p.items():
        assert all(m[i][k]==x for k,x in v.items() if k!='name'),i
    return scene,m

def run():
    r=load(F/'views.json')
    doc=native(r['model'])
    model_check(doc,native(old['model']))
    assert r['runtime']==runtime_receipt()
    p={int(k):v for k,v in r['poses'].items()}
    a={i:p[i] for i in active}
    pairs=candidates(active,p,.501)
    todo=sorted(pairs|{(i,i) for i in a})
    width=max(v['bbox_max'][1]for v in a.values())-min(v['bbox_min'][1]for v in a.values())
    result=dict(script=ref(Path(__file__)),helper=ref(K21/'scan21.py'),model=r['model'],runtime=r['runtime'],
                views=ref(F/'views.json'),active=active,all_pairs=math.comb(len(a),2),padding_mm=.501,
                candidates=len(pairs),controls=len(a),width_mm=round(width,4),rows=[],flags=[],status='started')
    path=D/'scan.json'
    assert not path.exists()
    try:
        with NativeCadClient(timeout_seconds=240)as c:
            src=crop(doc,set(a))
            assert len(src['body_features'])==len(a)
            for start in range(0,len(todo),48):
                tests=todo[start:start+48]
                d=copy.deepcopy(src)
                q={probe(d,i,x,y):(x,y)for i,(x,y)in enumerate(tests)}
                print('Checking',start,len(tests),flush=True)
                scene,m=replay(c,d,a)
                assert set(m)==set(a)|set(q)
                for i,(x,y)in q.items():
                    row=topology_receipt(scene[i],i)
                    empty=row['empty_native_topology']
                    assert (m[i]['triangle_count']==0)==(m[i]['vertex_count']==0)==empty
                    if x==y:
                        assert not empty and all(math.dist(m[i][v],p[x][v])<.01 for v in ['bbox_min','bbox_max'])
                    elif not empty:
                        result['flags'].append([x,y])
                    result['rows'].append(dict(block=start//48,pair=[x,y],metrics=m[i],**row))
            assert set(replay(c,doc,p)[1])==set(p)
        read(old['model'])
        read(r['model'])
        result.update(source_preserved=True,status='completed')
        print(result['all_pairs'],len(pairs),len(todo),result['flags'],result['width_mm'])
    except BaseException as exc:
        result['error']=repr(exc)[:500]
        raise
    finally:save(path,result)
if __name__=='__main__':
    assert __debug__
    run()
