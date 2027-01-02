"""Read-only K39 acceptance of CAD, transfer envelopes and the editable print project."""
from drive39 import *
from transfer39 import evidence,K38
import plate39 as plate


def occupied(t):
    m=t.get('metrics',t.get('result_metrics'))
    yes=not t['empty_native_topology']
    assert yes==(t['native_topology_counts']['faces']>0)==(m['triangle_count']>0)==(m['vertex_count']>0)
    assert len(t['full_topology_sha256'])==64
    return yes


def assembly():
    assert __debug__
    v,r,s=[k.load(F/(name+'.json')) for name in ('views','reopen','scan')]
    assert v['runtime']==r['runtime']==s['runtime']==BARE['runtime']
    assert v['sources']==sources() and v['script']==s['script']==k.ref(D/'drive39.py')
    assert v['model']==r['model']==s['model']==k.ref(MODEL)
    doc=k.native(v['model'])
    parent=assemble()
    assert doc['views'][:70]==parent['views']
    parent['views']=doc['views']
    assert doc==parent
    assert v['features']==len(doc['body_features'])==r['reopen']['feature_count']==54
    assert len({x['id'] for x in doc['views']})==len(doc['views'])==r['reopen']['named_views']==74
    assert v['views']==[x['name']for x in doc['views']]
    assert r['views_match'] and r['unchanged'] and not r['reopen']['error_count']
    for c,i in zip(r['captures'],[70,72],strict=True):
        k.read(c['photo'])
        assert c['view']==v['views'][i]
    p={int(i):m for i,m in v['metrics'].items()}
    assert ACTIVE==set(v['active'])==set(p)==set(doc['views'][70]['visible_body_ids'])
    assert all(p[i]==BARE['metrics'][str(i)]for i in ACTIVE-{31,32,33})
    assert abs(max(m['bbox_max'][1]for m in p.values())-min(m['bbox_min'][1]for m in p.values())-295.8)<.001
    assert s['restored'] and 'error' not in s and s['pairs']==math.comb(len(p),2)==666
    close=k.candidates(ACTIVE,p,.501)
    assert len(close)==102 and s['controls']==len(p)==37
    assert s['hits']==[[1,3],[2,4]] and s['blocked_lifts']==[[53,32],[54,33]]
    plan={(a,b,0)for a,b in close}|{(i,i,0) for i in p}|{(a,b,14)for a,b in s['blocked_lifts']}
    for row in s['rows']:
        a,b,z=row['query']
        plan.remove((a,b,z))
        assert occupied(row)==(bool(z) or a==b or [a,b] in s['hits'])
        if a==b:
            assert all(math.dist(row['metrics'][key],p[a][key])<.01 for key in ('bbox_min','bbox_max'))
    assert not plan
    print('Native reopen, view inheritance, 666 pairs, two spline flags, both lid-on stops')
    return doc


def print_check():
    path=plate.PLATE
    e=k.load(path/'audit.json')
    for name in ('project','script','preview','report'):
        k.read(e[name])
    assert e['script']==k.ref(D/'plate39.py') and e['project']==k.ref(plate.PROJECT)
    assert e['settings']==plate.CFG|plate.verify_settings(plate.PROJECT)
    assert e['engine']==plate.pack.engine() and not e['warnings'] and not e['support_paths']
    report=k.load(path/'result.json')
    obj,=report['sliced_plates']
    assert not obj['warning_message'] and report['return_code']==0
    assert e['grams']==obj['filaments'][0]['total_used_g'] and round(e['grams'],2)==160.73
    assert e['seconds']==int(obj['total_predication'])==20599
    a,b,c,d=e['bounds']
    assert min(a,b,256-c,256-d)>1.28
    geom=copy.deepcopy(e['geometry'])
    assert geom['passed'] and len(geom['normal_parts'])==5
    plate.verify_meshes(geom)
    assert geom==e['geometry']
    for row,(n,role,*_) in zip(geom['normal_parts'],plate.LAYOUT,strict=True):
        assert row['maximum_vertex_coordinate_difference_mm']<.0001
        path=e['paths'][n]
        if role=='key':
            gaps=path['slot_half_gap_centerline_mm']
            assert path['layers']==len(gaps)==16 and all(1.56<t<1.92 for t in gaps)
        elif role=='lid':
            assert path['layers']==175 and len(path['sections'])==2
            assert all(t['last_closed']==3.44 and t['first_open']==3.56 for t in path['sections'])
        else:
            assert path['layers']==209 and len(path['sections'])==4
            assert all(t['bridge_lines']==26 and 6<t['longest_mm']<7 for t in path['sections'])
    print('Editable project, STL placement, saved slice, 4 grooves, 2 lids and both pin slots')


