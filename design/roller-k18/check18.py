"""Audit the unpowered six-screw study, including geometry lineage and failure controls."""
from assembly18 import *
from check17 import order
from check11 import references,topology,candidates
from collections import Counter
from copy import deepcopy
from zipfile import ZipFile
import re

def data(k):return load(D/(k+'.json'))
SPEC={
'access':['e3bd76582957f7f2f2ca51e02abb972e3f5d30f2447ceb3ad6cd4e8b0c61104d','81d142212745eacac51ea8bfbba26c5d49896664a1dad468c30532c8d1c4da0b'],
'travel':['e915280534643a512976c96e7ecf9bf4b27f9bbc1aa7a8c483bf2c8f8ff8bfe2'],
'joint':['33d3c22990dc2f6583438ea3ce10b19dda8d511e9658fbe1aa01489441774191'],
'drop':['3403df00290a8b4bf3283c26a9927ed3df82aa54eec9ec6c0dea0ba8e61158ae'],
'unit':['c983667bf6ff03c81fc24feddec12bd18d3d849cb5dc3b29195aff884e1f1ddb'],
'neighbours':['1c7e10b91726a3eaf7dfdd267a9e16939f5b26272114431e318b371002af85b0'],
'seat':['b0c110ce2bef09a1d322b8a7742b3403c6530b1cef61da1dbe2fded39899b005'],
}

def groups(k,r):
    assert r['status']=='completed' and not r['findings'] and 'error'not in r and r['runtime']==BASE['runtime']
    assert r['model']==data('final/views')['model'] and r['files']==selected()|dict(old=BASE['files']['frame'],top=BASE['files']['cap'])
    assert r['source']==ref(D/('travel18.py' if k=='travel' else 'proof18.py'))
    for g,digest in zip(r['groups'],SPEC[k],strict=True):
        assert g['source_metrics_preserved']
        rows=g['native_boolean_ledger']
        seq=[(v['label'],v['operation'],g['expect_empty'][v['label']])for v in rows]
        assert sha(json.dumps(seq).encode())==digest
        assert len(rows)==len(g['expect_empty'])
        for v in g['imports']:
            key=v['role']
            assert v['file']['sha256']==v['payload_sha256']
            if key in r['files']:assert v['file']==r['files'][key]
            else:assert r['surroundings'][key]==v['payload_sha256']
        for i,row in enumerate(rows):
            assert row['id']==i and (i not in g['controls'])==(seq[i][-1] or (k=='unit' and i in (35,36)))
            assert row['source_body_id']!=row['scratch_body_id']!=row['tool_body_id']
            topology(row,row['scratch_body_id'],seq[i][-1],row['result_metrics'])

