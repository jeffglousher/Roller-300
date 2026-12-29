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
