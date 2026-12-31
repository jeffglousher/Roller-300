"""K14 retained proofs and trial packaging. No printer connection or CAD edits."""
import csv, copy, math, re, zipfile
from k14 import *
from assembly14 import updated, CHANGED
from collections import Counter
from check11 import check_print_set, topology, references, native, reject, candidates
from paths_retry import surrounding
from slice14 import JOBS

# Fixed group signature, step count and intended positive controls.
# The 0.61 mm pad contacts (38 and 39 in unit) are findings sought separately.
from check13 import SPEC as LEGACY
import proof14
SPEC={
    'gauges':LEGACY['gauges'], 'bearing':LEGACY['bearing'],
    'paths':[LEGACY['paths'][0],LEGACY['access'][0]],'removal':[LEGACY['access'][1]],
    'joints':[(17,'c969ad75529d55f2960563a599e1eb6542d4b55b039c13be9c3fb20c0b19042e',[0,1,2,3,5,6,7,9,10,11,13,16]),
              (14,'8c08b639bb11a7d2fffc9b50c361acbba24d65ece5959cbb5661ec8d436c35d4',[0,1,2,3,5,6,7,9,10,11,12]),
              (17,'fa3576c8df56c57d6c80abbf134bc9f439ad44a529a55c651f0fefe950e56ccf',[0,1,2,3,4,6,10,11,14,15])],
    'dock':[(14,'3ff4cb32e9812a123de1ce691dfd8dd85cc5a9f452b9acb26eb66b6cc9bc3e98',[0,1,2,3,4,12,13]),
            (13,'23a94f39ea169227b896a56ab535d12f9df92caefa347737b9475e47fce182ac',[0,1,2,3,7,8,12])]}
def data(k):return load(D/(k+'.json'))

def groups(name,r):
    assert r['status']=='completed' and not r['unexpected'] and 'error' not in r
    assert r['runtime']==BASE['runtime'] and r['base']==ref(D/'k14.py')
    assert r['files']==proof14.files()
    assert r['script']==ref(D/('dock14.py' if name=='dock' else 'proof14.py'))
    assert r['methods']==dict(gauges=['gauges'],paths=['unit','access'],bearing=['external','internal'],
        removal=['rim'],dock=['dock','wheel'],joints=['flex','fit'])[name]
    if name in ('joints','dock'):assert all(g['source_metrics_preserved']for g in r['groups'])
    for j,(g,(n,digest,controls)) in enumerate(zip(r['groups'],SPEC[name],strict=True)):
        rows=g['native_boolean_ledger']
        assert len(rows)==len(g['expect_empty'])==n and controls==g['controls']
        assert sha(json.dumps([(v['label'],v['operation'])for v in rows]).encode())==digest
        for imp in g['imports']:
            key=imp['role']
            if key in r['files']:assert imp['file']==r['files'][key]
            else:assert imp['file']['sha256']==r['surroundings'][key]
            assert imp['payload_sha256']==imp['file']['sha256']
        for i,row in enumerate(rows):
            empty=i not in controls and not (name=='paths' and j==0 and i in (38,39))
            assert row['id']==i and g['expect_empty'][row['label']] is empty
            assert row['source_body_id']!=row['scratch_body_id']!=row['tool_body_id']
            topology(row,row['scratch_body_id'],empty,row['result_metrics'])

def assembly(src):
    assert src['runtime']==BASE['runtime'] and src['files']==selected() and src['prior']==BASE['model']
    assert src['base']==ref(D/'k14.py') and src['script']==ref(D/'assembly14.py')
    assert src['features']==55 and src['views']==BASE['views'] and len(src['views'])==29
    for k in ('left','right','singles'):assert src[k]==BASE[k]
    doc=native(src['model'])
    baseline=updated()
    for k in ('document','views','body_features'):assert doc[k]==baseline[k]
    for i,v in src['poses'].items():
        if int(i) not in CHANGED:assert v==BASE['poses'][i]
    for side,sign in [('left',1),('right',-1)]:
        for k,lo,hi in [('bearing1',83,93),('inner',93,114),('bearing2',114,124),
                        ('keeper-in',79.8,95.5),('keeper-out',111.8,127.5),('receiver',57.50,147.9)]:
            row=src['poses'][str(src[side][k])]
            extents=sorted(row[v][1]*sign for v in ('bbox_min','bbox_max'))
            assert math.dist(extents,[lo,hi])<1e-4
        for i,(x,y) in enumerate(BOLTS):
            m=src['poses'][str(src[side]['saddle.'+str(i)])]
            assert math.dist([(a+b)*sign/2 for a,b in zip(m['bbox_min'][:2],m['bbox_max'][:2])],[x,y])<1e-4
    for k,n in [('review',29),('detail',8),('overview',17),('survey',5),('bench',5)]:
        v=data(k+'/views')
        log=data(k+('/reopen' if k=='review' else '/detail'))
        assert log['model']==v['model'] and log['runtime']==src['runtime']==v['runtime']
        doc=native(v['model'])
        assert v['views']==[a['name'] for a in doc['views']] and len(v['views'])==n
        assert len(doc['document']['history']['features'])==v['features']
        assert all(c['view']in v['views'] for c in log['captures'])
        if k=='review':
            assert log['views_match'] and log['unchanged'] and log['reopen']['error_count']==0
            assert log['reopen']['feature_count']==55 and log['reopen']['named_views']==29
        if k=='detail':
            assert v['prior']==src['model'] and all(src['files'][p]==s for p,s in v['files'].items())
        if k in ('bench','survey'):
            assert v['prior']==src['model'] and v['files']=={m:parts()[m]['step'] for m in ('cushion','liner','receiver','frame-coupon')}
        if k=='overview':
            parent=data('detail/views')['model']
            assert v['prior']==parent and doc['views'][:8]==native(parent)['views']
            assert doc['body_features']==native(parent)['body_features']
    for name in BUILD:
        r=data(name+'/build')
        assert r['runtime']==src['runtime'] and r['status']=='replayed'
        for path,digest in r['sources'].items():assert sha((ROOT/path).read_bytes())==digest
        for part in r['parts'].values():
            if 'stl' in part:
                m=part['mesh']
                assert m['connected_components']==1 and m['boundary_edge_count']==m['nonmanifold_edge_count']==0

