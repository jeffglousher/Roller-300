"""Source, topology, assembly, layout and hardware regression checks for the selected K15 parts."""
from flush15 import *
from roller15 import updated,remap,roles,native
from collections import Counter
from check11 import topology,references,reject,candidates
from paths_retry import surrounding
import csv,re,inspect,check14
def data(k):return load(D/(k+'.json'))

SPEC={
'retention':[(30,'b4c29362a137b27522d830265474865f0a05bc216841f5cd5647ebc7d5a28a48',[*range(7),12,16,18,19,20,24,26,27,28,29]),
             (38,'8b65e86c3623254e4620675614ae00c0c758e556dd1b4a1b45ec1a741e6bedbd',[*range(9),17,23,37])],
'entry':[(56,'121f35c8c12bfa92a81013a042473645e0c0aad391c8209363fd25c4f3af9790',[*range(12),52,55])],
'pull':[(38,'f43e6093e1dbd2b1af27b7664998d323777de699c0985455ef9b2056d6fec01b',[*range(13),29,37])],
'service':[(24,'ec15dd42d3fb167d704de0571ba04418984241555412cf615458ac89e873f575',[*range(7),8,13,19,20,21,22]),
           (31,'7232382e44e172c0882e2af5e1a150249ae00bf7e6fa8203eec700619bb2ea7d',[*range(5),6,9,10,11,14,18,22,23,27])],
'lift':[(32,'6d9ae290e866e886fbb780eaea05458141d6df268eff1f2290f2f4ae783e3829',[0,1,2,3,4,7,10,11,14,17,18,21,23,27,30,31])]}

def groups(name,r):
    assert r['status']=='completed' and not r['unexpected'] and 'error'not in r
    assert r['files']==selected()|{'prior':BASE['files']['frame'],'inverted':k15.selected()['cap']}
    assert r['runtime']==BASE['runtime'] and r['driver']==ref(D/'fit15.py')
    assert r['script']==ref(D/({'service':'service15.py','lift':'gauge15.py'}.get(name,'fit15.py')))
    for j,(g,(n,digest,controls)) in enumerate(zip(r['groups'],SPEC[name],strict=True)):
        assert g['source_metrics_preserved'] is True
        rows=g['native_boolean_ledger']
        assert len(rows)==len(g['expect_empty'])==n and controls==g['controls']
        assert sha(json.dumps([(v['label'],v['operation'])for v in rows]).encode())==digest
        for imp in g['imports']:
            key=imp['role']
            if key in r['files']:assert imp['file']==r['files'][key]
            else:assert imp['file']['sha256']==r['surroundings'][key]
            assert imp['payload_sha256']==imp['file']['sha256']
        for i,row in enumerate(rows):
            empty=i not in controls and not (name=='retention' and j==1 and i in (35,36))
            assert row['id']==i and g['expect_empty'][row['label']] is empty
            assert row['source_body_id']!=row['scratch_body_id']!=row['tool_body_id']
            topology(row,row['scratch_body_id'],empty,row['result_metrics'])

def assembly(src):
    assert src['files']==selected() and src['runtime']==BASE['runtime'] and src['prior']==BASE['model']
    assert src['features']==53 and src['views']==BASE['views'] and len(src['views'])==29
    for k in ('left','right','singles'):assert src[k]==roles(k)
    d=native(src['model'])
    baseline=updated()
    for k in ('views','body_features','document','assembly','body_appearances'):assert d[k]==baseline[k]
    for side,s in [('left',1),('right',-1)]:
        for k,lo,hi in [('bearing1',83,93),('inner',93,114),('bearing2',114,124),('cap',80.6,127.5)]:
            p=src['poses'][str(src[side][k])]
            assert math.dist(sorted(p[j][1]*s for j in ('bbox_min','bbox_max')),[lo,hi])<1e-4
    for i,v in BASE['poses'].items():
        if int(i) not in (31,34,35,36,37,38):
            new=src['poses'][str(remap(int(i)))]
            assert all(new[k]==v[k]for k in v if k not in ('id','name'))
    r=data('roller/reopen')
    assert r['views_match'] and r['unchanged'] and r['reopen']['error_count']==0
    assert r['reopen']['feature_count']==53 and r['reopen']['named_views']==29 and r['model']==src['model']
    detail=data('detail/views')
    assert detail['prior']==src['model'] and len(detail['views'])==6
    assert detail['views']==[v['name'] for v in native(detail['model'])['views']]
    assert all(detail['files'][k]==src['files'][k] for k in detail['files'])
    for k in ('holder','roof','bed','flush'):
        rec=data(k+'/build')
        assert rec['runtime']==src['runtime'] and rec['status']=='replayed'
        for path,digest in rec['sources'].items():assert sha((ROOT/path).read_bytes())==digest
        for part in rec['parts'].values():
            m=part['mesh']
            assert m['connected_components']==1 and m['boundary_edge_count']==m['nonmanifold_edge_count']==0
    assert changes()['cap']==data('roof/build')['parts']['cap']
    assert changes()['frame-coupon']==data('flush/build')['parts']['frame-coupon']

