"""Fail closed on missing variants, swapped geometries, support moves or failed controls."""
from inventory import *
from verify import proof
from material_check import verify_materials
from package_kit import check
import re

def data(name):return load(K/(name+'.json'))

def model():
    a=data('K3/views')
    f=a['model']
    read(f)
    assert a['status']=='replayed' and a['preserved'] and not a['release']
    assert a['runtime']==runtime_receipt()
    b=data('K3/reopen')
    assert b['model']==f and b['runtime']==a['runtime']and b['unchanged'] and b['views_match']
    assert b['reopen']['error_count']==0 and len(b['captures'])==3
    for item in b['captures']:read(item['photo'])
    with zipfile.ZipFile(ROOT/f['path'])as z:doc=json.loads(z.read('model.json'))
    assert [i['name']for i in doc['views']]==a['views']
    assert len(doc['document']['history']['features'])==a['features']==55
    v=[set(i['visible_body_ids'])for i in doc['views']]
    assert list(map(len,v))==[53,1,21,12,21,10,20,21,39,1,7]
    l,h,s=a['left'],a['right'],a['singles']
    assert set(l)==set(h)and len(l)==26
    assert v[0]==set(l.values())|set(h.values())|{s['frame']}
    assert v[1]=={s['frame']}and v[9]=={s['frame-coupon']}
    assert v[2]=={b for k,b in l.items()if k.split('.')[0]not in ('wheel','trim','rim-ring','tread_contact')}|{s['frame-coupon'],s['wheel-center']}
    assert v[2]==v[4]==v[7] and v[6]==v[2]-{l['axle']}
    assert v[10]=={l[k]for k in ('trim.0','trim.1','trim.2','trim.3','wheel','rim-ring','tread_contact')}
    poses=a['poses']
    assert set(poses)=={str(k)for k in v[0]|v[2]}
    width=max(poses[str(i)]['bbox_max'][1]for i in v[0])-min(poses[str(i)]['bbox_min'][1]for i in v[0])
    assert abs(width-296.60)<.001
    for hand,sign in [(l,1),(h,-1)]:
        for k,n in [('saddle',4),('strap',2),('trim',4)]:
            assert len([name for name in hand if name.startswith(k+'.')])==n
            for i in range(n):
                p=poses[str(hand[k+'.'+str(i)])]
                lo,hi=p['bbox_min'],p['bbox_max']
                if k!='trim':
                    x,y=locations(k)[i]
                    assert all(abs((lo[j]+hi[j])/2-t*sign)<.001 for j,t in enumerate((x,y)))
                    assert abs(lo[2]-(stations[k][3]-19.2))<.001
                else:
                    assert abs((hi[1] if sign==1 else -lo[1])-148)<.001
    return a

def screens():
    ops=controls=0
    for name,counts,expected in [('revision',[16,32,46],[9,16,18]),('mounting',[14,31,41,73],[8,19,10,12]),
                                 ('final',[56,44,39],[13,22,18])]:
        d=data(name)
        assert d['source']==source() and d['runtime']==runtime_receipt() and not d['release']
        assert d['files']==(installed('relief') if name=='revision' else installed('relief','rim-b'))
        for row in [*d['files'].values(),*d['inputs'],*d['source'].values(),d['script'],d['base']]:read(row)
        extra={}
        if name=='revision':extra={'previous':installed()['frame']}
        if name=='mounting':
            extra={k:v['step']for k,v in data('station/build')['parts'].items()}|{'previous-center':m5.selected()['wheel-center']}
            assert d['gauge']==extra
        assert [len(g['controls'])for g in d['groups']]==expected
        checks=proof(d|dict(files=d['files']|extra),counts)
        if name=='revision':
            old,joint,loading=checks
            assert not old['initial collision']and old['revised cradle']and old['only removes material']
            assert joint['missing'] and joint['excess'] and not joint['reject excess float']
            for k in ('case','driver','races','rotor','tie'):
                for hand in ('open ','half ','opposite '):assert loading[hand+k]
        if name=='mounting':
            sample,guide,strap,saddle=checks
            assert sample['same drive section'] and sample['outboard of driver']
            assert guide['pilot vs bare tie'] and not guide['locked rejects']
            for count,q in ((2,strap),(4,saddle)):
                assert not q['negative depth control'] and not q['wrong flats'] and not q['misaligned bolt']
                for i in range(count):
                    for motion in ('top entry','bolt','nut entry'):
                        for side in ('half','full','mirror'):assert q[str(i)+' '+motion+' '+side]
        if name=='final':
            rim,center,pull=checks
            for i in range(4):
                for k in ('nut','top','trim'):
                    for target in ('rim-ring','wheel','tread_contact'):assert rim[str(i)+' '+k+' '+target]
            assert not rim['reject nut through shoulder']and not rim['reject head through floor']
            assert center['exact center']and center['complete center'] and center['drop mirror']
            assert pull['mirror'] and not pull['overrun'] and pull['encloses wheel']
        controls+=sum(expected)
        ops+=sum(counts)
    for k,failures in [('fit',['frame vs cradle']),('rolling',[str(i)+' nut wheel'for i in range(4)])]:
        t=data(k)
        assert t['status']=='findings' and t['unexpected']==failures
        assert [i['label']for g in t['groups']for i in g['native_boolean_ledger']if i['empty_native_topology']!=g['expect_empty'][i['label']]]==failures
    print(ops,'selected native operations including',controls,'controls. Five earlier conflicts retained separately.')

def inventory():
    r=issue()
    assert r==data('register') and not r['release'] and not r['powered']
    assert r['totals']['trial']['grams']=='223.16' and r['totals']['vehicle']['grams']=='1038.39'
    assert r['totals']['first_gauge_g']=='4.10'
    for k,n,q in [('screw',6,20),('nut',6,20),('washer',6,12),('axle',1,2),('bearing',2,4)]:
        assert (r['hardware'][k]['trial'],r['hardware'][k]['vehicle'])==(n,q)
    assert r['hardware']['screw']['remaining_if_full_kit']==0
    for name in ('mounts','half','relief','station','rim','rim-b'):
        d=data(name+'/build')
        assert d['status']=='replayed' and d['runtime']==runtime_receipt()
        for f in [*d['inputs'],d['model']]:read(f)
        for p in d['parts'].values():
            read(p['step'])
            if 'stl'in p:
                read(p['stl'])
                m=p['mesh']
                assert m['connected_components']==1 and m['boundary_edge_count']==m['nonmanifold_edge_count']==0
    receipts=data('material-check')
    for v in [*r['printed'].values(),*r['gauges'].values()]:
        p=json.loads(read(v['slice']))['plates'][Path(v['project']['path']).stem]
        validate_profile(p,v)
        saved=receipts['plates'][v['archive_member']]
        assert saved['toolpaths']==p['toolpaths'] and saved['seconds']==p['estimate_s']
    assert {k for k,v in r['printed'].items() if v['filament_id']=='GFU02'}=={'cushion','liner','tread'}
    assert r['totals']['trial']['TPU']=='3.26' and r['totals']['vehicle']['TPU']=='119.72'
    check(ARCHIVE)
    verify_materials(receipts)
    print('K3 mechanical inventory reconciled. Physical release HOLD.')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    model()
    inventory()
    screens()
    for f in K.glob('*.md'):
        for url in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf8')):
            assert url.startswith('https://')or (K/url).is_file(),url
    if (K/'bindings.json').exists():
        for item in data('bindings'):read(item)
    assert sum(p.stat().st_size for p in K.rglob('*') if p.is_file())<=32*1024**2
