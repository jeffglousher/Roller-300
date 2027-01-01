"""Verify inherited evidence, new native cuts, assembly, trials and selected plate."""
import base64
import re
from slice35 import *
import review35 as v
import check34
from check34 import confirm_scan


def verify():
    assert __debug__
    check34.verify()
    parts=stock()
    fit=k.load(F/'fit.json')
    assert fit['status']=='verified' and fit['runtime']==B['runtime']
    assert fit['script']==k.ref(D/'fit35.py')
    for group,(role,n) in zip(fit['groups'],[('frame',24),('lid',12)],strict=True):
        build=k.load(P/(role+'.json'))
        coupon=k.native(build['model'])
        parent=k.native(PARENTS[role])
        assert coupon['views'][:-1]==parent['views']
        assert coupon['body_features'][:len(parent['body_features'])]==parent['body_features']
        assert len(coupon['document']['history']['features'])==build['features']
        part=parts[role]
        m=part['mesh']
        assert m['connected_components']==1 and not m['boundary_edge_count'] and not m['nonmanifold_edge_count']
        for field in ('bbox_min_mm','bbox_max_mm'):
            assert m[field]==STOCK[role]['mesh'][field]
        assert group['name']==role and group['source_metrics_preserved']
        refs=[part['step'],STOCK[role]['step']]
        assert [r['file']for r in group['imports']]==refs==[fit['files'][i]for i in (role,'old_'+role)]
        ledger=group['native_boolean_ledger']
        expected=group['expect_empty']
        assert len(ledger)==len(expected)==len(set(t['label'] for t in ledger))==n
        assert expected['Subset'] and not expected['Removed'] and expected['Outside '+('3' if role=='frame' else '1')]
        for r in ledger:
            m=r['result_metrics']
            assert (m['triangle_count']==0)==(m['vertex_count']==0)==r['empty_native_topology']==expected[r['label']]
            if r['id'] in group['controls']:
                assert not r['empty_native_topology']
        if role=='frame':
            for a in [0,-16.5,16.5,-17.5,17.5]:
                assert expected['Pitch '+str(a)]==(abs(a)<17)
    views=k.load(F/'views.json')
    s=k.load(F/'scan.json')
    replay=k.load(F/'reopen.json')
    assert views['source']==V['model'] and views['files']=={p:t['step'] for p,t in parts.items()}
    assert views['model']==replay['model']==s['model'] and s['views']==k.ref(F/'views.json')
    assert views['script']==s['script']==k.ref(D/'review35.py')
    assert views['runtime']==replay['runtime']==s['runtime']==B['runtime']
    assert replay['views_match'] and replay['unchanged'] and not replay['reopen']['error_count']
    doc=k.native(views['model'])
    orig=k.native(views['source'])
    assert doc['views'][:62]==orig['views'] and len(doc['views'])==replay['reopen']['named_views']==66
    assert len(doc['body_features'])==replay['reopen']['feature_count']==54
    assert set(doc['views'][63]['visible_body_ids'])=={31,32,33}
    assert set(doc['views'][62]['visible_body_ids'])==v.A
    assert [i for i,(p,q)in enumerate(zip(doc['body_features'],orig['body_features'],strict=True),1)if p!=q]==[31,32]
    for j,role in [(30,'frame'),(31,'lid')]:
        assert base64.b64decode(doc['body_features'][j]['data_base64'])==k.read(parts[role]['step'])
    for photo,view in zip(replay['captures'],doc['views'][62:],strict=True):
        assert photo['view']==view['name']
        k.read(photo['photo'])
    poses={int(i):p for i,p in views['metrics'].items()}
    assert set(poses)==v.A
    assert all(poses[i]==V['metrics'][str(i)]for i in v.A-{31,32,33})
    confirm_scan(s,poses)
    for patch in [dict(restored=False),dict(hits=[]),dict(rows=s['rows'][:-1]+s['rows'][:1])]:
        try:
            confirm_scan(s|patch,poses)
        except AssertionError:
            continue
        raise AssertionError('bad scan accepted')
    print('Native part and assembly, unchanged drives, scan accounting and rejections verified')
    audit=k.load(A/'audit.json')
    for ref in audit['files']:
        k.read(ref)
    assert audit['files'][0]==k.ref(PROJECT)
    report=k.load(A/'slice.json')
    assert not report['return_code'] and report['wall_loops']==1 and report['sparse_infill_density']==4
    plate,=report['sliced_plates']
    assert not plate['warning_message'] and abs(plate['filaments'][0]['total_used_g']-audit['grams'])<.01
    assert audit['bed_margin_mm']>1.25 and audit['geometry']['passed']
    for row,(label,role,*_)in zip(audit['geometry']['normal_parts'],LAYOUT,strict=True):
        assert row['name']==label and max(row['source_error_mm'],row['maximum_vertex_coordinate_difference_mm'])<.0001
        assert row['stl']==parts[role]['stl']
        k.read(row['stl'])
    print('One three-part PETG plate verified')
    for name,settings in OPTIONS.items():
        trial=k.load(D/'trials'/(name+'.json'))
        assert trial['options']==settings and trial['engine']==CONTROL['engine']==audit['engine']
        assert trial['parts']=={q:t['stl']for q,t in parts.items()}
        st=trial['stats']
        if name=='fast':
            assert all(st[key]==audit[key]for key in ['seconds','grams','usd'])
            assert st['code']==audit['gcode_sha256']
            assert max(st['peak_mm'].values())==max(t['max_interval_mm'] for vrows in audit['bridges'].values()for t in vrows)<28
        if name in ('lean','three'):
            assert max(st['peak_mm'].values())>=28
    for name,role,*_ in LAYOUT:
        assert audit['fit'][name+' paths']['holes']==(12 if role=='frame' else 6)
    print('Native subtraction limits, floor, six trials and final toolpaths checked')
    for url in re.findall(r'\]\(([^)]*)\)',(D/'README.md').read_text(encoding='utf8')):
        assert (D/url.split('#')[0]).exists(),url


if __name__=='__main__':
    verify()
