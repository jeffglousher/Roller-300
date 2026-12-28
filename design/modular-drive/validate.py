"""Offline, read-only cross-check for the M2 review. Requires the carried development checkout."""
from common import *
from check import catalog, GROUPS
from plates import parts
import gzip, lzma, ast

def evidence(row):
    p=ROOT/row['path']
    if p.exists():return read(row)
    for ext,op in [('.gz',gzip.decompress),('.xz',lzma.decompress)]:
        f=Path(str(p)+ext)
        if f.exists():
            data=op(f.read_bytes())
            assert sha(data)==row['sha256'] and len(data)==row['bytes']
            return data
    raise AssertionError(p)

def check_plate(row,src,flags):
    assert row['source_sha256']==src['stl']['sha256'] and row['orientation']==src['pose']
    assert row['status']=='zero-support slice' and row['enable_support']=='0'
    assert row['returncode']==0 and row['geometry']['passed'] and not row['warnings']
    assert row['toolpaths']['support_xy_moves']==0 and row['toolpaths']['flagged_layers']==flags
    assert row['estimate_g']>0 and row['estimate_s']>0 and 'X2D 0.4' in row['process']['printer_settings_id']

def plate_set():
    physical=parts(GROUPS[:3]+['retained'])
    inventory={}
    for f,names in [('plates-a.json','hub receiver'),('plates-frame.json','donor-servo-adapter inboard-bearing-cap short-inner short-outer'),
                    ('solid90/results.json','carrier spine'),('final-bridge/results.json','bridge'),('final-wheel/results.json','wheel tread rim-ring')]:
        rows=load(HERE/f)['plates']
        for k in names.split():
            src=physical[k]
            d=rows[k]
            layer={'donor-servo-adapter':19,'receiver':92,'wheel':172}.get(k)
            check_plate(d,src,{'Overhang wall':[layer]} if layer else {})
            read(src['stl'])
            read(src['step'])
            inventory[k]=dict(step=src['step'],stl=src['stl'],pose=src['pose'],plate=f,
                              material='TPU' if k=='tread' else 'PETG',grams=d['estimate_g'],seconds=d['estimate_s'],
                              walls=int(d['process']['wall_loops']),flags=d['toolpaths']['flagged_layers'],
                              one_drive=1,both_drives=1 if k=='spine' else 2)
    assert len(inventory)==12 and inventory.keys()==physical.keys()
    coupons=parts(['coupons'])
    rows=load(HERE/'receiving.json')['plates']
    assert len(rows)==10 and rows.keys()==coupons.keys()
    for name,v in rows.items():check_plate(v,coupons[name],{})
    return inventory

def check_ledger(c,expected):
    ledger=c['native_boolean_ledger']
    assert len(c['checks'])==len(ledger)==expected and c['controls']
    assert sorted(v['id']for v in c['checks'].values())==list(range(expected))
    for i,row in enumerate(ledger):
        k=row['label']
        test=c['checks'][k]
        assert test['id']==i==row['id']
        assert row['source_body_id']!=row['scratch_body_id']
        assert row['operation'] in ('cut','intersect')
        assert test['passed']==(test['expect_empty']==row['empty_native_topology'])
        if i in c['controls']:assert test['passed']
        counts=row['native_topology_counts']
        assert (counts['faces']==counts['edges']==0)==row['empty_native_topology']
        assert (row['result_metrics']['triangle_count']==0)==row['empty_native_topology']
    for k in c['imports']:
        assert k['payload_sha256']==k['file']['sha256']
    return [k for k,t in c['checks'].items() if not t['passed']]