def plates():
    return dict(list(load(K11/'plates/verified.json')['plates'].items())[:1]+
                list(load(K14/'plates/verified.json')['plates'].items())[:2])|data('pack/verified')['plates']

def register():
    reg=load(K14/'register.json')
    m=reg['installed']
    m['cap']=m.pop('keeper-in')
    del m['keeper-out']
    for k in ('cap','receiver','frame-coupon'):
        p=parts()[k]
        m[k].update(role=k,installed=p['step'],free_step=p['step'],stl=p['stl'],pose=p['pose'],
                    supply='05-6907-half-frame' if k=='frame-coupon' else '04-6907-cover-hub')
    assert all(v['installed']==selected()[v['role']] for v in m.values()) and len(m)==11
    reg['vehicle_only']['frame']=selected()['frame']
    reg['stack_mm'].update(cover_start=80.6,cover_end=127.5,lip_A=2.4,lip_B=3.2)
    reg.update(scope='K15, unpowered single drive. Use one cover and one servo strap.',
               model=data('roller/views')['model'],source=ref(K14/'register.json'),plates=ref(D/'pack/verified.json'),
               full_jobs={k:v['files'][:2]for k,v in plates().items()},
               holder_only=ref(D/'pair/verified.json'),checks=[ref(D/(k+'.json'))for k in ['scan',*SPEC]])
    return reg

def check_pair(p):
    assert p['settings']['print_sequence']=='by object' and p['settings']['wall_loops']=='4'
    assert p['settings']['enable_support']=='0' and p['settings']['sparse_infill_density']=='15%'
    assert p['settings']['sparse_infill_pattern']=='gyroid' and p['settings']['layer_height']=='0.2'
    assert len(p['filaments'])==1 and p['filaments'][0]['support_g']==0 and p['filaments'][0]['material']=='PETG'
    assert [o['name']for o in p['paths']['order']]==['cap','frame-coupon']
    for o in p['paths']['order']:
        assert o['pose']=='assembly Z down' and o['stl']==parts()[o['name']]['stl']
        assert o['max_source_error_mm']<.0001 and o['features']['Sparse infill']>0
    assert p['paths']['order'][0]['inspection_layers']['Bridge']==[45,186,213]
    assert {323,374}<=set(p['paths']['order'][1]['inspection_layers']['Bridge'])
    assert p['seconds']==19849 and round(p['grams'],3)==168.3

