"""Check the retained mechanical review. No CAD or slicer launched."""
import json
import math
import zipfile
from screen import HERE, MODEL, WORK, BASE, PROOF, sources, sha

def read(rel,digest):
    text=(HERE/rel).read_bytes()
    assert sha(text)==digest,rel
    return json.loads(text)

def table(block,count):
    ledger=block['native_boolean_ledger']
    assert len(ledger)==count
    result={}
    for i,v in enumerate(ledger):
        assert v['id']==i and v['label'] not in result
        empty=v['empty_native_topology']
        assert empty==(v['native_topology_counts']==dict(edges=0,faces=0))
        assert empty==(v['result_metrics']['triangle_count']==0)
        assert empty==(v['result_metrics']['vertex_count']==0)
        if v['label'].startswith(('positive ','control ')) and not 'separated' in v['label']:
            assert not empty
        result[v['label']]=empty
    return result

def verify():
    assert __debug__
    inputs=sources()
    challenge=read('challenge.json','d00429a30b533c1216823e757d6c7e2e69fade4f7b5874597e55df6febc302ba')
    trial=read('cup/trial.json','572c8d38b1beccb4e508b0f6399a389c90012bed094f84730e77c597e3cc7da4')
    service=read('service-r2.json','613dd165c9503d244ef6e2273d4db68eb524d53ff24bee69cb53da524db7dcde')
    first=read('service.json','e62111b80eeb6ac510a1d37a31ac47ef8016276b9001d4d39f34ff26b00d4a2c')
    replay=read('cup/desktop.json','078568e8db8ab6b4584b1143e8b2ceb1ba83bd3af3d943fc588b8a514a2fca7c')
    datum=read('datums.json','ce157ebdcea0dd337b09fea81565058cdb4d9149fb441fdcccb3b1d7e46a9da5')
    diag=read('diagnostics/diagnostics.json','a591e7b935ba15ba31bc0872585c605e86b609d2b02a1109b76752f1733ae06e')
    assert first['status']=='incomplete' and first['script']==sha((HERE/'service-rejected.py').read_bytes())
    for r,f in [(challenge,'screen'),(service,'service'),(trial,'trial'),(datum,'datums'),(diag,'localize')]:
        assert r['script']==sha((HERE/(f+'.py')).read_bytes())
        if r is not diag:
            assert r.get('inputs',r.get('source'))==inputs and r['sources_preserved']
            assert r['runtime']==replay['runtime'] and r['runtime']['payloads_verified']==64
    assert not trial['physical_release'] and not service['release'] and not challenge['release']
    assert all(b['original_metrics_unchanged'] for b in challenge['contexts'])
    bolts,clamp,frame=[table(b,n)for b,n in zip(challenge['contexts'],[34,13,62],strict=True)]
    assert all(not bolts[f'nominal screw {i} vs cap'] for i in range(1,7))
    assert not bolts['all angles M4x14 vs cap'] and not bolts['M3 flush head vs rotating M4 shanks']
    assert not clamp['hex bottoming at 0.2 shorter clamp stack']
    assert trial['model']['sha256']==replay['model']==service['model']
    native=HERE/'cup'/trial['model']['file']
    assert sha(native.read_bytes())==replay['model'] and replay['unchanged']
    assert replay['replay']['feature_count']==329 and replay['replay']['views_match'] and replay['replay']['error_count']==0
    assert trial['trial_replay']==dict(features=329,errors=0,views_identical=True)
    with zipfile.ZipFile(native) as z, zipfile.ZipFile(MODEL) as old:
        doc=json.loads(z.read('model.json'))
        assert len(doc['views'])==9 and doc['views'][:4]==json.loads(old.read('model.json'))['views']
        assert len(doc['document']['history']['features'])==329
    for artifact in replay['captures']:
        assert sha((native.parent/artifact['file']).read_bytes())==artifact['sha256']
    test=table(trial,55)
    assert test['new cup vs screw ring'] and test['new cup vs screw ring axial change -1']
    assert not test['new cup vs screw ring axial change -1.5']
    assert test['hub 0.2 deeper vs receiver'] and test['cup vs through bearing and outer spacer insertion envelope']
    assert all(test[f'wheel screw {i} vs {part}'] for i in range(1,7) for part in ['hub','wheel'])
    covers,route=[table(b,n)for b,n in zip(service['contexts'],[37,62],strict=True)]
    assert covers['relative peg sweep and receiver'] and covers['hub remainder inside external cover']
    assert all(row['operation']=='cut' for row in service['contexts'][0]['native_boolean_ledger'][21:24])
    for side in ['left','right']:
        for part in ['case','front cap','barrel']:
            assert not frame[f'{side} {part} vs DS10 frame']
        assert frame[f'{side} case at 12.4 vs opposite'] and not frame[f'{side} case at 12.8 vs opposite']
        assert not frame[f'{side} case lifted 24 vs retained tray']
        for part in ['case','adapter','receiver','cup']:
            for target in ['frame','tray','cradle','battery','hood']:
                assert route[f'{side} {part} vs {target}']==(target!='frame' or part not in ['cup','case'])
    faces=table(datum,16)
    assert faces['uninterrupted first-layer annulus'] and faces['peg inside square']
    assert faces['flat AF10 witness at 74.6'] and not faces['flat AF10 witness at 74.7']
    assert datum['poses'][0]['bed']=='round end down, peg up'
    assert len(trial['slices'])==len(trial['exports'])==4
    for row in trial['slices']:
        product=trial['exports'][row['role']]
        assert row['source_sha256']==product['stl']['sha256']
        for kind in ['stl','step']:
            f=product[kind]
            assert sha((native.parent/f['file']).read_bytes())==f['sha256']
        mesh=product['mesh']
        assert mesh['connected_components']==1 and not mesh['boundary_edge_count'] and not mesh['nonmanifold_edge_count']
        assert bool(row['toolpaths']['flagged_layers'])==(row['role']=='extended-land-hub')
    assert diag['complete'] and not diag['submit'] and len(diag['plates'])==4
    for row in trial['slices']+diag['plates']:
        assert row['geometry']['passed'] and row['enable_support']=='0' and row['toolpaths']['support_xy_moves']==0
    assert diag['plates'][0]['source_sha256']==trial['exports']['extended-land-hub']['stl']['sha256']
    assert diag['plates'][1]['source_sha256']==sha((BASE/'donor-servo-adapter.stl').read_bytes())
    assert diag['plates'][2]['source_sha256']==trial['exports']['one-ended-cup']['stl']['sha256']
    assert diag['plates'][3]['source_sha256']==sha((HERE.parent/'DS11-support-free-inline-2026-12-05/wheel-plane/coplanar-wheel-core.stl').read_bytes())
    assert not any(f.suffix in ('.gcode','.3mf') or f.name.startswith(('plate-','private-session-')) for f in HERE.rglob('*'))
    size=sum(f.stat().st_size for f in HERE.rglob('*') if f.is_file())
    assert size<8*1024**2
    print('Review verified. 109 baseline, 55 cup, 99 service, 16 datum operations including controls and failures.')
    print('329 features and 9 views. 4 native export pairs. 8 support-disabled slices. Holds retained.')
    print('Review bytes',size)

if __name__=='__main__':
    verify()

