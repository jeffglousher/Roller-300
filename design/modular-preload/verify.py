"""Source and geometry checks on saved M4 evidence. Never initiates live CAD or slicing."""
from register import *
from collections import Counter
import lzma

def data(name):
    return load(OUT/(name+'.json'))

def require_project(r):
    assert r['preserved'] and not r['release']
    confirm(r)
    if 'library' in r:read(r['library'])

def proof(r,counts):
    assert r['status']=='screen passed' and r['preserved'] and not r['unexpected']
    inputs=dict(r['files'])
    if 'sample'in r:
        assert r['sample']==partset('receiving')['wheel-end']['step']
        inputs['sample']=r['sample']
    if 'references'in r:
        assert r['references']=={k:dict(sha256=sha(raw))for k,raw in m3_checks['surrounding']()}
        inputs.update(r['references'])
    assert len(r['groups'])==len(counts)
    for g,n in zip(r['groups'],counts):
        m3_checks['ledger'](g,n,inputs)
        rows=g['native_boolean_ledger']
        assert len(set(g['controls']))==len(g['controls']) and all(0<=i<n for i in g['controls'])
        for src in g['imports']:
            k=src['role']
            label='journal sample' if k=='sample' else k
            ctrl,=[x for x in rows if x['label']=='positive '+label]
            assert ctrl['id']in g['controls'] and ctrl['source_body_id']==ctrl['tool_body_id']==src['body_id']
    return [g['expect_empty']for g in r['groups']]

def check_screens():
    n=0
    results=[]
    for name,counts in [('coupling',[33,45,20]),('wheelpath',[15,48]),('axial',[39,41]),
                        ('float',[34]),('service',[81])]:
        r=data(name)
        require_project(r)
        results.extend(proof(r,counts))
        n+=sum(counts)
    drive,pull,rotate,cover,path,wheel,tire,end,service=results
    for side in ('left','right'):
        assert pull[side+' seated pull nominal'] and end[side+' float at contact']
        for k in ('receiver','axle'):
            assert pull[side+' rigid pull '+k] and end[side+' float offset '+k]
        assert not pull[side+' reject 3mm offset']
        for k in ('spine','tray','cradle','battery envelope','hood'):
            for op in ('motor','cartridge','outside'):assert service[side+' '+op+' vs '+k]
    for label in ('donor/cushion_contact','cushion_contact/receiver','liner_contact/receiver'):
        assert drive[label]
    assert wheel['wheel/liner_contact'] and tire['wheel/tread_contact']
    for t in ('-0.1','0.1'):
        for k in ('donor','cushion_contact','liner_contact','output'):
            assert not drive['twist '+k+' '+t]
        assert not wheel['wheel engagement '+t] and not tire['tread reversal '+t]
    assert cover['complete wheel contained'] and not path['reject short seat']
    assert wheel['0.30 tenon depth reserve'] and not wheel['1.10 tenon bottom']
    assert all(wheel[k+' access']for k in ('tool','washer','stem'))
    assert tire['tire slide']
    for i in range(6):
        assert pull['head key '+str(i)] and tire['driver '+str(i)] and tire['nut '+str(i)]
    return n

def installed(r,a,reg):
    assert a['status']=='reopened' and a['assembly']==ref(OUT/'M4/views.json')
    assert r['model']==a['model']==reg['model'] and r['files']==a['files']
    poses=a['poses']
    assert len(poses)==67 and all(p['triangle_count']>0 for p in poses.values())
    assert set(map(int,poses))==set(r['left'].values())|set(r['right'].values())|{r['spine']}
    expected=Counter(v['assembly_role']for k,v in reg['printed'].items()if k!='spine')
    for k,v in reg['hardware_sets'].items():
        if k=='bearing':expected.update(['bearing1','bearing2'])
        else:expected[k]+=v['one_drive']
    for side,sgn,bound in [('left',1,'bbox_max'),('right',-1,'bbox_min')]:
        assert Counter(k.split('.')[0]for k in r[side])==expected
        assert abs(max(sgn*v[bound][1]for v in poses.values())-148.3)<.001
    assert abs(a['width']-296.6)<.001 and a['width']+2*(.3+.15+.4+.35+.2)<299.8