def verify_installed(r,src):
    assert r['model']==src['model'] and r['runtime']==src['runtime']
    assert r['source']==ref(D/'roller/views.json') and r['source_metrics_preserved'] is True
    assert (r['features'],r['views'])==(53,29)
    labels={str(i):f'{side}/{k}' for side in ('left','right') for k,i in src[side].items()}
    assert r['included']==labels|{'31':'frame'}
    ids=sorted(map(int,r['included']))
    bounds={int(i):v for i,v in src['poses'].items()}
    assert set(bounds)==set(range(1,54)) and len(ids)==51
    assert r['self_controls']==len(bounds)==53
    assert set(bounds)-set(ids)=={36,37}
    assert len(r['trial'])==20 and r['trial']==sorted(native(src['model'])['views'][2]['visible_body_ids'])
    width=max(bounds[i]['bbox_max'][1]for i in ids)-min(bounds[i]['bbox_min'][1]for i in ids)
    assert r['width_mm']==round(width,4)==296.6 and r['padding_mm']==.501
    pairs=candidates(ids,bounds,.501)
    crop=candidates(r['trial'],bounds,.501)
    assert r['all_pairs']==math.comb(len(ids),2) and r['excluded_by_bounds']==r['all_pairs']-len(pairs)
    assert len(pairs)==r['candidates']==156 and len(crop)==r['trial_candidates']==48
    assert len(crop-pairs)==r['trial_extra']==22
    jobs=[(i,i) for i in sorted(bounds)]+sorted(pairs|crop)
    assert len(r['operations'])==len(jobs)
    assert r['nonempty']==[[1,3],[2,4]]
    for j,(row,(a,b)) in enumerate(zip(r['operations'],jobs,strict=True)):
        assert (row['body_a'],row['body_b'],row['scratch'],row['block'])==(a,b,54+j%53,j//53*53)
        topology(row,row['scratch'],a!=b and [a,b] not in r['nonempty'],row['metrics'])
        if a==b:
            assert all(math.dist(row['metrics'][k],bounds[a][k])<.01 for k in ('bbox_min','bbox_max'))
    warnings=r['summary_warnings']
    assert all(w['code']=='holes_overlap' and w['confirmed'] is False for w in warnings)
    assert Counter(w['body_id'] for w in warnings)=={3:1,4:1,17:5,18:5,31:12,36:6}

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
    assert sum(v['seconds'] for v in release.values())==35669
    assert round(sum(v['grams']for v in release.values()),3)==239.218

def main():
    assert __debug__
    src=data('roller/views')
    assembly(src)
    verify_installed(data('scan'),src)
    for k in SPEC:groups(k,data(k))
    hashes={k:sha(v)for k,v in surrounding()}
    assert data('service')['surroundings']==hashes and data('lift')['surroundings']=={'tray':hashes['tray']}
    assert data('seat')['status']=='findings' and len(data('seat')['unexpected'])==3
    assert data('crown')['unexpected']==['reversed at same four holes']
    reg=register()
    if sys.argv[1:]==['--register']:
        assert not (D/'register.json').exists()
        save(D/'register.json',reg)
    assert reg==data('register')
    audit_plates(plates(),reg)
    pair=data('pair/verified')['job']
    check_pair(pair)
    assert reg['stack_mm']['center_distance']==31 and reg['hardware']['screw']['quantity']==6
    assert reg['installed']['cap']['quantity']==1
    assert reg['installed']['receiver']['installed']==BASE['files']['receiver']
    assert all(selected()[k]==load(K11/'mating.json')['files'][k] for k in ('servo','donor'))
    assert sum(len(g['native_boolean_ledger'])for k in SPEC for g in data(k)['groups'])==249
    checked=set()
    for path in D.rglob('*.json'):
        for v in references(load(path)):
            read({k:v[k]for k in ('path','bytes','sha256')})
            checked.add(v['path'])
    for edit in (lambda r:r['operations'].pop(),lambda r:r.update(self_controls=0),
                 lambda r:r['nonempty'].clear(),lambda r:r.update(source_metrics_preserved=False)):
        reject(lambda r:verify_installed(r,src),data('scan'),edit)
    for edit in (lambda r:r.update(status='incomplete'),lambda r:r['groups'][0]['controls'].pop(),
                 lambda r:r['groups'][0]['native_boolean_ledger'][7].update(empty_native_topology=False),
                 lambda r:r['groups'][0].update(source_metrics_preserved=False)):
        reject(lambda r:groups('retention',r),data('retention'),edit)
    reject(lambda r:groups('retention',r),data('seat'),lambda r:r.update(status='completed',unexpected=[]))
    for edit in (lambda p:p['settings'].update(enable_support='1'),lambda p:p['settings'].update(wall_loops='1'),
                 lambda p:p['paths']['order'].reverse(),lambda p:p['paths']['order'][0].update(stl=k15.parts()['cap']['stl'])):
        reject(check_pair,pair,edit)
    reject(assembly,src,lambda r:r['left'].update(cap=36))
    reject(assembly,src,lambda r:r['poses']['34']['bbox_min'].__setitem__(1,79.8))
    if (D/'README.md').exists():
        for p in re.findall(r'\]\(([^)]+)\)',(D/'README.md').read_text(encoding='utf-8-sig')):
            assert (D/p).is_file(),p
        rows=list(csv.reader((D/'measurements.csv').read_text(encoding='utf8').splitlines()))
        assert len(rows)>=30 and all(len(row)==7 and not any(row[3:])for row in rows[1:])
    assert sum(p.stat().st_size for p in D.rglob('*')if p.is_file())<64*1024**2
    print(len(checked),'references, 53 controls, 178 paired tests, 2 known spline flags, 249 fit operations, 15 rejection checks.')
if __name__=='__main__':main()
