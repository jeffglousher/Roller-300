"""Read-only, source-matched acceptance checks for the coupon package."""
import base64
import csv
import re
from coupon34 import *
import review34 as v
from plate34 import PROJECT,A,LAYOUT


def confirm_scan(s,poses):
    assert 'error' not in s and s['restored'] and s['padding']==.501
    assert s['pairs']==math.comb(len(poses),2)==666 and s['controls']==len(poses)==37
    plan=k.candidates(poses,poses,.501)
    assert len(plan)==s['close']==102
    plan.update((i,i)for i in poses)
    assert len(s['rows'])==len(plan)
    hits=[]
    for row in s['rows']:
        a,b=row['pair']
        assert (a,b)in plan
        plan.remove((a,b))
        m=row['metrics']
        hit=not row['empty_native_topology']
        assert hit==(row['native_topology_counts']['faces']>0)==(m['triangle_count']>0)==(m['vertex_count']>0)
        if a==b:
            assert hit and all(math.dist(m[t],poses[a][t])<.01 for t in ('bbox_min','bbox_max'))
        elif hit:
            hits.append([a,b])
    assert not plan and hits==s['hits']==[[1,3],[2,4]]


def verify():
    assert __debug__
    build=k.load(P/'build.json')
    parent=k.native(build['sources']['parent'])
    coupon=k.native(build['model'])
    assert build['replayed'] and build['cut_z']==82 and build['sources']==sources()
    assert coupon['views'][:4]==parent['views']
    assert coupon['body_features'][:len(parent['body_features'])]==parent['body_features']
    assert len(coupon['document']['history']['features'])==build['features']
    assert len(coupon['views'])==6
    part=build['frame']
    m=part['mesh']
    assert m['connected_components']==1 and not m['boundary_edge_count'] and not m['nonmanifold_edge_count']
    assert m['bbox_min_mm']==[-94,-127.5,82] and m['bbox_max_mm']==[94,127.5,123]
    views=k.load(F/'views.json')
    s=k.load(F/'scan.json')
    replay=k.load(F/'reopen.json')
    assert views['source']==K30['model'] and views['frame']==part['step']
    assert views['model']==replay['model']==s['model'] and s['views']==k.ref(F/'views.json')
    assert views['script']==s['script']==k.ref(D/'review34.py')
    assert views['runtime']==replay['runtime']==s['runtime']==build['runtime']
    assert replay['views_match'] and replay['unchanged'] and not replay['reopen']['error_count']
    doc=k.native(views['model'])
    orig=k.native(views['source'])
    assert doc['views'][:58]==orig['views'] and len(doc['views'])==replay['reopen']['named_views']==62
    assert len(doc['body_features'])==replay['reopen']['feature_count']==54
    assert set(doc['views'][59]['visible_body_ids'])=={31,32,33}
    assert set(doc['views'][58]['visible_body_ids'])==v.A
    assert [i for i,(p,q)in enumerate(zip(doc['body_features'],orig['body_features'],strict=True),1)if p!=q]==[31]
    assert base64.b64decode(doc['body_features'][30]['data_base64'])==k.read(part['step'])
    for photo,view in zip(replay['captures'],doc['views'][58:],strict=True):
        assert photo['view']==view['name']
        k.read(photo['photo'])
    poses={int(i):p for i,p in views['metrics'].items()}
    assert set(poses)==v.A
    assert all(poses[i]==K30['poses'][str(i)]for i in v.A-{31})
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
    assert not report['return_code'] and report['wall_loops']==1 and report['sparse_infill_density']==5
    plate,=report['sliced_plates']
    assert not plate['warning_message'] and abs(plate['filaments'][0]['total_used_g']-audit['grams'])<.01
    assert audit['bed_margin_mm']>1.25 and audit['geometry']['passed']
    for row,(label,role,*_)in zip(audit['geometry']['normal_parts'],LAYOUT,strict=True):
        assert row['name']==label and max(row['source_error_mm'],row['maximum_vertex_coordinate_difference_mm'])<.0001
        assert row['stl']==(part if role=='frame' else K30['stock']['lid'])['stl']
        k.read(row['stl'])
    print('One three-part PETG plate verified')
    order=k.load(h.D/'order.json')
    assert order['status']=='completed' and order['model']==K30['model']
    assert order['files']['cap']==K30['stock']['lid']['step']
    assert order['files']['bare']==k.load(D.parent/'roller-k26/review/views.json')['part']
    for side in ('left','right'):
        label=side+' actual wheel up 14 hits seated lid'
        assert any(item['label']==label and not item['empty_native_topology']
                   for item in order['groups'][0]['native_boolean_ledger'])
    for task in ['floor','access','service','lift','motor']:
        result=k.load(F/(task+'.json'))
        assert result['task']==task and result['runtime']==build['runtime']
        assert result['files']['frame']==part['step']
        if task=='service':
            assert result['files']['bare']==k.load(D.parent/'roller-k26/review/views.json')['part']
        if task in ('service','access','lift'):
            assert result['files']['cap']==K30['stock']['lid']['step']
        for ref in [result['script'],result['method']]:
            k.read(ref)
        expected=['vertical lift near cap','vertical lift far cap']if task=='service'else []
        assert result['status']==('findings' if expected else 'completed')
        g,=result['groups']
        assert g['source_metrics_preserved'] and g['controls']
        for item in g['imports']:
            k.read(item['file'])
        ledger=g['native_boolean_ledger']
        assert len(ledger)==len(g['expect_empty'])==len(set(t['label']for t in ledger))
        flags=[t['label']for t in ledger if t['empty_native_topology']!=g['expect_empty'][t['label']]]
        assert flags==result['findings']==expected
        if task=='floor':
            assert result['pitch_mm']['0']==23 and result['pitch_mm']['16.5']>0>result['pitch_mm']['17.5']
        if task=='access':
            for name in ('Nut','Driver'):
                for j in range(6):
                    for side in ('near','far'):
                        assert g['expect_empty'][name+str(j)+' '+side]
        print(task,len(ledger),'operations',len(g['controls']),'controls',flags)
    for url in re.findall(r'\]\(([^)]*)\)',(D/'README.md').read_text(encoding='utf8')):
        if not url.startswith('https://'):
            assert (D/url.split('#')[0]).exists(),url
    with (D/'trial.csv').open(encoding='utf8')as f:
        assert {len(row)for row in csv.reader(f)}=={6}
    print('Checked links and receiving sheet')


if __name__=='__main__':
    verify()
