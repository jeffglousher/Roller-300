"""Reread selected K7 evidence. A passing digital audit grants no physical approval."""
import re
from register7 import *
from verify import proof
from pinchecks7 import refs
from service7 import sources7
from helix7 import study
import travel7
def data(name):return load(D/(name+'.json'))

def model():
    r=data('review/views')
    assert r['files']==selected7() and r['preserved'] and r['status']=='replayed'
    assert r['runtime']==runtime_receipt()
    b=data('review/reopen')
    assert b['model']==r['model'] and b['views_match'] and b['unchanged']
    assert b['runtime']==r['runtime'] and b['reopen']['error_count']==0
    assert b['reopen']['feature_count']==57 and b['reopen']['named_views']==24
    for v in [r['script'],r['base'],*r['files'].values(),*r['source'].values()]:read(v)
    with ZipFile(io.BytesIO(read(r['model'])))as z:doc=json.loads(z.read('model.json'))
    assert len(doc['document']['history']['features'])==r['features']==57
    assert [v['name']for v in doc['views']]==r['views']
    assert r['views'][:20]==load(K6/'review/views.json')['views']
    assert [p['view'] for p in b['captures']]==[r['views'][i]for i in (0,2,5,11,13,20,21,22,23)]
    for p in b['captures']:read(p['photo'])
    ids=[set(v['visible_body_ids'])for v in doc['views']]
    assert list(map(len,ids))==[55,1,22,13,22,10,20,22,41,1,7,5,5,2,2,1,2,3,2,2,1,5,9,3]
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
    prior=load(K6/'review/views.json')
    assert ids[20]=={l['receiver']} and ids[21]==ids[11]
    assert ids[23]=={l['nut'],l['liner_contact'],s['wheel-center']}
    changed={'key','nut','liner','liner_contact','wheel','wheel-center','receiver'}
    assert {k for k in r['files'] if r['files'][k]!=prior['files'].get(k)}==changed|{'thread'}
    assert 'thread' not in l and 'thread' not in h and 'thread' not in s
    for name in ('left','right','singles'):
        for k,b in r[name].items():
            a=poses[str(b)]
            if k not in changed:
                before=prior['poses'][str(prior[name][k])]
                for p in ('bbox_min','bbox_max'):
                    assert math.dist(a[p],before[p])<.001
            elif k=='key':
                ends=([-25.1,142.4,118.2],[24,145.6,127.8]) if name=='left' else ([-24,-145.6,118.2],[25.1,-142.4,127.8])
                assert math.dist(a['bbox_min'],ends[0])<.001 and math.dist(a['bbox_max'],ends[1])<.001
    print('57 bodies, 24 views, 296.6 mm nominal')


def screens():
    d=data('pin-fit')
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
    assert travel7.check()==data('travel')
    print('67 native operations, 37 nonempty controls, closed travel checked')

def evidence(name,files,counts,controls):
    d=data(name)
    assert d['files']==files and d['runtime']==runtime_receipt() and not d['release']
    for v in [d['script'],d['base'],*d['source'].values(),*d['inputs'],*d['files'].values()]:read(v)
    assert [len(g['controls']) for g in d['groups']]==controls
    for g in d['groups']:
        assert set(g['controls'])=={v['id'] for v in g['native_boolean_ledger'] if not g['expect_empty'][v['label']]}
    return proof(d,counts)

def axle():
    t,j,m=evidence('axial',selected7(),[24,39,31],[8,22,13])
    # Preserve the rejected expectation. Its identical extra-angle pose must clear again.
    first=data('phase')
    assert first['status']=='findings' and first['unexpected']==['phase 30']
    assert first['preserved'] and first['runtime']==runtime_receipt()
    assert first['files']=={k:parts7()[k]['step']for k in ('thread','nut')}
    original=first['groups'][0]
    assert not original['expect_empty']['phase 30']
    assert next(x for x in original['native_boolean_ledger']if x['label']=='phase 30')['empty_native_topology']
    assert t['clock 14'] and t['clock 30'] and not t['clock 48'] and not t['clock -14']
    assert all(t[k+str(n)]for k in ('lead ','sleeve ')for n in (.125,.5,1,2.25,3.125,5.5))
    assert not any(t[k]for k in ('wrong hand','flange hit','straight pull'))
    assert t['receiver/nut'] and t['wheel-center/nut']
    assert all(j[k]for k in ('drive contained','aligned socket','aligned sleeve','tip inside','wheel-center/bearing2',
        'donor/receiver','cushion_contact/receiver','receiver/wheel-center','wheel-center/liner_contact','receiver/liner_contact'))
    assert not any(j[k]for k in ('drive 1','drive -1','socket 1','socket -1','outer land','inner land','liner blocked by bearing'))
    assert all(m['bearing stroke '+k]for k in ('frame','frame-coupon','keeper-in','keeper-out','bearing1','bearing2','inner','outer'))
    assert m['mirror hub'] and m['journal bound'] and m['drop contains'] and m['drop opposite'] and not m['reject oversize']
    print('94 native hub checks, 43 controls')

