"""In-memory native replay of K15 plus a scratch copy and Common for each query."""
from selected15 import *
sys.path.insert(0,str(K10.parent/'roller-k10-review'))
from scan import candidates
HERE=D

def inspect_model(c,path,r):
    d=replay(c,path)
    comp=d['assembly']['component_structure']
    labels={v:k for k,v in r['singles'].items()}
    for side in ('left','right'):
        labels.update({v:side+'/'+k for k,v in r[side].items()})
    ids=d['views'][0]['visible_body_ids']
    assert d['views'][0]['name']=='01 Integrated Roller' and len(set(ids))==len(ids)==51
    assert set(labels)-set(ids)=={r['singles']['frame-coupon'],r['singles']['wheel-center']}
    assert {v['id']:v['body_ids']for v in comp['definitions']}=={k:[k]for k in labels}
    assert len(comp['occurrences'])==53 and {o['id']for o in comp['occurrences']}==set(labels)
    for o in comp['occurrences']:
        assert o['id']==o['component_id'] and o['parent_occurrence_id'] is None
        assert o['local_pose']==dict(translation=[0,0,0],rotation=[0,0,0,1])
    summary=c.call('cad_interface',dict(action='summary'))
    assert summary['scene_errors']==0
    return dict(included={str(i):labels[i] for i in ids},features=r['features'],views=len(d['views']),
        summary_warnings=[{k:w[k] for k in ('body_id','code','confirmed','message')}for w in summary['warnings']])
from check_wheel_mount_common import topology_receipt
import math, json, sys, copy, time

def append_test(d, i, a, b):
    scratch=54+i
    hist=d['document']['history']
    def add(kind,name,**args):
        n=len(hist['features'])+1
        hist['features'].append(dict(id=n,name=name,kind=kind,suppressed=False,status=dict(state='ok')))
        hist['rollback_index']=n
        d['body_features'].append(dict(type=kind,feature_id=n,name=name,**args))
    add('move_copy',f'ProbeCopy{i}',body_ids=[a],rotation=[0.,0.,0.,1.],pivot=dict(x=0.,y=0.,z=123.),
        translation=dict(x=0.,y=0.,z=0.),copy=True,result_body_ids=[scratch])
    add('combine',f'ProbeCommon{i}',target_body_id=scratch,tool_body_ids=[b],operation='intersect',keep_tools=True)
    return scratch

def run():
    r=load(D/'review/views.json')
    model=ROOT/r['model']['path']
    assert ref(model)==r['model'] and runtime_receipt()==r['runtime']
    report=dict(model=r['model'],runtime=r['runtime'],source=ref(D/'review/views.json'),
                code=[ref(Path(__file__)),ref(K10.parent/'roller-k10-review/scan.py')],operations=[],
                scope='Installed pose. Sampled native bounding boxes with 0.501 mm padding, then Boolean intersection. No distance or motion claims.')
    t=time.monotonic()
    with NativeCadClient(timeout_seconds=240)as c:
        report.update(inspect_model(c,model,r))
        ids=sorted(map(int,report['included']))
        crop=sorted(replay(c,model)['views'][2]['visible_body_ids'])
        assert len(crop)==20 and 36 in crop and 37 in crop and 31 not in crop
        report.update(trial=crop)
        def metrics():
            resp=c.call('cad_compare_solids',{})
            assert resp['error_count']==0 and len(resp['bodies'])==len({b['id']for b in resp['bodies']})
            return {v['id']:v for v in resp['bodies']}
        before=metrics()
        assert set(before)==set(range(1,54))==set(map(int,r['poses']))
        for i,v in before.items():
            assert v['triangle_count']>0
            for k in ['bbox_min','bbox_max']:assert math.dist(v[k],r['poses'][str(i)][k])<1e-4
        orig=json.loads(c.call('cad_project_model',{})['value'])
        assert len(orig['document']['history']['features'])==len(orig['body_features'])==53
        expected=candidates(ids,before,.501)
        trial=candidates(crop,before,.501)
        report.update(trial_candidates=len(trial),trial_extra=len(trial-expected))
        report.update(all_pairs=math.comb(len(ids),2),padding_mm=.501,candidates=len(expected),
             excluded_by_bounds=math.comb(len(ids),2)-len(expected),self_controls=len(before),
             width_mm=round(max(before[i]['bbox_max'][1]for i in ids)-min(before[i]['bbox_min'][1]for i in ids),4))
        jobs=[(i,i)for i in sorted(before)]+sorted(expected|trial)
        flags=[]
        size=53
        for start in range(0,len(jobs),size):
            chunk=jobs[start:start+size]
            d=copy.deepcopy(orig)
            group={append_test(d,i,a,b):(a,b) for i,(a,b) in enumerate(chunk)}
            print('Native block',start,len(chunk),round(time.monotonic()-t,1),flush=True)
            resp=c.call('cad_load_project_model',dict(model_json=json.dumps(d,separators=(',',':'))))
            assert not resp['scene']['errors'] and len(resp['document']['features'])==53+len(chunk)*2
            scene={v['id']:v for v in resp['scene']['bodies']}
            m=metrics()
            assert len(scene)==len(resp['scene']['bodies']) and set(m)==set(scene)==set(before)|set(group)
            assert all(m[i]==v for i,v in before.items())
            current=json.loads(c.call('cad_project_model',{})['value'])
            assert current['views']==orig['views'] and current['document']['history']==d['document']['history']
            assert current['body_features']==d['body_features']
            for k,(a,b) in group.items():
                row=topology_receipt(scene[k],k)
                empty=row['empty_native_topology']
                assert (m[k]['triangle_count']==0)==(m[k]['vertex_count']==0)==empty
                if a==b:
                    assert not empty and all(math.dist(m[k][v],before[a][v])<.01 for v in ['bbox_min','bbox_max'])
                elif not empty:
                    flags.append([a,b])
                    print('Nonempty',a,b,flush=True)
                report['operations'].append(dict(block=start,body_a=a,body_b=b,scratch=k,metrics=m[k],**row))
            del scene,resp,current
        replay(c,model)
        assert metrics()==before
        report.update(nonempty=flags,source_metrics_preserved=True)
    assert ref(model)==r['model']
    return report

if __name__=='__main__':
    assert __debug__
    path=HERE/'installed.json'
    if sys.argv[1:]==['--record']:
        assert not path.exists()
        result=run()
        print(result["nonempty"], result["candidates"], result["trial_candidates"],result["trial_extra"])
        with path.open('x',encoding='utf8')as f:json.dump(result,f,indent=1);f.write('\n')
    else:assert run()==load(path)
