"""Read the K10 saved assembly in a separate installed native process. No writes to CAD."""
from pathlib import Path
from itertools import combinations
import json,sys,math,hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'roller-k10'))
from base10 import NativeCadClient, ROOT, D, load, read, ref, replay, runtime_receipt

def compact(report):
    assert report['exact'] is True
    pairs={}
    for p in report['pairs']:
        a,b=p['body_a'],p['body_b']
        assert p['occurrence_a']==a and p['occurrence_b']==b and a!=b
        v=p['overlap_volume_mm3']
        assert math.isfinite(v) and v>=0 and p['interfering']==(v>1e-7)
        pair=tuple(sorted([a,b]))
        assert pair not in pairs
        pairs[pair]=v
    return pairs

def candidates(ids,bounds,pad):
    def gap(a,b):
        return [max(0,lo1-hi2,lo2-hi1) for lo1,hi1,lo2,hi2 in
                zip(a['bbox_min'],a['bbox_max'],b['bbox_min'],b['bbox_max'],strict=True)]
    return {(a,b)for a,b in combinations(sorted(ids),2) if math.hypot(*gap(bounds[a],bounds[b]))<=pad}

def scan():
    r=load(D/'review/views.json')
    model=ROOT/r['model']['path']
    assert runtime_receipt()==r['runtime'] and ref(model)==r['model']
    labels={v:k for k,v in r['singles'].items()}
    for side in ('left','right'):
        labels.update({v:side+'/'+k for k,v in r[side].items()})
    with NativeCadClient(timeout_seconds=115)as c:
        d=replay(c,model)
        comp=d['assembly']['component_structure']
        ids=d['views'][0]['visible_body_ids']
        assert d['views'][0]['name']=='01 Integrated Roller' and len(set(ids))==len(ids)==53
        assert set(labels)-set(ids)=={r['singles']['frame-coupon'],r['singles']['wheel-center']}
        assert {v['id']:v['body_ids']for v in comp['definitions']}=={k:[k]for k in labels}
        assert len(comp['occurrences'])==55
        for o in comp['occurrences']:
            assert o['id']==o['component_id'] and o['parent_occurrence_id'] is None
            assert o['local_pose']==dict(translation=[0,0,0],rotation=[0,0,0,1])
        def metrics():
            v=c.call('cad_compare_solids',{})
            assert v['error_count']==0 and len(v['bodies'])==55
            return {i['id']:i for i in v['bodies']}
        before=metrics()
        assert set(before)==set(labels) and all(b['triangle_count']>0 for b in before.values())
        for i,b in before.items():
            for k in ('bbox_min','bbox_max'):
                assert math.dist(b[k],r['poses'][str(i)][k])<1e-4
        def check(keys,threshold):
            return compact(c.call('assembly_interference_check',dict(occurrence_ids=keys,clearance_threshold_mm=threshold)))
        pad=0.501
        expect=candidates(ids,before,pad)
        print('Reopened. Candidates:', len(expect),flush=True)
        pairs={}
        keys=sorted(expect,key=lambda t:(t[0] not in (1,2,3,4),t[0] in (5,6,17,18,19,20,21,22),t))
        for j,(a,b) in enumerate(keys):
            if j%10==0:print(j,labels[a],labels[b],flush=True)
            sub=check([a,b],pad)
            assert set(sub)=={(a,b)}
            pairs.update(sub)
            if sub[a,b]>1e-7:print('Flag',labels[a],labels[b],sub[a,b],flush=True)
            if '--record' in sys.argv:
                with (HERE/'progress.tmp').open('a',encoding='utf-8')as f:f.write(json.dumps([a,b,sub[a,b]])+'\n')
        print('Native',len(pairs),'differences',sorted(set(pairs)^expect)[:8],flush=True)
        assert set(pairs)==expect
        overlaps=[(a,b,v)for (a,b),v in pairs.items()if v>1e-7]
        print('Overlap flags',[(labels[a],labels[b],v)for a,b,v in overlaps][:20],flush=True)
        assert before==metrics()
        summary=c.call('cad_interface',dict(action='summary'))
        print('Warnings',len(summary['warnings']),flush=True)
        assert summary['scene_errors']==0
        # Known equal or separated solids in scratch only. Reloaded model and named views stay untouched.
        c.call('cad_new_project',{})
        def cube(name,x):
            b=c.call('cad_interface',dict(action='execute',group='solid/primitives',operation='solid_box',
                                          arguments=dict(name=name,origin=[x,0,0],size=[10,10,10])))
            return b['body_ids'][0]
        u,v,w=cube('Reference',0),cube('Overlap',8),cube('Gap',18.25)
        ctrl=check([u,v,w],pad)
        print('Controls',ctrl,flush=True)
        assert len(ctrl)==2 and abs(ctrl[u,v]-200)<1e-6 and ctrl[v,w]==0
    assert ref(model)==r['model']
    return dict(model=r['model'],runtime=r['runtime'],view=d['views'][0]['name'],views=len(d['views']),
        geometry_source=ref(D/'review/views.json'),features=r['features'],bodies=len(before),
        included={str(i):labels[i]for i in ids},width_mm=round(max(before[i]['bbox_max'][1]for i in ids)-
        min(before[i]['bbox_min'][1]for i in ids),4),all_pairs=math.comb(len(ids),2),
        bounds_padding_mm=pad,exact_candidates=len(pairs),culled=math.comb(len(ids),2)-len(pairs),
        overlap_threshold_mm3=1e-7,flagged=overlaps,controls_mm3=[ctrl[u,v],ctrl[v,w]],
        pair_units=['body_a','body_b','overlap_mm3'],pairs=[[a,b,val]for (a,b),val in sorted(pairs.items())],
        summary_warnings=[dict(body_id=w['body_id'],code=w['code'],confirmed=w['confirmed'],message=w['message'])for w in summary['warnings']],
        source_unchanged=True,scope='Installed pose only. No distance, contact, motion, fastener fit, loading or physical release claim.')

if __name__=='__main__':
    assert __debug__
    result=scan()
    if sys.argv[1:]==['--record']:
        with (HERE/'nominal.json').open('x',encoding='utf-8')as f:json.dump(result,f,indent=1);f.write('\n')
    else:assert result==load(HERE/'nominal.json')
