"""K13 retained proofs and trial packaging. No printer connection or CAD edits."""
import csv, copy, math, re, zipfile
from k13 import *
from assembly13 import updated, CHANGED
from collections import Counter
from check11 import check_print_set, topology, references, native, reject, candidates
from paths_retry import surrounding
from slice13 import JOBS

# Fixed group signature, step count and intended positive controls.
# The 0.61 mm pad contacts (38 and 39 in unit) are findings sought separately.
SPEC={
'gauges':[
 (28,'4029e337995ac1bb599dbba436529ac28870d6e5437c96cdc49d9124679319dd',
    [*range(19),20,22,23,24,25,27])],
'bearing':[
 (33,'e09426b1da909dc76c9323cf98dfda2651110c409f14c7600325f0f9435e9c7f',[*range(6),8,9,15,19,21,22,23,27,29,30,31,32]),
 (35,'8a232ab6d8404ce2d933753b9b59c7f43b4a1490ac8765184acccc769f7b1ff7',[*range(8),*range(10,33,2),33])],
'paths':[
 (41,'8d367607e89aa3bf0edc18c269d8931e4a1ab3073365e4ee2b2f96eb1b95db39',[*range(10),18,25,40]),
 (35,'048e8dd0c55ad9fa2b42e96acc73b5c0d67c962a38a09dd822cb51f27fdcc270',[*range(7),8,11,12,15,16,19,20,23,24,27,29,31,33])],
'access':[
 (60,'3d7068088c58cb29ebd0786809f218c4ed9d7f2c80890a3523fc8d575e464958',[*range(13),53,56,59]),
 (48,'071da240882b6982295326b6d9897c25f33d1809ab2eed76c3bd050fd8beb3be',[*range(14),31,39,47])]}
def data(k):return load(D/(k+'.json'))

def groups(name,r):
    assert r['status']=='completed' and not r['unexpected'] and 'error' not in r
    assert r['runtime']==BASE['runtime'] and r['base']==ref(D/'k13.py')
    assert r['files']==selected()|{'old-'+k:k12.selected()[k]for k in ('frame','receiver','wheel-center')}
    assert r['script']==ref(D/('proof13.py' if name=='paths' else 'retention13.py'))
    assert r['methods']==dict(gauges=['gauges'],paths=['unit','fit'],bearing=['external','internal'],access=['access','rim'])[name]
    if name=='gauges':
        assert ref(D/'gauges13.py')['sha256']=='bb363b6d4115a13bcbc0a29aec6526fa2da42a2042df794b42343ae7ec92c9aa'
    if name=='access':
        assert r['driver']==ref(D/'access13.py')
    if name=='paths':assert r['surroundings']=={k:sha(v)for k,v in surrounding()}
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
    assert src['base']==ref(D/'k13.py') and src['script']==ref(D/'assembly13.py')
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
    for k,n in [('review',29),('detail',8),('overview',15)]:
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
    old=load(K12/'register.json')
    assigned={k:job for job,rows in JOBS.items()for k,_,_ in rows}
    hardware=old['hardware']
    hardware['bearing']=dict(quantity=2,description='6907-2RS 35 x 55 x 10 mm. Check actual seals and abutments.')
    items={}
    new=parts()
    for k,row in old['installed'].items():
        key=row['role']
        if k in ('cushion','liner'):
            row.update(supply=assigned[k])
        elif key in assigned:
            p=new[key]
            row.update(installed=p['step'],free_step=p['step'],stl=p['stl'],pose=p['pose'],supply=assigned[key])
        assert row['installed']==selected()[key]
        items[k]=row
    assert len(items)==12 and {k for k,v in items.items()if v['supply'].startswith('K10')}=={'nut'}
    return dict(scope='K13 one unpowered drive, two 6907-2RS. No complete rim on trial.',
               model=data('review/views')['model'],source=ref(K12/'register.json'),plates=ref(D/'plates/verified.json'),
               hardware=hardware,installed=items,bench_tool=old['bench_tool'],gauges=old['gauges'],
               vehicle_only={k:new[k]['step'] for k in ('frame','wheel')},
               stack_mm=dict(shoulder=83,A=[83,93],inner=[93,114],B=[114,124],stop=124.3,
                   center_distance=31,stack_length=41,pocket_length=41.30,axial_allowance=0.30,journal=34.9,seat=55.2,cap_opening=50.4,land=39.6),
               checks=[ref(D/f)for f in ('bearing.json','paths.json','installed.json','access.json','access13.py','gauges.json','gauges13.py','tpu-paths.json','tpu-study.json')],
               bearing_proxies={k:selected()[k] for k in ('bearing1','bearing2')},
               inherited=[ref(K11/'mating.json'),ref(K10/'lock-proof.json')])

def audit_plates(release,reg):
    printed=reg['installed']|reg['gauges']
    included=set()
    assert len(release)==5
    for name,p in release.items():
        if name=='02-TPU-gyroid':
            from flex13 import profile
            for k,v in profile(2,15).items():assert p['settings'][k]==v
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
    assert sum(v['seconds'] for v in release.values())==34326
    assert round(sum(v['grams']for v in release.values()),3)==227.499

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

def check_liner_control(project):
    """K13 used the archived K10 project. Studio can resave the editable copy."""
    folder = D.parent / 'roller-k10-ams'
    member = 'plates/02-K10-TPU.3mf'
    original = load(folder / 'plates/verification.json')['plates']['02-K10-TPU']['files'][0]
    assert project == original and project['path'] == 'design/roller-k10-ams/' + member
    with zipfile.ZipFile(folder / 'Roller-K10-X2D-AMS.zip') as bundle:
        assert bundle.namelist().count(member) == 1
        raw = bundle.read(member)
    assert sha(raw) == project['sha256'] and len(raw) == project['bytes']
    if ref(folder / member) != project:
        print('K13 uses the archived K10 liner control. The edited Studio copy differs and is unverified.')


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
    assert sum(len(g['native_boolean_ledger'])for k in SPEC for g in data(k)['groups'])==280
    from paths_tpu import audit
    assert audit()[0]==data('tpu-paths')
    study = data('tpu-study')
    assert study['script']==ref(D/'flex13.py')
    control = study['tests']['liner']['project']
    check_liner_control(control)
    reg=register()
    plates=plate_set()
    audit_plates(plates,reg)
    check_print_set(D, plates, expected_jobs=5, min_rows=20)
    if sys.argv[1:]==['--register']:
        assert not (D/'register.json').exists()
        save(D/'register.json',reg)
    assert data('register')==reg
    for report in [plates,study]+[data(n) for n in [*SPEC,'installed','review/views','review/reopen','detail/views',
              'detail/detail','overview/views','overview/detail','shaft/build','mount/build','register','plates/verified','tpu-paths']]:
        for row in references(report):
            if row is not control:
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
    print(len(refs),'references, 55 self controls, 185 candidate pairs, 2 spline flags, 280 geometry checks, 13 rejection tests.')
if __name__=='__main__':main()
