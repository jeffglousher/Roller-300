"""Reread selected K5 evidence. A passing digital audit grants no physical approval."""
import re
from register5 import *
from verify import proof
from helix5 import study
from spring5 import path
def data(name):return load(D/(name+'.json'))

def model():
    r=data('review/views')
    assert r['files']==selected5() and r['preserved'] and r['status']=='replayed'
    assert r['runtime']==runtime_receipt()
    b=data('review/reopen')
    assert b['model']==r['model'] and b['views_match'] and b['unchanged']
    assert b['runtime']==r['runtime'] and b['reopen']['error_count']==0
    assert b['reopen']['feature_count']==57 and b['reopen']['named_views']==18
    for v in [r['script'],r['base'],*r['files'].values(),*r['source'].values()]:read(v)
    with ZipFile(io.BytesIO(read(r['model'])))as z:doc=json.loads(z.read('model.json'))
    assert len(doc['document']['history']['features'])==r['features']==57
    assert [v['name']for v in doc['views']]==r['views']
    assert r['views'][:11]==load(K/'K3/views.json')['views']
    assert [p['view'] for p in b['captures']]==[r['views'][i]for i in (0,2,11,12,13,14,15,16,17)]
    for p in b['captures']:read(p['photo'])
    ids=[set(v['visible_body_ids'])for v in doc['views']]
    assert list(map(len,ids))==[55,1,22,13,22,10,20,22,41,1,7,5,5,2,2,1,2,3]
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
    print('57 bodies, 18 views, 296.6 mm nominal')

def inspect_screen(d,counts,controls):
    assert d['files']==selected5() and not d['release']
    assert d['runtime']==runtime_receipt()
    for v in [d['script'],d['base'],*d['source'].values(),*d['inputs']]:read(v)
    assert [len(g['controls'])for g in d['groups']]==controls
    return proof(d,counts)

def screens():
    counts=[26,32,24,21,17,43,24]
    controls=[15,11,4,10,9,20,12]
    pin,reach,lead,dock,lift,pull,guide=inspect_screen(data('fits'),counts,controls)
    for i in (-1,1):
        assert not pin['nut locked '+str(i)] and not pin['post locked '+str(i)]
    for name in ('head stop','cam must lift','reject high blade','reject low blade','flanks collide','face stop'):
        assert not pin[name]
    for name in ('key/nut','key/receiver','nut/receiver','nut/wheel-center','receiver/wheel-center','key/wheel-center',
                 'clear beyond','clear beyond post','blade travel receiver','blade travel nut'):
        assert pin[name]
    assert reach['opposite'] and reach['opposite pick'] and not reach['web stop'] and not reach['push from end']
    assert all(reach['trim '+str(i)] and reach['push trim '+str(i)] for i in range(4))
    assert all(reach['pin travel '+k] and reach['push travel '+k]for k in ('frame','wheel','rim-ring','tread_contact'))
    assert not lead['wrong hand']
    assert all(lead[p+str(i)]for i in (0,.125,.5,1,2.25,3.75,4.5,5,6,7.5)for p in ('lead ','sleeve '))
    assert dock['square pass'] and dock['liner pass'] and dock['overrun .30'] and not dock['reject overrun 1.1']
    assert guide['pilot vs receiver'] and not guide['old pilot rejected']
    assert lift['mirror'] and lift['exact center'] and lift['complete center'] and lift['drop bound key']
    assert pull['mirror'] and not pull['overrun'] and all(pull['encloses '+k]for k in ('nut','key','wheel'))
    d=data('trial')
    assert d['runtime']==runtime_receipt() and not d['release']
    for v in [d['script'],d['base'],*d['source'].values(),*d['inputs']]:read(v)
    files={k:selected5()[k]for k in ('nut','key','receiver')}
    assert d['files']==files|{'thread-stud':data('bench/build')['parts']['thread-stud']['step']}
    trial,=proof(d,[12])
    assert len(d['groups'][0]['controls'])==8
    assert trial['receiver identical'] and trial['thread-stud identical']
    assert trial['key/thread-stud'] and trial['nut/thread-stud'] and not trial['seating face']
    print(sum(counts)+12,'topology operations,',sum(controls)+8,'controls')

def plates():
    for name in ('lock','hub','clip','bench'):
        b=data(name+'/build')
        assert b['status']=='replayed' and b['params']==dict(inherited=T,OD=OD,end=END,y=Y,channel=W,blade=TH,phase=PHASE,crop=CROP) and b['runtime']==runtime_receipt()
        for v in [b['model'],*b['inputs']]:read(v)
        for k,v in b['parts'].items():
            read(v['step'])
            if 'stl'in v:
                read(v['stl'])
                m=v['mesh']
                assert m['connected_components']==1 and m['boundary_edge_count']==m['nonmanifold_edge_count']==0
    for f in ('print/plates','bench-print/plates'):
        b=data(f)
        for v in [b['script'],b['base'],*b['inputs']]:read(v)
        assert b['status']=='sliced' and b['preserved'] and b['runtime']==runtime_receipt()
        for k,p in b['plates'].items():
            assert not p['toolpaths']['support_xy_moves'] and p['geometry']['passed'] and not p['warnings']
    r=issue()
    assert r==data('register') and not r['release'] and not r['powered'] and 'axle' not in r['hardware']
    assert r['totals']['trial']['grams']=='237.68' and r['totals']['vehicle']['grams']=='1065.17'
    assert r['totals']['01-cross-lock']=='14.63'
    for name in PRODUCTION:
        assert r['printed'][name]['revision']=='K5'
    pack(r)
    print('21 zero-support projects including 6 K5 projects')

def main():
    model()
    screens()
    plates()
    assert study()==data('flanks') and data('flanks')['clocking_bound_mm']>.05
    assert path()==data('spring') and data('spring')['rigid_crown_obstruction_mm']>=1
    assert data('spring')['lower_slide_gap_mm']>.25
    for link in re.findall(r'\]\(([^)]+)\)',(D/'README.md').read_text(encoding='utf8')):
        assert link.startswith('https://') or (D/link).is_file(),link
    for item in data('bindings'):read(item)
    assert sum(p.stat().st_size for p in D.rglob('*')if p.is_file())<64*1024**2
    print('Digital checks passed. Hold for disconnected physical trials.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    main()
