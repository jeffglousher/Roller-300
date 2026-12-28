"""Offline verification, including evidence inherited from the unmodified M4."""
from fixture import *
from verify import proof, m3_checks, plate
from decimal import Decimal
from collections import Counter
import re

def get(name):
    return load(BENCH/(name+'.json'))

def common(r):
    assert r['preserved'] and not r['release']
    preserve(r)
    if 'stock'in r:
        assert r['stock']==stock()
        for v in r['stock'].values():read(v)

def report():
    base=load(OUT/'register.json')
    rows={k:{field:v[field]for field in ('material','pose','step','stl','plate','field','grams','seconds',
                       'flags','assembly_role','installed_step')}for k,v in base['printed'].items()
          if k not in ('wheel','rim-ring','tread')}
    p=get('stub/plate')
    common(p)
    assert p['status']=='sliced'
    dense=load(WORK/'dense.json')
    assert all(dense[k]==p[k]for k in ('exe','engine'))
    src=part()
    v=p['plate']
    rows['stub']=dict(material='PETG',pose=src['pose'],step=src['step'],stl=src['stl'],
        plate=ref(BENCH/'stub/plate.json'),field='plate',grams=v['estimate_g'],seconds=v['estimate_s'],
        flags=v['toolpaths']['flagged_layers'],assembly_role='stub',installed_step=src['step'])
    for k,v in rows.items():
        read(v['step'])
        tpu=k in ('cushion','liner')
        assert v['material']==('TPU'if tpu else 'PETG')
        assert v['installed_step']==case_files()[v['assembly_role']+('_contact' if tpu else '')]
        if tpu:assert v['installed_step']!=v['step']
        mesh=mesh_review(read(v['stl']))
        assert mesh['connected_components']==1 and not mesh['boundary_edge_count'] and not mesh['nonmanifold_edge_count']
        if k=='stub':assert mesh==src['mesh']
        row=json.loads(read(v['plate']))
        for field in v['field'].split('.'):row=row[field]
        role='tread' if tpu else k
        plate(row,role,v,90,dense['M3']['tread' if tpu else 'wheel'])
        layers={'donor-servo-adapter':19,'receiver':82,'stub':29}
        assert row['toolpaths']['flagged_layers']==v['flags']==({'Overhang wall':[layers[k]]}if k in layers else {})
        assert v['grams']==row['estimate_g'] and v['seconds']==row['estimate_s']
        v['quantity']=1
    grams={m:sum(Decimal(str(v['grams'])) for v in rows.values()if v['material']==m)for m in ('PETG','TPU')}
    total=sum(grams.values())
    seconds=sum(v['seconds']for v in rows.values())
    assert len(rows)==11 and total==Decimal('500.87') and seconds==45825
    hardware={k:dict(quantity=v['one_drive'],description=v['description'])for k,v in base['hardware_sets'].items()if k!='trim'}
    return dict(release=False,powered=False,trial='left drive only',source=ref(OUT/'register.json'),
        model=ref(BENCH/'P1/Roller-300-P1.limo'),printed=rows,hardware_sets=hardware,
        fixture_references={k:dict(quantity=len(layout().get(k,[0])),step=v) for k,v in stock().items()},
        required_separately=['anchorage and underside clearance','secured protective enclosure','validated bench supply, tester and independent cutoff'],
        totals=dict(grams=str(total),PETG=str(grams['PETG']),TPU=str(grams['TPU']),seconds=seconds,
            saved_g=str(Decimal(base['totals']['one_drive']['grams'])-total)))