def plate_set():
    patch=data('plates/verified')
    original=load(K11/'plates/verified.json')
    assert patch['previous']==ref(K11/'plates/verified.json')
    assert patch['exe']==original['exe'] and patch['engine']==original['engine']
    return {k:original['plates'][k]for k in ('01-Servo-and-fit',)}|patch['plates']

def register():
    old=load(K13/'register.json')
    assigned={k:job for job,rows in JOBS.items()for k,_,_ in rows}
    hardware=old['hardware']
    hardware['bearing']=dict(quantity=2,description='6907-2RS 35 x 55 x 10 mm. Check actual seals and abutments.')
    items={}
    new=parts()
    for k,row in old['installed'].items():
        key=row['role']
        if k in ('cushion','liner'):
            p=new[k]
            row.update(installed=new[key]['step'],free_step=p['step'],stl=p['stl'],pose=p['pose'],supply=assigned[k],
                walls=2,gyroid_pct=35 if k=='cushion' else 45,replace_on_wear=True)
        elif key in assigned:
            p=new[key]
            row.update(installed=p['step'],free_step=p['step'],stl=p['stl'],pose=p['pose'],supply=assigned[key])
        assert row['installed']==selected()[key]
        items[k]=row
    assert len(items)==12 and {k for k,v in items.items()if v['supply'].startswith('K10')}=={'nut'}
    return dict(scope='K14 one unpowered drive, two 6907-2RS. No complete rim on trial.',
               model=data('review/views')['model'],source=ref(K13/'register.json'),plates=ref(D/'plates/verified.json'),
               hardware=hardware,installed=items,bench_tool=old['bench_tool'],gauges=old['gauges'],
               vehicle_only={k:new[k]['step'] for k in ('frame','wheel')},
               stack_mm=dict(input_peg=14,input_socket=21,input_free_land=3.65,liner_free_land=2.65,shoulder=83,A=[83,93],inner=[93,114],B=[114,124],stop=124.3,
                   center_distance=31,stack_length=41,pocket_length=41.30,axial_allowance=0.30,journal=34.9,seat=55.2,cap_opening=50.4,land=39.6),
               checks=[ref(D/f)for f in ('bearing.json','paths.json','installed.json','joints.json','removal.json','dock.json','gauges.json','tpu-paths.json')],
               bearing_proxies={k:selected()[k] for k in ('bearing1','bearing2')},
               inherited=[ref(K11/'mating.json'),ref(K10/'lock-proof.json')])

def audit_plates(release,reg):
    printed=reg['installed']|reg['gauges']
    included=set()
    assert len(release)==5
    for name,p in release.items():
        if name=='02-TPU-gyroid':
            from flex13 import profile
            for k,v in profile(2,35).items():assert p['settings'][k]==v
            assert [o['name']for o in p['paths']['order']]==['cushion','liner']
            assert all(o['features'].get('Sparse infill',0)>0 for o in p['paths']['order'])
        else:
            assert p['settings']['wall_loops']=='4'
        assert p['settings']['enable_support']=='0' and p['settings']['print_sequence']=='by object'
        assert all(f['support_g']==f['prime_tower_g']==0 for f in p['filaments'])
        for row in p['paths']['order']:
            k=row['name']
            assert k not in included and row['max_source_error_mm']<.0001
            included.add(k)
            assert printed[k]['stl']==row['stl'] and printed[k]['supply']==name and printed[k]['pose']==row['pose']
    assert included==set(printed)-{'nut'}
    assert sum(v['seconds'] for v in release.values())==32979
    assert round(sum(v['grams']for v in release.values()),3)==217.021

