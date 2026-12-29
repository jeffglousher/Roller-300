"""Offline K9 evidence checks. Run with py -B. No print or power authorization."""
from register9 import *
from trace9 import assess
from verify import proof
import re

def data(name):
    return load(D/(name+'.json'))

def provenance(d):
    assert d['preserved'] and not d['release'] and d['runtime']==runtime_receipt()
    for v in [d['script'],d['base'],*d['source'].values(),*d.get('inputs',[]),*d.get('files',{}).values()]:
        read(v)

def fits():
    d=data('stops')
    provenance(d)
    assert d['files']==refs9()
    r,p,s,i=proof(d,[35,24,22,29])
    assert [len(g['controls']) for g in d['groups']]==[19,19,14,16]
    for g in d['groups']:
        assert set(g['controls'])=={v['id'] for v in g['native_boolean_ledger'] if not g['expect_empty'][v['label']]}
    for sign in ('-1','1'):
        assert r['pilot pass '+sign] and not r['pilot stop '+sign]
        for k in ('bearing1','bearing2'):
            assert not r['offset '+k+sign]
    for k,cap in [('bearing1','keeper-in'),('bearing2','keeper-out')]:
        assert not r['inner stop '+k] and not p['opposite stop '+k]
        for t in ('inner','outer'):assert not r['spacer stop '+t+k]
        for t in ('frame','frame-coupon',cap):assert not p[k+' obstructed '+t]
    assert all(r['slide '+k] for k in ('bearing1','bearing2','inner','outer'))
    assert all(p['full float '+k] for k in ('frame','frame-coupon','keeper-in','keeper-out'))
    assert p['opposite full float']
    assert all(s[k] for k in ('no added material','confined to seats','coupon extra','coupon missing',
                              'bounded','entry 89','entry 104','entry 123.8'))
    assert not any(s[k] for k in ('undersized 95','undersized 117','material removed'))
    assert all(i['installed '+k]for k in ('bearing1','bearing2','inner','outer','frame','frame-coupon',
                                         'keeper-in','keeper-out','nut','key','wheel-center','liner_contact'))
    assert i['opposite receiver'] and not any(i[k]for k in ('inboard shoulder','wrong lead','lock stop'))
    assert data('failed-union/build')['status']=='failed'
    for item in load(K7/'bindings.json'):read(item)
    print('110 K9 native operations, 68 positive controls. Prior K7 pins verified.')

def native(name,n,m,photos):
    d=data(name+'/views')
    provenance(d)
    b=data(name+'/reopen')
    assert d['files']==selected9() and d['status']=='replayed'
    assert b['model']==d['model'] and b['unchanged'] and b['views_match']
    assert b['runtime']==d['runtime'] and b['reopen']['error_count']==0
    with ZipFile(io.BytesIO(read(b['model'])))as z:
        doc=json.loads(z.read('model.json'))
    assert len(doc['document']['history']['features'])==n==d['features']==b['reopen']['feature_count']
    assert len(doc['views'])==m==b['reopen']['named_views']
    assert [v['name']for v in doc['views']]==d['views']
    assert [v['view']for v in b['captures']]==[d['views'][j]for j in photos]
    for v in b['captures']:read(v['photo'])
    return d,doc

def model():
    d,doc=native('review',57,29,[2,24,25,26,27,28])
    old=load(K7/'review/views.json')
    assert old['views']==d['views'][:24]
    assert {k for k,v in d['files'].items()if v!=old['files'][k]}=={'receiver'}
    with ZipFile(io.BytesIO(read(old['model'])))as z:
        prior=json.loads(z.read('model.json'))
    for now,before in zip(doc['views'],prior['views']):
        for key in ('visible_body_ids','camera','part_offsets'):assert now.get(key)==before.get(key)
    for hand in ('left','right','singles'):
        assert d[hand]==old[hand]
        for k,b in d[hand].items():
            for end in ('bbox_min','bbox_max'):
                assert math.dist(d['poses'][str(b)][end],old['poses'][str(b)][end])<.001
    for hand,sign in [('left',1),('right',-1)]:
        for k,lo,hi in [('bearing1',89,103),('bearing2',110,124),('inner',103,110),('outer',103,110)]:
            b=d['poses'][str(d[hand][k])]
            assert sorted(sign*b[end][1] for end in ('bbox_min','bbox_max'))==[lo,hi]
    assert [len(v['visible_body_ids']) for v in doc['views'][24:]]==[5,7,10,10,1]
    for end,target in [('bbox_min',-148.3),('bbox_max',148.3)]:
        assert abs(max(abs(d['poses'][str(k)][end][1]) for k in doc['views'][0]['visible_body_ids'])-abs(target))<.001
    cut,first=native('cut',60,5,[0,1,3,4])
    assert set(cut['ids'].values())==set(first['views'][0]['visible_body_ids'])
    for folder,n,m,ids in [('section',60,5,[0,1,3,4]),('journal',53,3,[1,2])]:
        receipt,pretty=native(folder,n,m,ids)
        with ZipFile(io.BytesIO(read(receipt['inputs'][0])))as z:
            src=json.loads(z.read('model.json'))
        assert src['document']['history']==pretty['document']['history']
        assert set(pretty['visibility']['hidden_sketch_names'])=={s['name']for s in pretty['sketches']}
    print('57 assembly bodies, 29 views. Section and shaft reopened. Nominal width 296.6 mm.')

