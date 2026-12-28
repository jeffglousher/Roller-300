"""Offline cross-check of source-matched fit, rotation, prints and installed quantities."""
from paths_retry import *
from decimal import Decimal

def data(name):
    return load(WORK/(name+'.json'))

def cad(row,n,v):
    read(row)
    with zipfile.ZipFile(ROOT/row['path']) as z: d=json.loads(z.read('model.json'))
    assert len(d['document']['history']['features'])==n and len(d['views'])==v
    return d

def ledger(g,count,files):
    rows=g['native_boolean_ledger']
    expected=g['expect_empty']
    assert len(expected)==len(rows)==count
    assert [r['label'] for r in rows]==list(expected)
    assert len(set(r['scratch_body_id'] for r in rows))==count
    for i,r in enumerate(rows):
        assert r['id']==i and r['operation'] in ('cut','intersect')
        assert r['scratch_body_id'] not in (r['source_body_id'],r['tool_body_id'])
        empty=r['empty_native_topology']
        assert empty is expected[r['label']]
        if i in g.get('controls',[]) or r['label'].startswith('positive '):assert not empty
        assert (r['result_metrics']['triangle_count']==0)==empty
        assert (r['native_topology_counts']==dict(faces=0,edges=0))==empty
        if empty:assert r['raw_native_topology']==dict(faces=[],edges=[],body_id=r['scratch_body_id'])
    for row in g['imports']:
        k=row['role']
        assert files[k]['sha256']==row['payload_sha256']==row['file']['sha256']

def native():
    files=inputs()
    src=sources()
    old=load(HERE/'M2/assembly.json')
    for v in files.values():read(v)
    for f in ('first','test-b','test-c','lip'):
        r=data(f+'/build')
        assert r['status']=='replayed' and r['sources']==src and not r['release']
        assert r['runtime']==old['runtime']
        for v in r['inputs']:
            if f in ('first','test-b') and v['path'].endswith('/candidate.py'):
                assert digest(WORK/f/'original.py')==v['sha256']
            else:read(v)
        cad(r['model'],9 if f=='lip' else 161,1)
        for p in r['parts'].values():
            read(p['step'])
            if 'stl' in p:
                m=mesh_review(read(p['stl']))
                assert m==p['mesh'] and m['connected_components']==1
                assert m['boundary_edge_count']==m['nonmanifold_edge_count']==0
    for name in ('native','five','dense','twist','M3/views','sections/views','lip/local','lip/recheck','travel','paths'):
        v=data(name)
        assert v['m2']==old['model'] and v['source']==src and not v['release']
        assert v['runtime']==old['runtime']
        read(v['code'])
        if 'script'in v:read(v['script'])
    for name,n,views,images in [('M3',411,28,2),('sections',36,3,3)]:
        v=data(name+'/views')
        assert v['features']==n
        d=cad(v['model'],n,views)
        check=data(name+'/reopen')
        assert check['unchanged'] and check['views_match'] and check['model']==v['model']
        assert check['runtime']==v['runtime'] and check['reopen']['error_count']==0
        assert check['reopen']['feature_count']==n and check['reopen']['named_views']==views
        assert len(check['captures'])==images
        for photo in check['captures']:read(photo['photo'])
        if name=='M3':
            assert v['inputs']==files and v['status']=='replayed'
            assert d['views'][:18]==cad(old['model'],406,18)['views']
            assert len(v['poses'])==77 and set(d['views'][18]['visible_body_ids'])==set(map(int,v['poses']))
            assert len(v['substitutions'])==5 and abs(v['width']-296.6)<.001
            for sign,key in ((1,'max'),(-1,'min')):
                assert abs(max(p['bbox_'+key][1]*sign for p in v['poses'].values())-148.3)<.001
        else:assert v['files']==files
    native=data('native')
    assert native['files']==files and native['preserved'] and not native['unexpected']
    assert native['status']=='screen passed' and len(native['groups'])==5
    for g,n in zip(native['groups'],(22,13,31,46,10)):ledger(g,n,files)
    a=native['groups'][0]['expect_empty']
    for k in ('receiver','axle'):
        assert a['M2 centered '+k]
        for x in ('0.22','0.3'):
            assert not a['M2 '+x+' contact '+k]
            for side in ('','right '): assert a['M3 '+side+x+' clears '+k]
    t=data('twist')
    assert t['status']=='bracketed' and t['preserved'] and t['files']==files
    ledger(t,11,files)
    for k,gap in [('receiver',.2),('new_receiver',.4)]:
        angle=math.asin((6+gap)/(6*math.sqrt(2)))-math.pi/4
        assert abs(t['limits'][k]['rim_arc_mm']-246*angle)<1e-7
        for label,empty in t['expect_empty'].items():
            if label.startswith(k+' '):assert (abs(float(label.split()[1]))<math.degrees(angle))==empty
    lip=data('lip/recheck')
    v=data('lip/build')['parts']['carrier']
    assert lip['preserved'] and lip['status']=='local only' and lip['files']==catalog()|{'proposal':v['step']}
    assert json.loads(read(lip['prior']))==data('lip/local') and data('lip/local')['status']=='running'
    ledger(lip,30,lip['files'])
    paths=data('travel')
    assert data('paths')['status']=='running' and paths['status']=='screen passed'
    assert not paths['unexpected'] and paths['preserved'] and paths['files']==files|{'proposal':v['step']}
    ledger(paths,67,paths['files']|{k:dict(sha256=sha(raw))for k,raw in surrounding()})
    return v

