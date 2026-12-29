"""Screen K10 installed bodies with native Boolean Common. No distance witnesses."""
from scan import HERE, ROOT, D, load, ref, replay, runtime_receipt, candidates, NativeCadClient
from base10 import Audit
import math, json, sys, time

def inspect_model(c,path,r):
    d=replay(c,path)
    comp=d['assembly']['component_structure']
    labels={v:k for k,v in r['singles'].items()}
    for side in ('left','right'):
        labels.update({v:side+'/'+k for k,v in r[side].items()})
    ids=d['views'][0]['visible_body_ids']
    assert d['views'][0]['name']=='01 Integrated Roller' and len(set(ids))==len(ids)==53
    assert set(labels)-set(ids)=={r['singles']['frame-coupon'],r['singles']['wheel-center']}
    assert {v['id']:v['body_ids']for v in comp['definitions']}=={k:[k]for k in labels}
    assert len(comp['occurrences'])==55 and {o['id']for o in comp['occurrences']}==set(labels)
    for o in comp['occurrences']:
        assert o['id']==o['component_id'] and o['parent_occurrence_id'] is None
        assert o['local_pose']==dict(translation=[0,0,0],rotation=[0,0,0,1])
    summary=c.call('cad_interface',dict(action='summary'))
    assert summary['scene_errors']==0
    return dict(included={str(i):labels[i] for i in ids},features=r['features'],views=len(d['views']),
        summary_warnings=[{k:w[k] for k in ('body_id','code','confirmed','message')}for w in summary['warnings']])

def examine():
    r=load(D/'review/views.json')
    path=ROOT/r['model']['path']
    assert runtime_receipt()==r['runtime'] and ref(path)==r['model']
    report=dict(model=ref(path),runtime=r['runtime'],source=ref(D/'review/views.json'),script=ref(HERE/'common.py'),
                native_boolean_ledger=[],scope='Native box screen with 0.501 mm padding, then Common. Installed pose only.')
    started=time.monotonic()
    with NativeCadClient(timeout_seconds=180)as c:
        report.update(inspect_model(c,path,r))
        ids=sorted(map(int,report['included']))
        q=Audit(c,report)
        before=q.metrics()
        assert len(before)==55 and set(before)==set(map(int,r['poses']))
        for i,b in before.items():
            assert b['triangle_count']>0
            for k in ('bbox_min','bbox_max'):assert math.dist(b[k],r['poses'][str(i)][k])<1e-4
        expect=candidates(ids,before,.501)
        report.update(bounds_padding_mm=.501,all_pairs=math.comb(len(ids),2),exact_candidates=len(expect),
            culled=math.comb(len(ids),2)-len(expect),
            width_mm=round(max(before[i]['bbox_max'][1]for i in ids)-min(before[i]['bbox_min'][1]for i in ids),4))
        checks=[(a,a,'control')for a in ids]+[(a,b,'pair')for a,b in sorted(expect)]
        checks.sort(key=lambda t:(t[:2] not in [(17,17),(54,54),(17,54),(1,3),(2,4),(1,1)],t[2]!='control',t[0],t[1]))
        hits=[]
        for j,(a,b,kind)in enumerate(checks):
            label=f'{kind} {a} {b}'
            if j%10==0 or j<7:print(j,label,round(time.monotonic()-started,1),flush=True)
            row=q.boolean(a,b,'intersect',label)
            m=row['result_metrics']
            if not row['empty_native_topology']:
                assert m['triangle_count']>0 and m['vertex_count']>0
                if kind=='pair':
                    hits.append([a,b])
                    print('Flag',a,b,flush=True)
            if kind=='control':
                assert not row['empty_native_topology']
                for k in ('bbox_min','bbox_max'):assert math.dist(m[k],before[a][k])<.01
        after=q.metrics()
        assert all(after[k]==v for k,v in before.items())
        ledger=report['native_boolean_ledger']
        assert len(ledger)==len(checks) and len(after)==len(before)+len(ledger)
        assert {w['scratch_body_id']for w in ledger}==set(after)-set(before)
        report.update(nonempty=sorted(hits),unchanged_source_metrics=True)
    assert ref(path)==r['model']
    print('Completed',report['exact_candidates'],'pairs',report['nonempty'],flush=True)
    return report

if __name__=='__main__':
    assert __debug__
    if sys.argv[1:]==['--record']:
        assert not (HERE/'common.json').exists()
        result=examine()
        with (HERE/'common.json').open('x',encoding='utf8')as f:json.dump(result,f,indent=1);f.write('\n')
    else:assert examine()==load(HERE/'common.json')
