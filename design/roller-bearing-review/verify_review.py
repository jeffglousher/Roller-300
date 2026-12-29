"""Run with py -B. Check the actual comparison, both seat styles and the smooth coupon."""
import io,re
from check_contacts import *
from verify import proof
from pin_walls import counts
from verify9 import provenance

def checked(k):
    d=load(D/(k+'.json'))
    provenance(d)
    return d

def assembly():
    a=checked('native/views')
    b=load(D/'native/reopen.json')
    assert a['status']=='replayed' and a['files']==inputs()
    assert b['model']==a['model'] and b['runtime']==a['runtime'] and b['views_match'] and b['unchanged']
    assert b['reopen']['feature_count']==10 and b['reopen']['named_views']==13 and not b['reopen']['error_count']
    with zipfile.ZipFile(io.BytesIO(read(a['model']))) as z:
        views=json.loads(z.read('model.json'))['views']
    assert [v['name']for v in views]==a['views']==[i['view']for i in b['captures']]
    for photo in b['captures']:read(photo['photo'])
    for i,name in enumerate(('smooth','relieved')):
        roles=[name]
        for j,parts in enumerate([[],['bearing1'],['inner','outer'],['bearing2'],['wheel-center','liner_contact','nut','key']]):
            roles+=parts
            step=views[5*i+j]
            assert not step.get('part_offsets')
            assert set(step['visible_body_ids'])=={a['ids'][r]for r in roles}
    for name,lo,hi in [('bearing1',89,103),('bearing2',110,124),('inner',103,110),('outer',103,110)]:
        p=a['poses'][str(a['ids'][name])]
        assert [p['bbox_min'][1],p['bbox_max'][1]]==[lo,hi]
    print('13 native views reopened. Both shaft choices have the same spacer and bearing stations.')

def contacts():
    d=checked('contacts')
    assert d['files']==files()
    order,trial=proof(d,[29,22])
    for g,n in zip(d['groups'],(15,14)):
        assert len(g['controls'])==n
        assert set(g['controls'])=={i['id'] for i in g['native_boolean_ledger'] if not g['expect_empty'][i['label']]}
    assert not any(order[k]for k in ('gap occupied','first stop','last stop','undersize','first inner','last inner','first outer','last outer'))
    assert all(order['slide '+k] for k in ('inner','outer','bearing1','bearing2'))
    assert trial['extra'] and trial['missing']
    for name in ('smooth','relieved'):
        assert trial[name+' fits'] and not trial[name+' corners'] and trial[name+' inner'] and trial[name+' outer']
    print('51 native operations, 29 controls. Both tips clear 30.5 and obstruct 30.0.')

def print_checks():
    built=load(D/'coupon/build.json')
    assert built['status']=='replayed' and built['runtime']==runtime_receipt()
    for v in [built['model'],*built['inputs']]:read(v)
    part=built['parts']['gauge']
    read(part['step'])
    read(part['stl'])
    assert part['mesh']['connected_components']==1 and not part['mesh']['boundary_edge_count'] and not part['mesh']['nonmanifold_edge_count']
    p=checked('print/plates')['plates']['gauge']
    validate_profile(p,part)
    t=checked('trace')['parts']['gauge']
    assert p['project']==t['project'] and p['path_sha256']==t['path_sha256'] and t['geometry']['passed']
    assert p['toolpaths']==t['toolpaths'] and p['estimate_g']==16.17 and p['estimate_s']==2683
    flat=load(K9/'print/plates.json')['plates']['gauge']
    assert flat['process']==p['process'] and flat['applied']==p['applied']
    assert flat['estimate_g']==16.11
    assert len(t['rows'])==111 and all(len(row)==24 for row in t['rows'].values())
    assert max(max(q)-min(q)for q in t['rows'].values())==t['result']['spread']<.02
    pin=checked('pin')
    assert pin['path_sha256']==load(K7/'flat/slice.json')['path_sha256']
    assert counts(pin['crossings'])==pin['counts'] and len(pin['crossings'])==16
    for i,r in enumerate(pin['crossings']):
        assert all(len(s)==(3 if i in (0,15) else 4)for s in r['leg'])
        assert all(len(s)==(2 if i else 0) for s in r['near_tip'])
    print('Round coupon and 16 pin layers match retained paths. Disconnected fit only.')

def verify():
    assert __debug__
    assembly()
    contacts()
    print_checks()
    for k in ('review.html','README.md'):
        for link in re.findall(r'src="([^"]+)"|\]\(([^)]+)\)',(D/k).read_text(encoding='utf8')):
            f=''.join(link)
            if not f.startswith('https://'):assert (D/f).is_file(),f
    pins=load(D/'bindings.json')
    for v in pins:read(v)
    assert sum(f.stat().st_size for f in D.rglob('*') if f.is_file())<12*1024**2

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    verify()
