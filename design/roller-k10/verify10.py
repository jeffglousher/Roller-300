"""Recheck preserved K10 results. Run with py -B and assertions enabled."""
from register10 import *
from verify import proof
from travel10 import calculate

def data(k):return load(D/(k+'.json'))
def preserved(d):
    assert d['preserved'] and d['runtime']==runtime_receipt() and not d['release']
    for row in [d['script'],d['base'],*d['inputs'],*d['source'].values(),*d.get('files',{}).values()]:read(row)

def screen(n,sizes,counts):
    d=data(n+'-proof')
    preserved(d)
    files=refs10()|{'old-'+k:selected7()[k]for k in ('receiver','nut')}
    if n=='push':
        files={k:files[k]for k in ('tool','nut','coupon','key')}|{'closed':ref(D/'bench/squeeze-proxy.step')}
    assert files==d['files'] and [len(g['controls']) for g in d['groups']]==counts
    results=proof(d,sizes)
    for g in d['groups']:
        assert set(g['controls'])=={v['id']for v in g['native_boolean_ledger']
                                    if not g['expect_empty'][v['label']] and v['label']!='thread 0.15'}
    return results

def locks():
    pin,reach=screen('lock',[45,30],[25,12])
    for k in ('nut','coupon','stub','receiver','wheel-center'):
        assert pin['key/'+k] and pin['fork '+k] and pin['stroke '+k]
    for s in ('-1','1'):assert not any(pin[k+s]for k in ('catch ','nut stop ','post stop '))
    assert not any(pin[k]for k in ('rigid pull','fork closes','fork overrun','head stop'))
    assert pin['fork open'] and pin['tool covered 2.4'] and pin['tool covered -12']
    assert all(reach[k]for k in ('other side','inside spin','spin wheel','spin frame','spin opposite',
                   'tool bound 2.4','tool bound -12','key bound 52.0','access wheel','access frame-coupon'))
    q,=screen('push',[24],[8])
    assert q['covers tool'] and not q['tool catches open'] and q['thumb clearance']
    for j in ('nut','coupon'):
        for n in (PUSH,11,23,34,45,STROKE):assert q[j+str(n)]
    t=data('travel')
    assert t==calculate() and t['leg']>=2.4 and t['tip']>=2 and t['closed']<8.1 and t['minimum_slot']>.6
    assert t['return_margin']>.23 and t['engaged_at_push']>.85 and t['fork_to_nut']>=.5

def fits():
    a,p,c,b=screen('stack',[37,23,17,13],[19,18,10,8])
    assert c['coupon extra'] and c['coupon missing'] and c['coupon/nut']
    assert c['nut subset'] and c['receiver subset'] and c['nut confined'] and c['receiver confined']
    assert b['receiver identical'] and b['stub identical'] and not b['seated']
    for k in ('bearing1','bearing2','inner'):
        assert a['slide '+k]
        for sign in ('-1','1'):assert a['free '+k+sign] and not a['reject '+k+sign]
        if k!='inner':assert not a['stop '+k] and not a['spacer '+k] and not p['opposite stop '+k]
    assert p['opposite full float'] and a['bounded']
    assert all(p['full float '+k] for k in ('frame','frame-coupon','keeper-in','keeper-out'))
    assert data('fit-proof')['status']=='incomplete'
    # The prior run of the same four groups preceded a script rename. Retain as history only.
    old=data('bearing-proof')
    assert old['script']['sha256']==digest(D/'paths10.py')
    assert [g['expect_empty']for g in old['groups']]==[a,p,c,b]