def verify_installed(r,src):
    assert r['model']==src['model'] and r['runtime']==src['runtime']
    assert r['source']==ref(D/'review/views.json') and r['source_metrics_preserved'] is True
    assert (r['features'],r['views'])==(55,29)
    labels={str(i):f'{side}/{k}' for side in ('left','right') for k,i in src[side].items()}
    assert r['included']==labels|{'31':'frame'}
    ids=sorted(map(int,r['included']))
    bounds={int(i):v for i,v in src['poses'].items()}
    assert set(bounds)==set(range(1,56)) and len(ids)==53
    assert r['self_controls']==len(bounds)==55
    assert set(bounds)-set(ids)=={38,39}
    assert len(r['trial'])==21 and r['trial']==sorted(native(src['model'])['views'][2]['visible_body_ids'])
    width=max(bounds[i]['bbox_max'][1]for i in ids)-min(bounds[i]['bbox_min'][1]for i in ids)
    assert r['width_mm']==round(width,4)==296.6 and r['padding_mm']==.501
    pairs=candidates(ids,bounds,.501)
    crop=candidates(r['trial'],bounds,.501)
    assert r['all_pairs']==math.comb(len(ids),2) and r['excluded_by_bounds']==r['all_pairs']-len(pairs)
    assert len(pairs)==r['candidates']==162 and len(crop)==r['trial_candidates']==51
    assert len(crop-pairs)==r['trial_extra']==23
    jobs=[(i,i) for i in sorted(bounds)]+sorted(pairs|crop)
    assert len(r['operations'])==len(jobs)
    assert r['nonempty']==[[1,3],[2,4]]
    for j,(row,(a,b)) in enumerate(zip(r['operations'],jobs,strict=True)):
        assert (row['body_a'],row['body_b'],row['scratch'],row['block'])==(a,b,56+j%55,j//55*55)
        topology(row,row['scratch'],a!=b and [a,b] not in r['nonempty'],row['metrics'])
        if a==b:
            assert all(math.dist(row['metrics'][k],bounds[a][k])<.01 for k in ('bbox_min','bbox_max'))
    warnings=r['summary_warnings']
    assert all(w['code']=='holes_overlap' and w['confirmed'] is False for w in warnings)
    assert Counter(w['body_id'] for w in warnings)=={3:1,4:1,17:5,18:5,31:12,38:6}

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    src=data('review/views')
    assembly(src)
    installed=data('installed')
    def verify(r):
        verify_installed(r,src)
    verify(installed)
    refs=set()
    for k in SPEC:groups(k,data(k))
    assert all(data('review/views')['files'][k]==load(K11/'mating.json')['files'][k] for k in ('servo','donor'))
    assert sum(len(g['native_boolean_ledger'])for k in SPEC for g in data(k)['groups'])==320
    from paths14 import audit
    assert audit()[0]==data('tpu-paths')

    reg=register()
    plates=plate_set()
    audit_plates(plates,reg)
    check_print_set(D, plates, expected_jobs=5, min_rows=20)
    if sys.argv[1:]==['--register']:
        assert not (D/'register.json').exists()
        save(D/'register.json',reg)
    assert data('register')==reg
    for report in [plates]+[data(n) for n in [*SPEC,'installed','review/views','review/reopen','detail/views',
              'detail/detail','overview/views','overview/detail','input/build','output/build','hub/build','mount/build','register','plates/verified','tpu-paths',
              'bench/views','bench/detail','survey/views','survey/detail']]:
        for row in references(report):
            read({k:row[k] for k in ('path','bytes','sha256')})
            refs.add(row['path'])
    for edit in (lambda r:r['operations'].pop(),lambda r:r.update(self_controls=53),
                 lambda r:r['nonempty'].clear(),lambda r:r.update(source_metrics_preserved=False)):
        reject(verify,installed,edit)
    for edit in (lambda r:r.update(status='incomplete'),lambda r:r['groups'][0]['controls'].pop(),
           lambda r:r['groups'][0]['expect_empty'].update({'no lower ledge frame':False}),
           lambda r:r['groups'][1]['native_boolean_ledger'][16].update(empty_native_topology=True)):
        reject(lambda r:groups('bearing',r),data('bearing'),edit)
    reject(lambda p:audit_plates(p,reg),plates,lambda p:p['05-6907-half-frame']['settings'].update(enable_support='1'))
    reject(lambda p:audit_plates(p,reg),plates,lambda p:p['02-TPU-gyroid']['settings'].update(wall_loops='4'))
    reject(lambda p:audit_plates(p,reg),plates,lambda p:p['02-TPU-gyroid']['paths']['order'][1]['features'].pop('Sparse infill'))
    reject(assembly,src,lambda r:r['poses']['13']['bbox_min'].__setitem__(1,93.0))
    reject(assembly,src,lambda r:r['poses']['12']['bbox_max'].__setitem__(1,-103.0))
    reject(lambda r:groups('joints',r),data('joints'),lambda r:r['groups'][0].update(source_metrics_preserved=False))
    reject(lambda r:groups('dock',r),data('dock'),lambda r:r['groups'][1]['native_boolean_ledger'].pop())
    reject(lambda p:audit_plates(p,reg),plates,lambda p:p['02-TPU-gyroid']['settings'].update(sparse_infill_density='15%'))
    print(len(refs),'references, 55 self controls, 185 candidate pairs, 2 spline flags, 320 geometry checks, 16 rejection tests.')
if __name__=='__main__':main()