def transfer(doc):
    r=k.load(F/'transfer.json')
    assert r['script']==k.ref(D/'transfer39.py') and r['model']==k.ref(MODEL)
    assert r['status']=='completed' and not r['findings'] and r['runtime']==BARE['runtime']
    assert r['refs']==evidence()
    lower=k.load(K38/'chassis/build.json')['parts']['base']['step']
    assert r['files']==dict(beam=BEAM['step'],lower=lower,lid=LID['step'],
                             wheel=BARE['files']['wheel'],small=OLDER['part'])
    for g,(count,controls) in zip(r['groups'],[(7,6),(57,17)],strict=True):
        assert g['source_metrics_preserved'] and len(set(g['controls']))==controls
        for item in g['imports']:
            assert item['file']==r['files'][item['role']]
            assert item['file']['sha256']==item['payload_sha256']
            k.read(item['file'])
        rows=g['native_boolean_ledger']
        assert len(g['expect_empty'])==len(rows)==len({t['label']for t in rows})==count
        for j,t in enumerate(rows):
            assert t['id']==j and occupied(t)!=g['expect_empty'][t['label']]
            if j in g['controls']:
                assert occupied(t)
    assert r['groups'][0]['expect_empty']['bound -1']
    checks=r['groups'][1]['expect_empty']
    for flip in ('False','True'):
        for name in ('wheel','small'):
            assert checks[name+' in sweep'] and checks[name+' after pull']
            assert not checks[name+' lid blocks '+flip]
        assert all(checks[n+' '+flip]for n in ('spin','cap','lift'))
    assert not checks['inward error']
    for j in range(6):
        assert all(checks[f'driver {j} {n}']for n in ('lid','beam','other beam','wheel','small'))
    for test in ('drive','access','lidpath','axles'):
        old=k.load(K38/'review'/(test+'.json'))
        assert old['status']=='completed' and not old['findings']
        assert old['files']['frame']==lower and old['files']['lid']==LID['step']
        for grp in old['groups']:
            for t in grp['native_boolean_ledger']:
                assert occupied(t)!=grp['expect_empty'][t['label']]
    files=old['files']
    for i,role in [(1,'servo'),(2,'opposite'),(3,'donor'),(5,'receiver'),(7,'cushion_contact'),
                   (9,'liner_contact'),(11,'inner'),(13,'bearing1'),(15,'bearing2'),(32,'lid'),
                   (36,'strap'),(40,'saddle'),(48,'key'),(50,'nut')]:
        assert k.read(files[role])==base64.b64decode(doc['body_features'][i-1]['data_base64'])
    for root in [h.D,D.parent/'roller-k36']:
        assert k.load(root/'service.json')['findings']==['vertical lift near cap','vertical lift far cap']
        assert k.load(root/'order.json')['status']=='completed'
    print('64 transfer checks including 23 positive controls, donor paths and hardware matched')


def short_check():
    import seat39 as seat
    seat.configure()
    e=k.load(seat.DEST/'audit.json')
    for name in ('project','generator','script','preview','report','cut','paths'):
        k.read(e[name])
    assert e['generator']==k.ref(D/'seat39.py') and e['project']==k.ref(seat.PROJECT)
    assert e['engine']==plate.pack.engine() and e['geometry']['passed']
    assert not e['support_paths'] and not e['warnings']
    assert plate.verify_settings(seat.PROJECT)==plate.verify_settings(plate.PROJECT)
    with zipfile.ZipFile(seat.PROJECT)as z:
        assert z.read(plate.PROFILE)==seat.base.profile(seat.TAG)
        assert not any(n.endswith('.gcode')for n in z.namelist())
    result=k.load(seat.DEST/'result.json')
    obj,=result['sliced_plates']
    assert result['return_code']==0 and not obj['warning_message']
    assert e['grams']==obj['filaments'][0]['total_used_g'] and round(e['grams'],2)==37.44
    assert e['seconds']==int(obj['total_predication'])==5893
    stock=seat.base.materials()
    for row,part in zip(e['geometry']['normal_parts'],['bed','cover'],strict=True):
        assert row['stl']==stock[part]['stl']
        k.read(row['stl'])
        assert max(row['pose_error_mm'],row['maximum_vertex_coordinate_difference_mm'])<.0001
    big=k.load(plate.PLATE/'audit.json')['paths']
    for x,y in zip(e['sections']['seat'],big['frame']['sections'][:2],strict=True):
        assert x['y']==y['y'] and x['bridge_lines']==y['bridge_lines']
        assert abs(x['longest_mm']-y['longest_mm'])<.001
    assert e['sections']['cap']==big['lid-L']['sections']
    print('Bearing-only project and both sampled groove sections matched')


if __name__=='__main__':
    doc=assembly()
    transfer(doc)
    print_check()
    short_check()