def drive():
    t,j,m,h,w,s,q=screen('drive',[24,37,29,19,43,28,20],[8,21,12,10,20,5,8])
    assert all(t['lead '+str(u)]and t['sleeve '+str(u)]for u in (.125,.5,1,2.25,3.125,5.5))
    assert not t['wrong hand'] and not t['straight pull'] and t['receiver/nut']
    assert j['aligned sleeve'] and j['aligned socket'] and j['tip inside']
    assert m['drop contains'] and m['mirror hub'] and m['drop opposite']
    assert h['mirror'] and h['exact center'] and h['complete center'] and w['mirror'] and not w['overrun']
    assert all(w['travel '+k]for k in ('frame','frame-coupon','inner','keeper-in','keeper-out','bearing1','bearing2'))
    assert not s['fixed insert -0.36'] and s['fixed insert -0.34'] and s['fixed insert 0.45']
    assert q['thread 0.12'] and not q['thread 0.15'] and q['pin 0.12']
    assert q['flange 0.75'] and not q['flange 0.95'] and q['post 1.55'] and not q['post 1.8']
    f=data('flanks')
    assert f['script']==ref(D/'thread10.py') and f['files']=={k:parts10()[k]['stl']for k in ('nut','receiver')}
    assert f['bins']==1440 and f['lower_radial_bound_mm']>.19 and f['clocking_bound_mm']>.19
    assert f['outer_triangle_lower']-f['shaft_max']>.28

def doc(v):
    with ZipFile(io.BytesIO(read(v['model'])))as f:return json.loads(f.read('model.json'))
def native(n,num,views,shots):
    v=data(n+'/views')
    preserved(v)
    a=data(n+'/reopen')
    assert a['views_match'] and a['unchanged'] and a['model']==v['model'] and a['runtime']==v['runtime']
    assert v['status']=='replayed' and a['reopen']['error_count']==0
    model=doc(v)
    assert len(model['document']['history']['features'])==v['features']==num==a['reopen']['feature_count']
    assert [s['name']for s in model['views']]==v['views'] and len(v['views'])==views==a['reopen']['named_views']
    assert [i['view']for i in a['captures']]==[v['views'][i]for i in shots]
    for i in a['captures']:read(i['photo'])
    return v,model['views']
def models():
    v,views=native('review',55,29,[0,2,15,18,24,27,28])
    cut,_=native('section',55,5,[0,1,3,4])
    assert v['files']==cut['files']==selected10() and 'outer'not in v['files'] and len(v['poses'])==55
    old=load(K9/'review/views.json')
    assert old['views']==v['views']
    mapping={old[hand][k]:b for hand in ('left','right','singles')for k,b in v[hand].items()}
    assert len(mapping)==55 and len(views[0]['visible_body_ids'])==53
    for a,b in zip(doc(old)['views'],views):
        assert a['camera']==b['camera']
        assert [mapping[i]for i in a['visible_body_ids'] if i in mapping]==b['visible_body_ids']
        assert [i|dict(body_id=mapping[i['body_id']])for i in a.get('part_offsets',[])if i['body_id']in mapping]==b.get('part_offsets',[])
    for hand,s in [('left',1),('right',-1)]:
        for k,l,h in [('bearing1',89,103),('inner',103,110),('bearing2',110,124),('key',142.4,145.6)]:
            p=v['poses'][str(v[hand][k])]
            assert math.dist(sorted(s*p[end][1]for end in ('bbox_min','bbox_max')),[l,h])<.001
        assert abs(max(s*v['poses'][str(i)]['bbox_max'if s==1 else 'bbox_min'][1]for i in views[0]['visible_body_ids'])-148.3)<.001
    bench,shots=native('bench',28,10,range(10))
    assert bench['files']=={k:refs10()[k]for k in bench['files']}
    assert len(bench['poses'])==18 and len(shots[0]['visible_body_ids'])==8
    for (n,layout),shot in zip((LAYOUTS|{'liner':[('liner',128,128)]}).items(),shots[7:]):
        assert [bench['ids']['print '+k]for k,x,y in layout]==shot['visible_body_ids']
        for bid,mesh in zip(shot['visible_body_ids'],data('print/plates')['plates'][n]['geometry']['normal_parts']):
            for j,end in enumerate(('bbox_min','bbox_max')):
                assert math.dist(bench['poses'][str(bid)][end],[v[j]for v in mesh['placed_xyz_bounds_mm']])<.11

