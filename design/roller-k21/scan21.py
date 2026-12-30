"""Native Common of K21, loading feature subsets inside the RPC size limit."""
from assembly21 import *
from scan20 import candidates,topology_receipt
def probe(doc,i,a,b):
    h=doc['document']['history']
    def act(kind,key,**args):
        n=len(h['features'])+1
        h['features'].append(dict(id=n,name=key,kind=kind,suppressed=False,status=dict(state='ok')))
        h['rollback_index']=n
        doc['body_features'].append(dict(type=kind,feature_id=n,name=key,**args))
    j=100+i
    act('move_copy','Gauge'+str(i),body_ids=[a],rotation=[0.,0.,0.,1.],pivot=dict(x=0.,y=0.,z=123.),
        translation=dict(x=0.,y=0.,z=0.),copy=True,result_body_ids=[j])
    act('combine','Common'+str(i),target_body_id=j,tool_body_ids=[b],operation='intersect',keep_tools=True)
    return j
def crop(full,take):
    d=copy.deepcopy(full)
    h=d['document']['history']
    f=d['body_features']
    assert all(x.get('body_id',x.get('result_body_ids',[0])[0])==x['feature_id'] for x in f)
    d['body_features']=[x for x in f if x['feature_id']in take]
    h['features']=[x for x in h['features']if x['id']in take]
    for i,(f,z)in enumerate(zip(d['body_features'],h['features'],strict=True),1):
        f['feature_id']=z['id']=i
    h['rollback_index']=len(h['features'])
    d['views']=[]
    d['visibility']['hidden_body_ids']=[]
    d['body_appearances']=[x for x in d['body_appearances']if x['body_id']in take]
    a=d['assembly']['component_structure']
    for k in ('definitions','occurrences'):a[k]=[x for x in a[k]if x['id']in take]
    return d
def run():
    r=load(D/'review/views.json')
    doc=native(r['model'])
    p={int(i):v for i,v in r['poses'].items()}
    assert r['runtime']==runtime_receipt() and r['files']==selected21()
    assert len(p)==len(doc['body_features'])==len(doc['assembly']['component_structure']['occurrences'])==69
    full=r['docked']
    trial=doc['views'][2]['visible_body_ids']
    candidates1=candidates(full,p,.501)
    candidates2=candidates(trial,p,.501)
    extra={(31,i)for i in (53,54,55,60,61)}
    todo={(i,i)for i in p}|candidates1|candidates2|extra
    rr=dict(script=ref(Path(__file__)),model=r['model'],runtime=r['runtime'],source=ref(D/'review/views.json'),
            padding_mm=.501,all_docked_pairs=math.comb(len(full),2),docked_candidates=len(candidates1),
            trial_candidates=len(candidates2),width_mm=round(max(p[i]['bbox_max'][1]for i in full)-min(p[i]['bbox_min'][1] for i in full),4),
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
            for take in (set(p)-{17,18},set(range(1,52))):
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