def lift_survey():
    # Preserve both the initial expectation and the extra clearance found at 0.10.
    d=data('float')
    assert d['status']=='findings' and d['unexpected']==['lift 10']
    assert d['files']==selected7() and d['preserved'] and not d['release']
    assert d['runtime']==runtime_receipt()
    for v in [d['script'],d['base'],*d['source'].values(),*d['inputs'],*d['files'].values()]:read(v)
    g,=d['groups']
    assert g['controls']==[0,1,2]
    expected={'positive '+k:False for k in ('receiver','nut','key')}
    for n in (0,5,10,15,20,25,35):
        expected['lift '+str(n)]=n<=5
        if n in (20,35):expected['pin '+str(n)]=n==20
    assert g['expect_empty']==expected
    for src in g['imports']:
        c,=[i for i in g['native_boolean_ledger'] if i['label']=='positive '+src['role']]
        assert c['source_body_id']==c['tool_body_id']==src['body_id']
    # Compare raw topology to the recorded observation without modifying the survey.
    from verify import m3_checks
    observed=expected|{'lift 10':True}
    m3_checks['ledger'](g|{'expect_empty':observed},12,d['files'])

def locked_play():
    d=data('play')
    assert d['files']==selected7() and d['runtime']==runtime_receipt() and not d['release']
    for v in [d['script'],d['base'],*d['source'].values(),*d['inputs'],*d['files'].values()]:read(v)
    q,=proof(d,[20])
    assert d['groups'][0]['controls']==[0,1,2,4,6,16,18,19]
    assert q['post 1.55'] and not q['post 1.8']
    assert q['flange 0.75'] and not q['flange 0.95']
    assert not q['outer stop']
    for n in (0,.1,.12,.15,.18,.2):
        assert q['pin '+str(n)] and q['thread '+str(n)] is (n<.15)
    print('12 survey and 20 locked play checks. 0.12 mm clears, 0.15 interferes at 2.3 degrees.')

def service():
    a,l,p=evidence('service',sources7(),[13,19,45],[8,10,21])
    assert a['receiver identical'] and a['stub identical'] and a['stub/nut'] and not a['seated']
    assert l['exact center'] and l['complete center'] and l['mirror'] and not l['reject oversized shoulder']
    assert p['mirror'] and not p['overrun']
    assert all(p['encloses '+k] for k in ('wheel-center','wheel','key','nut','liner_contact','tread_contact','trim','rim-ring'))
    assert all(p['travel '+k]for k in ('frame','frame-coupon','keeper-in','keeper-out','bearing1','bearing2','inner','outer'))
    print('77 native trial and service checks, 39 controls')

def plates():
    for name in ('core','drive','hub','sample','pin'):
        built=data(name+'/build')
        assert built['status']=='replayed' and built['params']==spec() and built['runtime']==runtime_receipt()
        for v in [built['model'],*built['inputs']]:read(v)
        for role,v in built['parts'].items():
            read(v['step'])
            if role=='liner_contact':assert 'stl'not in v
            else:
                read(v['stl'])
                mesh=v['mesh']
                assert mesh['connected_components']==1 and mesh['boundary_edge_count']==mesh['nonmanifold_edge_count']==0
    assert set(data('print/plates')['plates'])==set(REVISED)
    for k,p in data('print/plates')['plates'].items():
        validate_profile(p,parts7()[k])
    b=data('pin/build')
    assert b['status']=='replayed' and b['params']==spec() and b['runtime']==runtime_receipt()
    for v in [b['model'],*b['inputs']]:read(v)
    part=parts7()['key']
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
                assert new.read(k)==old.read(k).replace(b'Roller-300 K7 key',b'Roller-300 K7 split pin')
    t=d['toolpaths']
    assert not t['support_xy_moves'] and not d['warnings']
    assert not {'Brim','Bridge','Internal bridge'}&set(t['positive_xy_moves_by_feature'])
    assert sum(t['positive_xy_moves_by_feature'].values())==d['slot']['all_extruding_xy_moves']==2071
    assert t['layers']==len(d['slot']['layers'])==16
    assert all(q['upper'] and q['lower'] and q['min_half_gap']>1.10 for q in d['slot']['layers'])
    r=issue()
    assert r==data('register') and not r['release'] and not r['powered']
    assert r['totals']['trial']['grams']=='234.66' and r['totals']['vehicle']['grams']=='1055.71'
    assert r['totals']['01-hub-fit']=='32.24' and r['lock_trial_seconds']==6537
    assert r['printed']['key']['grams']=='0.8' and r['printed']['key']['revision']=='K7'
    pack(r)
    print('16 split layers, 20 projects including seven revised plates')

def main():
    model()
    screens()
    axle()
    lift_survey()
    locked_play()
    service()
    plates()
    f=study()
    assert f==data('flanks') and min(f['lower_radial_bound_mm'],f['clocking_bound_mm'],f['plus30_bound'])>.1
    for link in re.findall(r'\]\(([^)]+)\)',(D/'README.md').read_text(encoding='utf8')):
        assert (D/link).is_file(),link
    for link in re.findall(r'src="([^"]+)"',(D/'review.html').read_text(encoding='utf8')):
        assert (D/link).is_file(),link
    items=data('bindings')
    for item in items:read(item)
    paths={p.relative_to(ROOT).as_posix() for p in D.rglob('*') if p.is_file() and p.name!='bindings.json' and '__pycache__' not in p.parts}
    assert paths=={i['path'] for i in items if i['path'].startswith('design/roller-k7/')}
    assert sum(p.stat().st_size for p in D.rglob('*')if p.is_file())<64*1024**2
    print('Digital checks passed. Disconnected bench only.')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    main()
