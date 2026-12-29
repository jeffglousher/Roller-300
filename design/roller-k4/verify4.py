"""Reread selected K4 evidence. A passing digital audit grants no physical approval."""
import re
from register4 import *
from verify import proof
from helix import study
def data(name):return load(D/(name+'.json'))

def model():
    r=data('release-study/views')
    assert r['files']==selected4() and r['preserved'] and r['status']=='replayed'
    assert r['runtime']==runtime_receipt()
    b=data('release-study/reopen')
    assert b['model']==r['model'] and b['views_match'] and b['unchanged']
    assert b['runtime']==r['runtime'] and b['reopen']['error_count']==0
    assert b['reopen']['feature_count']==57 and b['reopen']['named_views']==16
    for v in [r['script'],r['base'],*r['files'].values(),*r['source'].values()]:read(v)
    with ZipFile(io.BytesIO(read(r['model'])))as z:doc=json.loads(z.read('model.json'))
    assert len(doc['document']['history']['features'])==r['features']==57
    assert [v['name']for v in doc['views']]==r['views']
    assert r['views'][:11]==load(K/'K3/views.json')['views']
    assert [p['view'] for p in b['captures']]==[r['views'][i]for i in (0,2,11,12,13,14,15)]
    for p in b['captures']:read(p['photo'])
    ids=[set(v['visible_body_ids'])for v in doc['views']]
    assert list(map(len,ids))==[55,1,22,13,22,10,20,22,41,1,7,5,5,2,3,1]
    l,h,s=r['left'],r['right'],r['singles']
    assert set(l)==set(h) and len(l)==27 and not {'liner','axle','tread'}&set(l)
    assert ids[0]==set(l.values())|set(h.values())|{s['frame']}
    assert ids[2]=={v for k,v in l.items()if k.split('.')[0]not in ('trim','wheel','rim-ring','tread_contact')}|{s['wheel-center'],s['frame-coupon']}
    assert ids[6]==ids[2]-{l['key'],l['nut']}
    assert ids[11]==ids[12]=={l[k]for k in ('receiver','liner_contact','nut','key')}|{s['wheel-center']}
    assert ids[15]=={l['key']}
    poses=r['poses']
    assert set(poses)=={str(k)for k in ids[0]|ids[2]}
    for hand,sgn in [(l,1),(h,-1)]:
        def outside(id):return sgn*poses[str(id)]['bbox_max' if sgn==1 else 'bbox_min'][1]
        assert abs(max(map(outside,ids[0]))-148.30)<.001
        for k,end in [('key',147.9),('receiver',144.7),('nut',145.1),('wheel',140.3)]:
            assert abs(outside(hand[k])-end)<.001
    print('57 bodies, 16 views, 296.6 mm nominal')

def inspect_screen(d,counts,controls):
    assert d['files']==selected4() and not d['release']
    assert d['runtime']==runtime_receipt()
    for v in [d['script'],d['base'],*d['source'].values(),*d['inputs']]:read(v)
    assert [len(g['controls'])for g in d['groups']]==controls
    return proof(d,counts)

def screens():
    key,t=inspect_screen(data('retention'),[27,13],[14,4])
    for i in (-1,1):
        assert not key['key stops '+str(i)] and not key['wheel stops '+str(i)]
    assert not key['pull caught'] and not key['flange seated'] and not key['head seated']
    assert all(key['pin entry '+k]for k in ('wheel','wheel-center','nut'))
    assert key['nut movement wheel'] and key['fits cover'] and key['key/wheel']
    assert all(t['helical '+str(i)]for i in (0,.25,.5,.75,1,3.125,5.5,5.95,6.25))
    assert not t['straight pull blocked'] and not t['wrong phase']
    dock,guide,lift,pull=inspect_screen(data('fit4'),[21,24,17,43],[10,12,9,20])
    assert dock['square pass'] and dock['liner pass'] and dock['overrun .30'] and not dock['reject overrun 1.1']
    assert guide['pilot vs receiver'] and not guide['old pilot rejected']
    assert lift['mirror'] and lift['exact center'] and lift['complete center'] and lift['drop bound key']
    assert pull['mirror'] and not pull['overrun'] and all(pull['encloses '+k]for k in ('nut','key','wheel'))
    stop,alt=inspect_screen(data('indexing'),[4,13],[3,7])
    assert stop['index 4'] and not stop['index 5']
    assert alt['alternate fit'] and alt['alternate back'] and alt['alternate ahead'] and not alt['alternate locked']
    assert all(alt['pick clearance '+k] for k in ('nut','key','wheel')) and not alt['reject deep pick']
    d=data('pilot-fit')
    assert d['files']=={'pilot':data('pilot/build')['parts']['pilot']['step']}
    assert d['runtime']==runtime_receipt() and not d['release']
    for v in [d['script'],*d['inputs']]:read(v)
    trial,=proof(d,[5])
    assert len(d['groups'][0]['controls'])==4
    assert trial['pilot contained'] and not trial['reject eccentric'] and not trial['reject early']
    print('167 topology operations, 83 controls')

def plates():
    for name in ('lock','drive-b','hub','gauges','pilot'):
        b=data(name+'/build')
        assert b['status']=='replayed' and b['params']==T and b['runtime']==runtime_receipt()
        for v in [b['model'],*b['inputs']]:read(v)
        for k,v in b['parts'].items():
            read(v['step'])
            if 'stl'in v:
                read(v['stl'])
                m=v['mesh']
                assert m['connected_components']==1 and m['boundary_edge_count']==m['nonmanifold_edge_count']==0
    for f in ('print/plates','gauge-print/plates','pilot-print/plates'):
        b=data(f)
        for v in [b['script'],b['base'],*b['inputs']]:read(v)
        assert b['status']=='sliced' and b['preserved'] and b['runtime']==runtime_receipt()
        for k,p in b['plates'].items():
            assert not p['toolpaths']['support_xy_moves'] and p['geometry']['passed'] and not p['warnings']
    r=issue()
    assert r==data('register') and not r['release'] and not r['powered'] and 'axle' not in r['hardware']
    assert r['totals']['trial']['grams']=='273.60' and r['totals']['vehicle']['grams']=='1100.35'
    assert r['totals']['01-key']=='3.97' and r['totals']['02-thread']=='8.90'
    for name in PRODUCTION:
        assert r['printed'][name]['revision']=='K4'
    pack(r)
    print('24 zero-support projects including 11 K4 projects')

def main():
    model()
    screens()
    plates()
    assert study()==data('flanks')
    for link in re.findall(r'\]\(([^)]+)\)',(D/'README.md').read_text(encoding='utf8')):
        assert link.startswith('https://') or (D/link).is_file(),link
    for item in data('bindings'):read(item)
    assert sum(p.stat().st_size for p in D.rglob('*')if p.is_file())<88*1024**2
    print('Digital checks passed. Hold for disconnected physical trials.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    main()