def assembly(r,reg):
    common(r)
    assert r['status']=='replayed' and r['model']==reg['model'] and r['features']==33
    d=m3_checks['cad'](r['model'],33,7)
    check=get('P1/reopen')
    assert check['unchanged'] and check['views_match'] and check['model']==r['model']
    assert check['runtime']==r['runtime'] and check['reopen']['error_count']==0
    assert check['reopen']['feature_count']==33 and check['reopen']['named_views']==7
    assert len(check['captures'])==5
    for pic in check['captures']:
        assert pic['view']in r['views']
        read(pic['photo'])
    ids=r['ids']
    assert len(ids)==len(set(ids.values()))==33 and set(ids)==set(r['poses'])
    assert [v['name']for v in d['views']]==r['views']
    assert set(d['views'][0]['visible_body_ids'])==set(ids.values())
    chosen={k:b for k,b in ids.items()if k.split('.')[0]not in r['stock']}
    assert len(chosen)==26 and set(d['views'][1]['visible_body_ids'])==set(chosen.values())
    expected=Counter()
    for v in reg['printed'].values():
        expected[v['assembly_role']+('_contact'if v['material']=='TPU'else '')]+=v['quantity']
    for k,v in reg['hardware_sets'].items():
        if k=='bearing':
            assert v['quantity']==2
            expected.update(['bearing1','bearing2'])
        else:expected[k]+=v['quantity']
    for k,v in reg['fixture_references'].items():expected[k]+=v['quantity']
    assert Counter(k.split('.')[0]for k in ids)==expected
    # Use semantic part names, never carry native IDs between documents.
    old=load(OUT/'M4/views.json')
    poses=load(OUT/'M4/desktop.json')['poses']
    for name,b in ids.items():
        p=r['poses'][name]
        assert p['id']==b and p['triangle_count']>0
        if name not in chosen or name=='stub':continue
        key=name.removesuffix('_contact')
        other=poses[str(old['spine']if key=='spine'else old['left'][key])]
        for field in ('bbox_min','bbox_max'):
            assert all(abs(i-j)<.001 for i,j in zip(p[field],other[field])),key

def screens():
    for name,n in [('stub',36),('stock',57)]:
        r=get(name+'/build')
        assert r['runtime']==runtime_receipt() and r['sources']==sources() and r['features']==n
        assert r['status']=='replayed' and not r['release']
        for v in r['inputs']:read(v)
        m3_checks['cad'](r['model'],n,1)
    all_checks=[]
    ctrl=0
    for name,counts in [('fit',[44,6]),('fixture-fit',[78]),('servo-fit',[42])]:
        r=get(name)
        common(r)
        if name=='fit':
            assert r['extra']==dict(wheel=files()['wheel'])
            read(r['extra']['wheel'])
        mapped=r['files']|r.get('stock',{})|r.get('extra',{})
        all_checks.extend(proof(r|dict(files=mapped),counts))
        ctrl+=sum(len(g['controls'])for g in r['groups'])
    assert ctrl==69
    stub,compare,base,servo=all_checks
    assert compare['all stub material present'] and compare['nothing missing from center']
    assert stub['stub contained'] and stub['land backed'] and not stub['reject 0.1 overtravel']
    for k in ('bearing1','bearing2','cap','carrier','capbolt','inner','outer'):assert stub['sweep vs '+k]
    assert not base['reject flat seating'] and not base['reject strap below rail']
    for i in range(4):assert base['button '+str(i)] and base['underside '+str(i)]
    for k in ('as drawn','fully seated'):
        assert not servo[k+' intentional interference'] and servo[k+' confined to spline']
        for key in (' rigid',' bolt',' contact',' rigid at float',' at outward float'):assert servo[k+key]
    assert not servo['case clash exceeds spline'] and servo['no case rub']
    assert servo['head entry'] and not servo['larger head rejected']
    return sum(map(len,all_checks))

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions must be enabled')
    reg=report()
    if sys.argv[1:]==['--write-register']:
        path=BENCH/'register.json'
        assert not path.exists()
        save(path,reg)
        print(reg['totals'])
    else:
        assert not sys.argv[1:] and reg==get('register')
        assembly(get('P1/views'),reg)
        assert screens()==170
        for row in get('bindings'):read(row)
        for path in BENCH.glob('*.md'):
            for url in re.findall(r'\]\(([^)]+)\)',path.read_text(encoding='utf8')):
                assert url.startswith('https://') or (BENCH/url).is_file(),url
        assert sum(p.stat().st_size for p in BENCH.rglob('*')if p.is_file())<8*1024**2
        print('P1 matches M4. 170 native operations including 69 controls, 7 views, 11 print types. No power or hardware release.')