def plate(v,k,src,n,refplate):
    assert v['orientation']==src['pose'] and v['source_sha256']==src['stl']['sha256']
    assert v['status']=='zero-support slice' and not v['warnings'] and v['geometry']['passed']
    assert v['returncode']==0 and v['enable_support']=='0' and not v['toolpaths']['support_xy_moves']
    assert v['role']==k and v['estimate_g']>0
    assert v['process']==refplate['process']|dict(wall_loops=str(n))
    assert v['profile_bindings']==refplate['profile_bindings']

def totals(rows,old=False):
    g={k:Decimal(str(v['estimate_g']))for k,v in rows.items()}
    shared='candidate-frame' if old else 'spine'
    left=sum(g.values())-g.get('right-inboard-housing-cap',0)
    both=2*left-g[shared]
    if old:both+=g['right-inboard-housing-cap']-g['inboard-housing-cap']
    return [str(round(v,2)) for v in (left,both,both-2*g['tread'],g['tread']*2)]

def plastic(lip):
    f=data('five')
    d=data('dense')
    old,src,reg=[json.loads(read(row))for row in f['inputs']]
    for v in d['inputs']:read(v)
    assert d['done'] and f['done'] and d['engine']==old['slicer_engine_sha256'] and d['exe']==old['slicer_exe_sha256']
    assert len(d['DS10'])==len(f['baseline'])==19 and len(d['M3'])==len(reg)==12
    baseline={}
    for p in src['rows']:
        k=p['role']
        raw=payload(p['source'])
        row,=[i for i in old['results']if i['role']==k and i['orientation']==PLANS[k][0]]
        assert f['baseline'][k]==dict(g=row['estimate_g'],pose=row['orientation'],sha256=sha(raw))
        source=dict(stl=dict(sha256=sha(raw)),pose=row['orientation'])
        plate(row,k,source,5,row)
        plate(d['DS10'][k],k,source,90,row)
        baseline[k]=row
    rev=data('test-c/plastic')
    read(rev['script'])
    assert rev['model']==data('test-c/build')['model'] and not rev['released']
    five=dict(f['current'])
    for k,v in reg.items():
        refplate=baseline['tread' if k=='tread' else 'wheel-core']
        plate(five[k],k,v,5,refplate)
        if k in ('receiver','spine'):
            v=data('test-c/build')['parts'][k]
            five[k]=rev['plates'][k+'5']
            plate(five[k],k,v,5,refplate)
            n=30 if k=='receiver' else 90
            plate(rev['plates'][k+str(n)],k,v,n,refplate)
            assert rev['plates'][k+str(n)]['estimate_g']==d['M3'][k]['estimate_g']
        plate(d['M3'][k],k,v,90,refplate)
        layer={'receiver':82,'donor-servo-adapter':19,'wheel':172}.get(k)
        assert d['M3'][k]['toolpaths']['flagged_layers']==({'Overhang wall':[layer]}if layer else {})
    assert sum(bool({'Bridge','Floating vertical shell'}&set(i['toolpaths']['flagged_layers']))for i in five.values())==9
    assert totals(baseline,True)==['925.90','1448.61','1321.53','127.08']
    assert totals(five)==['605.21','1137.28','1011.58','125.70']
    assert totals(d['DS10'],True)==['1210.21','1901.11','1774.03','127.08']
    assert totals(d['M3'])==['941.57','1714.96','1589.26','125.70']
    replacement=data('lip/local')['plates']['90']
    plate(replacement,'carrier',lip,90,baseline['wheel-core'])
    assert not replacement['toolpaths']['flagged_layers']
    assert totals(d['M3']|dict(carrier=replacement))==['943.46','1718.74','1593.04','125.70']

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    plastic(native())
    for row in data('bindings'):read(row)
    assert sum(p.stat().st_size for p in WORK.rglob('*')if p.is_file())<=8*1024**2
    print('M3 fit, sections, rotation, carrier, plate identities and mass totals checked. Physical release HOLD.')