def plates():
    for k in ('hub','lock'):
        a=data(k+'/build')
        assert a['status']=='replayed' and a['params']==params() and a['runtime']==runtime_receipt()
        for v in [a['model'],*a['inputs']]:read(v)
        for v in a['parts'].values():
            m=v['mesh']
            assert m['connected_components']==1 and m['boundary_edge_count']==m['nonmanifold_edge_count']==0
            read(v['step'])
            read(v['stl'])
    p=data('print/plates')
    preserved(p)
    assert p['status']=='sliced' and set(p['plates'])==set(source())|set(LAYOUTS)
    assert p['exe']==digest(slicer.INSTALL/'bambu-studio.exe') and p['engine']==digest(slicer.INSTALL/'BambuStudio.dll')
    for k,v in p['plates'].items():
        assert v['project']==ref(PR/(k+'.3mf')) and not v['warnings'] and v['geometry']['passed']
        assert v['toolpaths']['support_xy_moves']==0 and v['toolpaths']['layers']>0
        with ZipFile(PR/(k+'.3mf'))as z:
            assert not any(n.endswith('.gcode')for n in z.namelist())
            cfg=json.loads(z.read(CONF))
            assert v['applied']=={i:cfg[i]for i in v['applied']}
            assert cfg['enable_support']=='0' and cfg['wall_loops']=='4' and cfg['sparse_infill_density']=='15%'
            if k in ('tool','key'):assert cfg['brim_type']=='no_brim'
            if k=='01-release':
                for ob in ET.fromstring(z.read(META)).findall('object')[:2]:
                    assert {m.get('key'):m.get('value')for m in ob.findall('metadata')}['brim_type']=='no_brim'
        parts=v['geometry']['normal_parts']
        layout=LAYOUTS.get(k,[(k,128,128)])
        assert len(parts)==len(layout)
        for (role,x,y),m in zip(layout,parts):
            a=p['parts'][role]
            assert a['stl']==source()[role]['stl'] and a['pose']==source()[role]['pose']
            for b,c,t in zip(m['placed_xyz_bounds_mm'],a['bounds'],(x-128,y-128,0)):
                assert math.dist(b,[i+t for i in c])<.0001
            assert m['maximum_vertex_coordinate_difference_mm']<=1e-4
        if k in ('key','01-release'):
            l=v['checks']['leg_paths']
            assert len(l)==16 and all(q['upper'] and q['lower'] and 1.56<q['half_gap']<1.92 for q in l)
    b=data('bridges')
    preserved(b)
    for k,n in [('01-release',30),('02-stack',300),('stub',128),('receiver',449)]:
        row=b['rows'][k]
        assert row['project']==p['plates'][k]['project'] and row['geometry']['passed']
        assert row['roof']['layer']==n and row['roof']['crosses_center']>=22
        assert all(abs(x-i)<.45 for x,y,i,j in row['roof']['lines']if y*j<0)
    walls=data('wall-paths')
    preserved(walls)
    for k,entry in walls['rows'].items():
        assert entry['roof']==b['rows'][k]['roof'] and entry['geometry']['passed']
        assert not entry['toolpaths']['support_xy_moves']
        difference={'02-stack':3,'receiver':-5}.get(k,0)
        assert entry['changes']==({'Floating vertical shell':difference} if difference else {})
        if k in ('02-stack','receiver'):
            rows=entry['wall']
            assert len(rows)==111
            assert all(len(v)==24 and min(v)>17.21 and max(v)<17.25 and max(v)-min(v)<.019 for v in rows.values())
    r=issue()
    assert r==data('register') and not r['powered'] and not r['release']
    assert r['totals']['coupons']==dict(grams='49.68',seconds=7928,pieces=7)
    assert 'short-outer'not in r['printed'] and r['printed']['short-inner']['trial']==1
    pack(r)
def files():
    pins=data('bindings')
    for row in pins:read(row)
    assert pins==manifest()
def manifest():
    rows=[ref(p)for p in sorted(D.rglob('*'))if p.is_file() and p!=D/'bindings.json'and '__pycache__'not in p.parts]
    assert sum(q['bytes']for q in rows)<64*1024**2-65536
    return rows
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Use py -B without optimization')
    for routine in (locks,fits,drive,models,plates):
        routine()
        print(routine.__name__,'OK',flush=True)
    if sys.argv[1:]==['--seal']:
        assert not (D/'bindings.json').exists()
        save(D/'bindings.json',manifest())
    files()
    print('389 native operations including 184 controls. Coupon projects only for disconnected receiving.')