def release():
    d=data('service')
    provenance(d)
    assert d['files']==refs9() and d['status']=='findings' and d['unexpected']==['-0.4 cushion_contact']
    g,=d['groups']
    assert g['controls']==list(range(11))+[34]
    assert {k for k,v in g['expect_empty'].items() if not v}=={'positive '+i['role']for i in g['imports']}|{'outward stop'}
    assert g['expect_empty']['-0.4 cushion_contact'] and g['expect_empty']['-0.15 cushion_contact']
    from verify import m3_checks
    observed=g['expect_empty']|{'-0.4 cushion_contact':False}
    m3_checks['ledger'](g|{'expect_empty':observed},35,d['files'])
    hit,=[i['result_metrics']for i in g['native_boolean_ledger'] if i['label']=='-0.4 cushion_contact']
    assert abs(hit['bbox_max'][1]-hit['bbox_min'][1]-.05)<.001
    q=data('motion')
    provenance(q)
    assert q['files']==refs9() and q['groups'][0]['controls']==[0,1,2,3,4]
    poses,=proof(q,[28])
    for shift in (-.36,-.34,-.3,-.15,0,.45):
        assert poses['fixed insert '+str(shift)] is (shift>-.36)
        for k in ('adapter ','servo ','insert moving '):assert poses[k+str(shift)]
    print('Retained uncontrolled 0.40 mm collision. Fixed cushion clear at 0.34, obstructed at 0.36.')

def plates():
    d=data('shaft/build')
    assert d['status']=='replayed' and d['params']==design() and d['runtime']==runtime_receipt()
    assert d['features']==53 and d['inputs'][1]==ref(D/'pilot9.py')
    for v in [*d['inputs'],d['model']]:read(v)
    p=data('print/plates')
    t=data('trace')
    for row in (p,t):provenance(row)
    assert p['status']=='sliced' and t['status']=='paths checked'
    assert set(d['parts'])==set(p['plates'])==set(t['parts'])=={'gauge','receiver'}
    for k,b in [('gauge',86),('receiver',56.3)]:
        part=d['parts'][k]
        assert part['pose']=='inboard down'
        for item in ('step','stl'):read(part[item])
        mesh=part['mesh']
        assert mesh['connected_components']==1 and mesh['boundary_edge_count']==mesh['nonmanifold_edge_count']==0
        r=p['plates'][k]
        validate_profile(r,part)
        q=t['parts'][k]
        assert q['geometry']['passed'] and q['project']==r['project'] and not q['toolpaths']['support_xy_moves']
        assert q['result']==assess(q['rows'],b) and q['result']['sections']==111
        assert q['result']['min_separation_mm']>.26 and q['result']['lands_per_section']==12
        if k=='gauge':
            assert q['path_sha256']==r['path_sha256'] and q['toolpaths']==r['toolpaths']
        else:
            assert q['path_sha256']!=r['path_sha256']
            counts=dict(r['toolpaths']['positive_xy_moves_by_feature'])
            counts['Floating vertical shell']-=7
            assert q['toolpaths']==r['toolpaths']|dict(positive_xy_moves_by_feature=counts)
    print('Two single closed meshes, 222 toolpath sections. Receiver re-slice has seven fewer floating shell moves.')

def package():
    r=issue()
    assert r==data('register') and not r['powered'] and not r['release']
    assert r['totals']['gauge_and_spacers']=='24.19' and r['totals']['02-bearing-fit']=='16.11'
    assert r['totals']['trial']['grams']=='234.60' and r['totals']['vehicle']['grams']=='1055.59'
    pack(r)
    print('21 projects verified. Disconnected bench only.')

def files():
    for file in ('README.md','review.html'):
        for link in re.findall(r'\]\(([^)]+)\)|src="([^"]+)"',(D/file).read_text(encoding='utf8')):
            name=''.join(link)
            if not name.startswith('https://'):assert (D/name).is_file(),name
    pins=data('bindings')
    for item in pins:read(item)
    allfiles=[f for folder in (D,D.parent/'roller-k8')for f in folder.rglob('*')if f.is_file()and '__pycache__' not in f.parts]
    assert {v['path']for v in pins}=={f.relative_to(ROOT).as_posix() for f in allfiles if f!=D/'bindings.json'}
    assert sum(f.stat().st_size for f in allfiles)<64*1024**2

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    fits()
    release()
    model()
    plates()
    package()
    files()
