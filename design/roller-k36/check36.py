"""Read-only checks for the K36 wheel evidence and its exact K35 assembly."""
import base64
import re
from audit36 import *
from check34 import confirm_scan


def check_fit(result,counts,expected):
    assert result['runtime']==V['runtime']
    for ref in [result['script'],*result['files'].values()]:
        k.read(ref)
    assert result['status']==('findings' if expected else 'completed')
    flags=[]
    for group,(count,controls) in zip(result['groups'],counts,strict=True):
        assert group['source_metrics_preserved']
        for x in group['imports']:
            assert x['file']in result['files'].values()
        rows=group['native_boolean_ledger']
        assert len(rows)==len(group['expect_empty'])==len({x['label'] for x in rows})==count
        assert len(set(group['controls']))==controls
        for i,row in enumerate(rows):
            assert i==row['id']
            empty=row['empty_native_topology']
            m=row['result_metrics']
            assert empty==(m['triangle_count']==0)==(m['vertex_count']==0)==(row['native_topology_counts']['faces']==0)
            if empty!=group['expect_empty'][row['label']]:
                flags.append(row['label'])
            if i in group['controls']:assert not empty
    assert flags==expected
    if 'findings' in result or expected:
        assert result['findings']==flags


def verify():
    assert __debug__
    part=wheel()
    build=k.load(W/'wheel.json')
    doc=k.native(build['model'])
    assert len(doc['views'])==3 and len(doc['document']['history']['features'])==build['features']==16
    m=part['mesh']
    assert m['connected_components']==1 and not m['nonmanifold_edge_count'] and not m['boundary_edge_count']
    assert m['bbox_min_mm'][0]==-123 and m['bbox_max_mm'][0]==123
    v=k.load(F/'views.json')
    scan=k.load(F/'scan.json')
    r=k.load(F/'reopen.json')
    assert v['source']==V['model'] and v['model']==r['model']==scan['model']
    assert v['files']==dict(wheel=part['step'])
    assert scan['views']==k.ref(F/'views.json') and scan['script']==v['script']==k.ref(D/'review36.py')
    assert V['runtime']==v['runtime']==scan['runtime']==r['runtime']
    assert r['views_match'] and r['unchanged'] and not r['reopen']['error_count']
    orig=k.native(V['model'])
    doc=k.native(v['model'])
    assert len(doc['views'])==r['reopen']['named_views']==70 and doc['views'][:66]==orig['views']
    assert len(doc['body_features'])==r['reopen']['feature_count']==54
    assert [i for i,(a,b)in enumerate(zip(doc['body_features'],orig['body_features'],strict=True),1) if a!=b]==[53]
    assert base64.b64decode(doc['body_features'][52]['data_base64'])==k.read(part['step'])
    for capture,view in zip(r['captures'],doc['views'][66:],strict=True):
        assert capture['view']==view['name']
        k.read(capture['photo'])
    pos={int(i):p for i,p in v['metrics'].items()}
    assert set(pos)==set(V['active'])==set(doc['views'][66]['visible_body_ids'])
    assert all(pos[i]==V['metrics'][str(i)] for i in pos.keys()-{53,54})
    for n in (53,54):
        p=pos[n]
        assert p['bbox_min'][0]==-123 and p['bbox_max'][0]==123
    assert abs(max(p['bbox_max'][1] for p in pos.values())-min(p['bbox_min'][1]for p in pos.values())-295.8)<.001
    confirm_scan(scan,pos)
    s=k.load(D/'service.json')
    o=k.load(D/'order.json')
    k.read(o['method'])
    assert s['files']==o['files'] and s['housing_source']==V['model']
    assert s['files']['bare']==part['step'] and s['files']['wheel-center']==CENTER
    assert V['files']['frame']==s['files']['frame'] and V['files']['lid']==s['files']['cap']
    check_fit(s,[(53,22)],['vertical lift near cap','vertical lift far cap'])
    check_fit(o,[(14,9),(29,13)],[])
    for side in ('left','right'):
        assert o['groups'][0]['expect_empty'][side+' actual wheel up 14 hits seated lid']==False
    print('Native replay, 666 pairs, 96 service operations and the two excluded lift routes verified')
    a=k.load(PLATE/'audit.json')
    for f in a['files']:k.read(f)
    assert k.ref(PROJECT)in a['files'] and a['source_error_mm']<.0001 and a['geometry']['passed']
    st=a['stats']
    assert st==k.load(D/'trials/faces.json') and st['settings']==SETTINGS and st['stl']==part['stl']
    assert st['tenths']==EXPECTED and st['peak_mm']<20 and st['margin_mm']>4.9
    assert st['engine']==pack.engine()
    with ZipFile(PROJECT)as z:
        assert z.testzip()is None and z.read(PROFILE)==HEIGHTS
        assert not any(n.endswith('.gcode') for n in z.namelist())
        conf=json.loads(z.read(pack.CONF))
        assert all(conf[n]==v for n,v in (check25.SETTINGS|SETTINGS).items())
    row,=k.load(PLATE/'slice.json')['sliced_plates']
    assert not row['warning_message'] and len(row['objects'])==1
    assert row['filaments'][0]['total_used_g']==st['grams'] and abs(row['total_predication']-st['seconds'])<1
    assert abs(a['inertia']['deposited_g']-st['grams'])<.01
    p=a['paths']
    assert [p[n]for n in ('full_rim_layers','checked_spoke_edges','four_flat_layers','solid_collar_layers')]==[52,832,36,33]
    for trial in (D/'trials').glob('*.json'):
        data=k.load(trial)
        assert data['engine']==st['engine'] and data['stl']==part['stl'] and data['tenths']==EXPECTED
        if 'modifier' in data:k.read(data['modifier'])
    print('Plate, geometry, fill, mass and evidence verified')
    for url in re.findall(r'\]\(([^)]*)\)',(D/'README.md').read_text(encoding='utf8')):
        assert (D/url.split('#')[0]).exists(),url


if __name__=='__main__':verify()
