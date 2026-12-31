"""Audit the unpowered six-screw study, including geometry lineage and failure controls."""
from assembly20 import *
from paths20 import check as inspect_paths
from plate20 import items
from check11 import check_print_set, references, topology, candidates
from collections import Counter
from copy import deepcopy
from zipfile import ZipFile

def data(k):return load(D/(k+'.json'))
SPEC={
'access':['e3bd76582957f7f2f2ca51e02abb972e3f5d30f2447ceb3ad6cd4e8b0c61104d','81d142212745eacac51ea8bfbba26c5d49896664a1dad468c30532c8d1c4da0b'],
'travel':['bfcae11f65f33450da6bc2ce73c25a318292e1e56352c50dc2036c25e01f11bc'],
'joint':['21fb55d4055bdc8fd8a9e8142d09af9869ffabec4034a590f6554dcf9b7b3255'],
'sample':['44e95ba1555b545bb80fa6b4fe50624f03f6e0003960b4917008cac44f958604'],
'drop':['3403df00290a8b4bf3283c26a9927ed3df82aa54eec9ec6c0dea0ba8e61158ae'],
'unit':['c983667bf6ff03c81fc24feddec12bd18d3d849cb5dc3b29195aff884e1f1ddb'],
'release':['1bed3cd845072d5a9a3fb7c5cdc33aa07846a25ca4fc63e467613a8079c8c8d0'],
'neighbours':['8e6a2063032d0dcc7d3c97687e95862666dce069fc98c06f531ae619cad7094a'],
'seat':['b0c110ce2bef09a1d322b8a7742b3403c6530b1cef61da1dbe2fded39899b005'],
}

def groups(k,r):
    assert r['status']=='completed' and not r['findings'] and 'error'not in r and r['runtime']==BASE['runtime']
    if k=='release':
        expected=selected()|dict(tool=items()['tool']['free_step'])
        assert r['pitch']['files']=={name:items()[name]['stl'] for name in ('nut','receiver')}
        assert r['pitch']['pitch']==3.2 and r['pitch']['clocking_bound_mm']>.19 and r['pitch']['lower_radial_bound_mm']>.19
    else:
        expected=selected()|dict(old=BASE['files']['frame'],top=BASE['files']['cap'])|{key:v['step']for key,v in data('trial/build')['parts'].items()}
    assert r['model']==data('final/views')['model'] and r['files']==expected
    assert r['source']==ref(D/('release20.py' if k=='release' else 'proof20.py'))
    for g,digest in zip(r['groups'],SPEC[k],strict=True):
        assert g['source_metrics_preserved']
        rows=g['native_boolean_ledger']
        seq=[(v['label'],v['operation'],g['expect_empty'][v['label']])for v in rows]
        assert sha(json.dumps(seq).encode())==digest
        assert len(rows)==len(g['expect_empty'])
        for v in g['imports']:
            key=v['role']
            assert v['file']['sha256']==v['payload_sha256']
            if key in r['files']:assert v['file']==r['files'][key]
            else:assert r['surroundings'][key]==v['payload_sha256']
        for i,row in enumerate(rows):
            assert row['id']==i and (i not in g['controls'])==(seq[i][-1] or (k=='unit' and row['label'] in ('parking 0.61','parking right 0.61')))
            assert row['source_body_id']!=row['scratch_body_id']!=row['tool_body_id']
            topology(row,row['scratch_body_id'],seq[i][-1],row['result_metrics'])