def verify_installed(r,src):
    assert r['model']==src['model'] and r['runtime']==src['runtime']
    assert r['source']==ref(D/'final/views.json') and r['source_metrics_preserved'] is True
    assert (r['features'],r['views'])==(51,29)
    labels={str(i):f'{side}/{k}' for side in ('left','right') for k,i in src[side].items()}
    assert r['included']==labels|{'31':'frame'}
    ids=sorted(map(int,r['included']))
    bounds={int(i):v for i,v in src['poses'].items()}
    assert set(bounds)==set(range(1,52)) and len(ids)==49
    assert r['self_controls']==len(bounds)==51
    assert set(bounds)-set(ids)=={34,35}
    assert len(r['trial'])==19 and r['trial']==sorted(native(src['model'])['views'][2]['visible_body_ids'])
    width=max(bounds[i]['bbox_max'][1]for i in ids)-min(bounds[i]['bbox_min'][1]for i in ids)
    assert r['width_mm']==round(width,4)==296.6 and r['padding_mm']==.501
    pairs=candidates(ids,bounds,.501)
    crop=candidates(r['trial'],bounds,.501)
    assert r['all_pairs']==math.comb(len(ids),2) and r['excluded_by_bounds']==r['all_pairs']-len(pairs)
    assert len(pairs)==r['candidates']==158 and len(crop)==r['trial_candidates']==49
    assert len(crop-pairs)==r['trial_extra']==21
    jobs=[(i,i) for i in sorted(bounds)]+sorted(pairs|crop)
    assert len(r['operations'])==len(jobs)
    assert r['nonempty']==[[1,3],[2,4]]
    for j,(row,(a,b)) in enumerate(zip(r['operations'],jobs,strict=True)):
        assert (row['body_a'],row['body_b'],row['scratch'],row['block'])==(a,b,52+j%51,j//51*51)
        topology(row,row['scratch'],a!=b and [a,b] not in r['nonempty'],row['metrics'])
        if a==b:
            assert all(math.dist(row['metrics'][k],bounds[a][k])<.01 for k in ('bbox_min','bbox_max'))
    warnings=r['summary_warnings']
    assert all(w['code']=='holes_overlap' and w['confirmed'] is False for w in warnings)
    assert Counter(w['body_id'] for w in warnings)=={3:1,4:1,17:5,18:5,31:12,34:6,32:6,33:6}

def register():
    v=load(K17/'register.json')
    v['scope']='Unpowered K18 review. Both upper and lower must be K18 for registration. No screws during dry seat.'
    v['vehicle_only']['frame']=selected()['frame']
    v['model']=data('final/views')['model']
    v['source']=ref(K17/'register.json')
    del v['upper_only']
    v['plate']=ref(D/'holder/verified.json')
    v['checks']=[ref(D/(k+'.json')) for k in ['installed',*SPEC]]
    for k,n in [('frame-coupon','frame-coupon'),('cap','lid')]:
        a=stock()[n]
        v['installed'][k].update(supply='K18-holder',installed=a['step'],free_step=a['step'],stl=a['stl'],pose=a['pose'])
    assert all(a['installed']==selected()[a['role']] for a in v['installed'].values())
    v['registration_mm']=dict(key=[7,12,16],key_center=[34.5,104],primary_width=7.30,
                             opposite_width=8,slot_length=12.3,depth=16.4,
                             slide=4,entry_depth=4.4,rest_height=11.6)
    return v

def scout_checks():
    scout=data('scout')
    assert scout['files']==BASE['files'] and scout['runtime']==BASE['runtime']
    for g in scout['groups']:
        assert g['source_metrics_preserved']
        out={row['label']:row for row in g['native_boolean_ledger']}
        if 'positive tray' in out:
            for side in 'LR':
                for k in ['tray','hood','cradle','battery envelope']:
                    for role in ['bearing','motor']:
                        row=out[k+' '+side+' '+role]
                        topology(row,row['scratch_body_id'],not(k=='tray' and role=='motor'),row['result_metrics'])
        else:
            for key in ('y 0.5 bearing1','y -0.5 bearing2','x 0.5 bearing1','x -0.5 bearing2'):
                row=out[key]
                topology(row,row['scratch_body_id'],False,row['result_metrics'])
    assert data('path')['findings']==['slide contains 0','slide contains 4']
    assert 'unique' in data('stroke')['error']
    assert len(scout['groups'])==2
    h=data('height-only/views')
    assert h['groups'][0]['source_metrics_preserved']
    assert data('height-only/reopen')['model']==h['model']
    assert data('height-only/reopen')['reopen']['error_count']==0
    rows={v['label']:v for v in h['groups'][0]['native_boolean_ledger']}
    for label,z in [('region crown',0),('region motor',6),('region bridge',6)]:
        row=rows[label]
        topology(row,row['scratch_body_id'],False,row['result_metrics'])
        assert row['result_metrics']['bbox_min'][2]==z
    shifted=data('slide')['groups'][0]
    assert shifted['source_metrics_preserved']
    assert {v['label'] for v in shifted['native_boolean_ledger'] if not v['empty_native_topology']
            and not v['label'].startswith('positive ')}=={'servo 1','servo 2','servo 5'}

def run():
    assert __debug__
    scout_checks()
    src=data('final/views')
    assert src['files']==selected() and src['runtime']==BASE['runtime'] and src['prior']==BASE['model']
    assert src['views']==BASE['views'] and len(src['views'])==29
    for k in ('left','right','singles'):assert src[k]==roles(k)
    doc=native(src['model'])
    expected=updated()
    for k in ('views','body_features','document','assembly','body_appearances'):assert doc[k]==expected[k]
    reopen=data('final/reopen')
    assert reopen['views_match'] and reopen['unchanged'] and reopen['reopen']['error_count']==0
    assert reopen['model']==src['model'] and reopen['reopen']['named_views']==29 and reopen['reopen']['feature_count']==51
    assert data('joint/build')['status']=='replayed'
    for part in stock().values():
        m=part['mesh']
        assert m['connected_components']==1 and m['nonmanifold_edge_count']==m['boundary_edge_count']==0
    verify_installed(data('installed'),src)
    for k in SPEC:groups(k,data(k))
    plate=data('holder/verified')['job']
    assert plate['filaments'][0]['support_g']==0 and plate['settings']==load(K17/'holder/verified.json')['job']['settings']
    assert [o['stl']for o in plate['paths']['order']]==[stock()[k]['stl'] for k in ('lid','frame-coupon')]
    assert all(o['max_source_error_mm']<.0001 for o in plate['paths']['order'])
    order(plate)
    assert data('detail/views')['files']==selected() and data('detail/reopen')['reopen']['error_count']==0
    assert data('detail/reopen')['model']==data('detail/views')['model']
    assert data('register')==register()
    checked=set()
    for path in D.rglob('*.json'):
        for v in references(load(path)):
            assert ref(ROOT/v['path'])['sha256']==v['sha256'] and (ROOT/v['path']).stat().st_size==v['bytes']
            checked.add(v['path'])
    for k in SPEC:
        r=deepcopy(data(k))
        r['groups'][0]['native_boolean_ledger'].pop()
        try:groups(k,r)
        except AssertionError:pass
        else:raise AssertionError('accepted missing probe '+k)
    n=sum(len(g['native_boolean_ledger']) for k in SPEC for g in data(k)['groups'])
    print(len(checked),'source and artifact files. 51 controls and 179 pairs.',n,'fit checks.',len(SPEC),'rejection tests.')
if __name__=='__main__':
    if sys.argv[1:]==['--register']:
        assert not (D/'register.json').exists()
        save(D/'register.json',register())
    run()