def cad_checks(reg):
    cad=m3_checks['cad']
    for folder,n in zip(groups+['receiving','land'],[116,47,132,334,61,3]):
        r=data(folder+'/build')
        assert r['sources']==sources() and r['status']=='replayed' and not r['release']
        assert r['runtime']==runtime_receipt() and r['features']==n
        for row in r['inputs']:read(row)
        for v in r['parts'].values():read(v['step'])
        cad(r['model'],n,1)
    for folder,opened,n,views,photos in [('M4','desktop',437,38,4),('joint-detail','reopen',60,3,3)]:
        r=data(folder+'/views')
        a=data(folder+'/'+opened)
        assert a['views_match'] and a['unchanged'] and a['model']==r['model']
        assert r['runtime']==a['runtime']==runtime_receipt() and r['features']==n
        assert a['reopen']['feature_count']==n and a['reopen']['named_views']==views and a['reopen']['error_count']==0
        d=cad(a['model'],n,views)
        assert len(a['captures'])==photos
        for i in a['captures']:
            assert i['view'] in [v['name']for v in d['views']]
            read(i['photo'])
        if folder=='M4':
            require_project(a)
            installed(r,a,reg)
            assert d['views'][:28]==cad(a['m3'],411,28)['views']
            assert set(d['views'][28]['visible_body_ids'])==set(map(int,a['poses']))
            assert r['views']==[v['name']for v in d['views']]
            for k in ('previous','first','script'):read(r[k])
        else:
            require_project(r)
            assert r['status']=='replayed' and r['sample']==partset('receiving')['wheel-end']['step']
    for old in ('wheel-a','wheel-b','wheel-c'):
        v=data(old+'/build')['parts']['wheel']
        for kind in ('step','stl'):
            raw=lzma.decompress((ROOT/(v[kind]['path']+'.xz')).read_bytes())
            assert len(raw)==v[kind]['bytes'] and sha(raw)==v[kind]['sha256']

def printed(reg):
    assert reg==build() and not reg['release']
    assert reg['totals']['both_drives']==dict(pieces=25,grams='1729.06',PETG='1595.88',TPU='133.18')
    assert reg['totals']['one_drive']==dict(pieces=13,grams='948.62',PETG='882.03',TPU='66.59')
    assert reg['totals']['bench_including_coupons_g']=='73.16'
    layers=data('layers')
    require_project(layers)
    expected={'wheel':[29,172],'donor-servo-adapter':[19],'receiver':[82]}
    assert set(layers['slices'])==set(expected) and layers['status']=='localized'
    for k,v in reg['printed'].items():
        assert v['flags']==({'Overhang wall':expected[k]}if k in expected else {})
        if k in expected:
            d=layers['slices'][k]
            assert d['source']==v['stl'] and d['pose']==v['pose']
            assert [b['layer']for b in d['bands']if b['feature']=='Overhang wall']==expected[k]
    for k,v in reg['samples_only'].items():
        assert v['flags']==({'Overhang wall':[30]}if k=='washer-land'else {})
    # Necessary free volume only. Proves no elastic, friction or durability properties.
    for c,diff in [(6,23.53),(8,5.29)]:
        def area(r):return 4*c*c+8*c*r+math.pi*r*r
        free=area(3.55)-area(.9)-4*5*.6
        assert abs((area(3.5)-area(1)-free)*7.6-diff)<.01

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run with assertions enabled')
    reg=data('register')
    printed(reg)
    cad_checks(reg)
    n=check_screens()
    for v in data('bindings'):read(v)
    assert sum(p.stat().st_size for p in OUT.rglob('*')if p.is_file())<=32*1024**2
    print('M4 passed',n,'recorded operations including controls, 38 views, 67 installed bodies, 13 print types and 4 samples. Physical release HOLD.')