def verify_installed(r,src):
    assert r['model']==src['model'] and r['runtime']==src['runtime']
    assert r['source']==ref(D/'final/views.json') and r['source_metrics_preserved'] is True
    assert (r['features'],r['views'])==(51,29)
    labels={str(i):f'{side}/{k}' for side in ('left','right') for k,i in src[side].items()}
    assert r['included']==labels|{'31':'frame'}
    ids=sorted(map(int,r['included']))
    bounds={int(i):v for i,v in src['poses'].items()}
    assert set(bounds)==set(range(1,52)) and len(ids)==49
    assert r['self_controls']==len(bounds)==51
    assert set(bounds)-set(ids)=={34,35}
    assert len(r['trial'])==19 and r['trial']==sorted(native(src['model'])['views'][2]['visible_body_ids'])
    width=max(bounds[i]['bbox_max'][1]for i in ids)-min(bounds[i]['bbox_min'][1]for i in ids)
    assert r['width_mm']==round(width,4)==296.6 and r['padding_mm']==.501
    pairs=candidates(ids,bounds,.501)
    crop=candidates(r['trial'],bounds,.501)
    assert r['all_pairs']==math.comb(len(ids),2) and r['excluded_by_bounds']==r['all_pairs']-len(pairs)
    assert len(pairs)==r['candidates']==158 and len(crop)==r['trial_candidates']==49
    assert len(crop-pairs)==r['trial_extra']==21
    jobs=[(i,i) for i in sorted(bounds)]+sorted(pairs|crop)
    assert len(r['operations'])==len(jobs)
    assert r['nonempty']==[[1,3],[2,4]]
    for j,(row,(a,b)) in enumerate(zip(r['operations'],jobs,strict=True)):
        assert (row['body_a'],row['body_b'],row['scratch'],row['block'])==(a,b,52+j%51,j//51*51)
        topology(row,row['scratch'],a!=b and [a,b] not in r['nonempty'],row['metrics'])
        if a==b:
            assert all(math.dist(row['metrics'][k],bounds[a][k])<.01 for k in ('bbox_min','bbox_max'))
    warnings=r['summary_warnings']
    assert all(w['code']=='holes_overlap' and w['confirmed'] is False for w in warnings)
    assert Counter(w['body_id'] for w in warnings)=={3:1,4:1,17:5,18:5,31:12,34:6,32:6,33:6}

ORDER={'fit':['journal','test-base','donor-servo-adapter','test-lid'],
       'lock':['key','tool','nut','receiver'],'02-TPU-gyroid':['cushion','liner'],
       '03-6907-spacer-center':['inner','wheel-center'],'pin':['key'],'holder':['lid','frame-coupon']}

def plates():
    jobs={}
    old=load(K14/'plates/verified.json')
    for name,order in ORDER.items():
        j=old['plates'][name] if name in old['plates'] else data(name+'/verified')['job']
        assert [p['name']for p in j['paths']['order']]==order
        for row in j['paths']['order']:
            st=items()[row['name']]
            assert row['stl']==st['stl'] and st['pose']==row['pose'] and row['max_source_error_mm']<.0001
        with ZipFile(ROOT/j['files'][1]['path'])as z:
            assert sha(z.read('Metadata/plate_1.gcode'))==j['gcode_sha256']
        assert not load(ROOT/j['files'][2]['path'])['sliced_plates'][0]['warning_message']
        assert j['changes']==0 and len(j['filaments'])==1
        assert j['filaments'][0]['support_g']==j['filaments'][0]['prime_tower_g']==0
        if name in ('fit','holder','lock','pin'):assert j['settings']==load(K19/'holder/verified.json')['job']['settings']
        jobs[name]=j
    assert len(jobs['lock']['paths']['order'][0]['split']['leg_paths'])==16
    assert len(jobs['pin']['paths']['order'][0]['split']['leg_paths'])==16
    assert len(jobs['holder']['paths']['order'])==2
    assert jobs['holder']['paths']['order'][0]['layers']==155
    return jobs

def register():
    v=load(K19/'register.json')
    del v['upper_only'],v['interface']
    jobs=plates()
    v.update(scope='K20 disconnected single drive, no wheel rim, legacy tray excluded. Use the two K20 holder parts together.',
             model=data('final/views')['model'],source=ref(K19/'register.json'),plate=ref(D/'holder/verified.json'),
             samples=data('trial/build')['parts'],shop_supplies='Measure hard case packing and wall shims. Nominal side 0.2, top 0.3 mm.',
             checks=[ref(D/(k+'.json')) for k in ['installed',*SPEC,'paths']]+[ref(K14/'tpu-paths.json'),ref(K11/'mating.json')],
             job_evidence=[ref(D/k/'verified.json') for k in ('fit','lock','pin','holder')]+[ref(K14/'plates/verified.json')],
             jobs={k:{name:j[name]for name in ('files','grams','seconds','estimated_USD')}|dict(order=ORDER[k])for k,j in jobs.items()},
             totals={name:sum(j[name] for j in jobs.values()) for name in ('seconds','grams','estimated_USD')},
             registration_mm=dict(key=[7,12,H],key_center=[34.5,104],top_bevel=BEVEL,primary_width=7.3,opposite_width=8,
                                  slot_length=12.3,depth=3.6,final_slide=0,optional_offset_at_12_mm_lift=4))
    v['vehicle_only']['frame']=selected()['frame']
    for k,name in [('cap','lid'),('frame-coupon','frame-coupon')]:
        a=stock()[name]
        v['installed'][k].update(installed=a['step'],free_step=a['step'],stl=a['stl'],pose=a['pose'])
    supplied={name:job for job,order in ORDER.items() for name in order}
    assert len(supplied)==14 and sum(map(len,ORDER.values()))==15
    assert supplied['key']=='pin' and ORDER['lock'][0]=='key'
    v['bench_pin']=dict(quantity=1,supply='lock',stl=items()['key']['stl'],use='Trial insertion and release, reserve a fresh pin for installation.')
    v['job_evidence'].append(ref(D/'pin20.py'))
    for name,a in (v['installed']|v['bench_tool']).items():
        a['supply']=supplied['lid' if name=='cap' else name]
    assert all(a['installed']==selected()[a['role']] for a in v['installed'].values())
    assert v['totals']['seconds']==42486
    return v

def run():
    assert __debug__
    assert {k for k,v in selected().items() if BASE['files'][k]!=v}=={'cap','frame','frame-coupon'}
    src=data('final/views')
    assert src['files']==selected() and src['runtime']==BASE['runtime'] and src['prior']==BASE['model']
    assert src['views']==BASE['views'] and len(src['views'])==29
    for k in ('left','right','singles'):assert src[k]==roles(k)
    doc=native(src['model'])
    expected=updated()
    for k in ('views','body_features','document','assembly','body_appearances'):assert doc[k]==expected[k]
    reopen=data('final/reopen')
    assert reopen['views_match'] and reopen['unchanged'] and reopen['reopen']['error_count']==0
    assert reopen['model']==src['model'] and reopen['reopen']['named_views']==29 and reopen['reopen']['feature_count']==51
    for build in ('joint','trial'):
        r=data(build+'/build')
        assert r['status']=='replayed' and r['runtime']==BASE['runtime']
        assert len(native(r['model'])['document']['history']['features'])==r['features']
    for part in (stock()|data('trial/build')['parts']).values():
        m=part['mesh']
        assert m['connected_components']==1 and m['nonmanifold_edge_count']==m['boundary_edge_count']==0
    verify_installed(data('installed'),src)
    for k in SPEC:groups(k,data(k))
    assert data('paths')==inspect_paths()
    assert data('detail/views')['files']==selected() and data('detail/reopen')['reopen']['error_count']==0
    assert data('detail/reopen')['model']==data('detail/views')['model']
    assert data('detail/reopen')['views_match'] and data('detail/reopen')['unchanged']
    assert data('detail/views')['samples']=={key:v['step']for key,v in data('trial/build')['parts'].items()}
    saved = data('register')
    assert saved == register()
    check_print_set(D, saved['jobs'], expected_jobs=6, min_rows=30)
    m=data('middle/views')
    assert m['parent']==src['model'] and m['runtime']==src['runtime'] and m['original_metrics_preserved']
    assert m['sources']=={k:selected()[k] for k in ('frame','servo','cap')}
    mr=data('middle/reopen')
    assert mr['unchanged'] and mr['views_match'] and mr['reopen']['error_count']==0 and mr['model']==m['model']
    for name,vol,lo,hi in [('bank',45990.,[-19.7,-25,54],[19,25,80]),('C1_reservation',617.4,[19,-21,54],[19.7,21,75])]:
        v=m['gauges'][name]
        assert v['audited_overlap_mm3']==vol and v['intersection']['triangle_count']>0
        assert all(math.dist(v['intersection'][k],p)<.001 for k,p in [('bbox_min',lo),('bbox_max',hi)])
    for k in ('servo','donor'):assert load(K11/'mating.json')['files'][k]==selected()[k]
    assert load(K10.parent/'roller-k10-review/spline/views.json')['inputs']==[selected()['donor'],selected()['servo']]
    for k in ('left','right'):
        hit,=[v for v in data('neighbours')['groups'][0]['native_boolean_ledger'] if v['label']=='tray '+k]
        assert [hit['result_metrics'][key][2]for key in ('bbox_min','bbox_max')]==[150,154]
    checked=set()
    for path in D.rglob('*.json'):
        for v in references(load(path)):
            assert ref(ROOT/v['path'])['sha256']==v['sha256'] and (ROOT/v['path']).stat().st_size==v['bytes']
            checked.add(v['path'])
    for k in SPEC:
        r=deepcopy(data(k))
        r['groups'][0]['native_boolean_ledger'].pop()
        try:groups(k,r)
        except AssertionError:pass
        else:raise AssertionError('accepted missing probe '+k)
    n=sum(len(g['native_boolean_ledger']) for k in SPEC for g in data(k)['groups'])
    print(len(checked),'source and artifact files. 51 controls and 179 pairs.',n,'fit checks.',len(SPEC),'rejection tests.')
if __name__=='__main__':
    if sys.argv[1:]==['--register']:
        assert not (D/'register.json').exists()
        save(D/'register.json',register())
    run()