def main():
    assert __debug__
    for f in HERE.rglob('*.py'):ast.parse(f.read_text(encoding='utf8'))
    with zipfile.ZipFile(HERE/'source-versions.zip') as z:
        byhash={sha(z.read(n)) for n in z.namelist()}
        assert len(z.namelist())==26 and z.testzip() is None
    for row in load(HERE/'source-index.json'):read(row)
    for f in HERE.glob('*/build.json'):
        d=load(f)
        for source in d['inputs']:
            if source['path'].endswith('.py'):assert source['sha256'] in byhash,source
            else:read(source)
        if f.parent.name in ['wheel-b','wheel-e','rotor-a']:
            assert d['status']=='failed' and d['error']
        else:
            assert d['status']=='replayed'
            read(d['model'])
        for v in d['parts'].values():
            evidence(v['step'])
            if 'mesh'in v:
                evidence(v['stl'])
                m=v['mesh']
                assert m['connected_components']==1 and m['boundary_edge_count']==m['nonmanifold_edge_count']==0
    current=catalog()
    for v in current.values():read(v)
    a=load(HERE/'M2/assembly.json')
    assert a['status']=='replayed' and a['inputs']==current and a['sources']==sources()
    assert a['runtime']['payloads_verified']==64 and digest(CUP)==CUP_HASH
    assert a['runtime']['executable_sha256']=='17136cf287522ecc3183d5a01847f4797110fee88faa7c64b0ce7d21bfbd39e7'
    assert a['script']['sha256'] in byhash
    read(a['model'])
    with zipfile.ZipFile(ROOT/a['model']['path'])as z:doc=json.loads(z.read('model.json'))
    with zipfile.ZipFile(CUP)as z:original=json.loads(z.read('model.json'))
    assert len(doc['document']['history']['features'])==a['features']==406
    assert len(doc['views'])==18 and original['views']==doc['views'][:9]
    assert [v['name']for v in doc['views']]==a['views']
    assert set(a['left'])==set(a['right']) and len(a['left'])==38
    allids={a['spine'],*a['left'].values(),*a['right'].values()}
    assert len(allids)==77 and allids==set(doc['views'][9]['visible_body_ids'])==set(map(int,a['poses']))
    assert not allids.intersection(doc['visibility']['hidden_body_ids'])
    assert len(doc['visibility']['hidden_sketch_names'])==len(original['sketches'])
    extents=[v[f'bbox_{op}'][1]*sign for v in a['poses'].values() for op,sign in [('max',1),('min',-1)]]
    assert abs(max(extents)-148.3)<.001 and abs(a['width']-296.6)<.001
    for k,i in a['left'].items():
        j=a['right'][k]
        for name,other in [('min','max'),('max','min')]:
            assert abs(a['poses'][str(i)]['bbox_'+name][1]+a['poses'][str(j)]['bbox_'+other][1])<.001,k
    assert 2*(148.3+.30+.15+.40+.35+.20)<=299.8
    for rev in ['M1','M2']:
        d=load(HERE/rev/'review/desktop.json')
        assert d['unchanged'] and d['replay']['views_match'] and not d['replay']['error_count']
        assert d['model']==load(HERE/rev/'assembly.json')['model']
        read(d['model'])
        for x in d['captures']:read(x['file'])
    tray=['L cartridge path vs tray','R cartridge path vs tray']
    effective=0
    for file,counts,failed,take in [
         ('fit-a.json',[61,71,81,36,33],['no centre screw obstruction of pull',*tray,'L motor path vs cradle','R motor path vs cradle'],[3,4]),
         ('fit-b.json',[61,71,90],tray,[0,1]),('resolved.json',[90],[],[0]),('tools.json',[50,84,32],[],[0,1,2]),
         ('alignment.json',[48],['X0.22 Z0 vs receiver'],[]),('gauge.json',[49],[],[0])]:
        d=load(HERE/file)
        assert d['protected']==a['sources'] and d['runtime']==a['runtime'] and d['sources_preserved'] and not d['release']
        assert d['script']['sha256'] in byhash
        assert d['status']==('findings' if failed else 'screen passed')
        assert len(counts)==len(d['contexts'])
        actual=[]
        for i,c in enumerate(d['contexts']):
            actual+=check_ledger(c,counts[i])
            if i in take:
                effective+=counts[i]
                for row in c['imports']:
                    k=row['role']
                    if k in current:
                        # Frame A and B have different STEP export headers. Compare complete geometry data.
                        early=read(d['inputs'][k])
                        assert sha(early)==row['payload_sha256']
                        assert early.split(b'DATA;',1)[1]==read(current[k]).split(b'DATA;',1)[1],k
        assert actual==d['findings']==failed
    assert effective==506
    assert plate_set()==load(HERE/'print-register.json')
    bound=load(HERE/'bindings.json')
    assert len(bound)>=25 and len({row['path'] for row in bound})==len(bound)
    for row in bound:read(row)
    print('M2 validated: 406 features, 18 views, 77 installed bodies, 506 selected native checks including controls, 12 build parts and 10 coupons. Physical release HOLD.')

if __name__=='__main__':main()
