"""Reread selected K6 evidence. A passing digital audit grants no physical approval."""
import re
from register6 import *
from verify import proof
from paths6 import refs
import travel6
def data(name):return load(D/(name+'.json'))

def model():
    r=data('review/views')
    assert r['files']==selected6() and r['preserved'] and r['status']=='replayed'
    assert r['runtime']==runtime_receipt()
    b=data('review/reopen')
    assert b['model']==r['model'] and b['views_match'] and b['unchanged']
    assert b['runtime']==r['runtime'] and b['reopen']['error_count']==0
    assert b['reopen']['feature_count']==57 and b['reopen']['named_views']==20
    for v in [r['script'],r['base'],*r['files'].values(),*r['source'].values()]:read(v)
    with ZipFile(io.BytesIO(read(r['model'])))as z:doc=json.loads(z.read('model.json'))
    assert len(doc['document']['history']['features'])==r['features']==57
    assert [v['name']for v in doc['views']]==r['views']
    assert r['views'][:11]==load(K/'K3/views.json')['views']
    assert [p['view'] for p in b['captures']]==[r['views'][i]for i in (2,11,12,14,15,16,18,19)]
    for p in b['captures']:read(p['photo'])
    ids=[set(v['visible_body_ids'])for v in doc['views']]
    assert list(map(len,ids))==[55,1,22,13,22,10,20,22,41,1,7,5,5,2,2,1,2,3,2,2]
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
        for k,end in [('key',145.6),('receiver',147.9),('nut',147.9),('wheel',140.3)]:
            assert abs(outside(hand[k])-end)<.001
    assert ids[18]==ids[19]==ids[14]=={l['key'],l['nut']}
    prior=load(K5/'review/views.json')
    assert {k for k in r['files'] if r['files'][k]!=prior['files'][k]}=={'key'}
    for name in ('left','right','singles'):
        for k,b in r[name].items():
            a=poses[str(b)]
            if k!='key':
                before=prior['poses'][str(prior[name][k])]
                for p in ('bbox_min','bbox_max'):
                    assert math.dist(a[p],before[p])<.001
            else:
                ends=([-20.1,142.4,118.2],[19,145.6,127.8]) if name=='left' else ([-19,-145.6,118.2],[20.1,-142.4,127.8])
                assert math.dist(a['bbox_min'],ends[0])<.001 and math.dist(a['bbox_max'],ends[1])<.001
    print('57 bodies, 20 views, 296.6 mm nominal')


def screens():
    d=data('fits')
    assert d['files']==refs() and not d['release'] and d['runtime']==runtime_receipt()
    for v in [d['script'],d['base'],*d['source'].values(),*d['inputs'],*d['files'].values()]:read(v)
    pin,access=proof(d,[40,27])
    assert [len(g['controls'])for g in d['groups']]==[26,11]
    for g in d['groups']:
        assert set(g['controls'])=={v['id'] for v in g['native_boolean_ledger'] if not g['expect_empty'][v['label']]}
    for k in ('nut','receiver','stub','wheel-center'):
        assert pin['key/'+k] and pin['blade stroke '+k]
    for k in ('nut','receiver'):
        assert pin['fully out '+k] and not pin['uncompressed entry '+k]
    for i in ['0','1']:
        assert pin['jaw reach '+i] and pin['jaw web '+i]
        assert not pin['jaw purchase '+i] and not pin['overlong jaw '+i]
    for side in ('-1','1'):
        assert not any(pin[k+side] for k in ('catch ','nut stop ','post stop '))
    assert not any(pin[k] for k in ('head stop','rigid pull','too high','too low'))
    assert all(access['trim '+str(i)]for i in range(4))
    assert all(access['access '+k]for k in ('frame','frame-coupon','wheel','rim-ring','tread_contact'))
    assert all(access[k]for k in ('other side','spin contained','spin opposite','spin frame',
                                   'spin wheel','contains pin','contains withdrawn'))
    assert not access['too small'] and not access['web control']
    assert travel6.check()==data('travel')
    print('67 native operations, 37 nonempty controls, closed travel checked')

def plates():
    b=data('pin/build')
    assert b['status']=='replayed' and b['params']==definition() and b['runtime']==runtime_receipt()
    for v in [b['model'],*b['inputs']]:read(v)
    part=pin6()
    m=part['mesh']
    assert part['pose']=='outboard down'
    assert m['connected_components']==1 and m['boundary_edge_count']==m['nonmanifold_edge_count']==0
    src=data('print/plates')
    assert src['preserved'] and src['status']=='sliced'
    base=src['plates']['key']
    validate_profile(base,part)
    d=data('flat/slice')
    for report in [src,d]:
        assert report['runtime']==runtime_receipt() and not report['release']
        for v in [report['script'],report['base'],*report['inputs']]:read(v)
    assert d['preserved'] and d['status']=='zero-support slice' and d['geometry']['passed']
    assert d['geometry']==base['geometry'] and base['orientation']==part['pose']
    assert d['applied']==base['applied']|dict(brim_type='no_brim',brim_width='0')
    assert (d['engine'],d['exe'])==(src['engine'],src['exe'])
    with ZipFile(io.BytesIO(read(d['project'])))as new,ZipFile(io.BytesIO(read(base['project'])))as old:
        assert old.namelist()==new.namelist()
        for k in old.namelist():
            if k==CONFIG:
                assert json.loads(new.read(k))==json.loads(old.read(k))|dict(brim_type='no_brim',brim_width='0')
            else:
                assert new.read(k)==old.read(k).replace(b'Roller-300 K6 key',b'Roller-300 K6 split pin')
    t=d['toolpaths']
    assert not t['support_xy_moves'] and not d['warnings']
    assert not {'Brim','Bridge','Internal bridge'}&set(t['positive_xy_moves_by_feature'])
    assert sum(t['positive_xy_moves_by_feature'].values())==d['slot']['all_extruding_xy_moves']==1967
    assert t['layers']==len(d['slot']['layers'])==16
    assert all(q['upper'] and q['lower'] and q['min_half_gap']>1.10 for q in d['slot']['layers'])
    r=issue()
    assert r==data('register') and not r['release'] and not r['powered']
    assert r['totals']['trial']['grams']=='237.17' and r['totals']['vehicle']['grams']=='1064.15'
    assert r['totals']['01-cross-lock']=='14.12' and r['lock_trial_seconds']==3717
    assert r['printed']['key']['grams']=='0.63' and r['printed']['key']['revision']=='K6'
    pack(r)
    print('16 split layers, 21 projects, only the pin changed')

def main():
    model()
    screens()
    plates()
    for link in re.findall(r'\]\(([^)]+)\)',(D/'README.md').read_text(encoding='utf8')):
        assert (D/link).is_file(),link
    for item in data('bindings'):read(item)
    assert sum(p.stat().st_size for p in D.rglob('*')if p.is_file())<16*1024**2
    print('Digital checks passed. Disconnected bench only.')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    main()
