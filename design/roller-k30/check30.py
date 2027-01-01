"""Read-only K30 verification. Bind the CAD assembly, negative controls and physical inputs."""
import base64
import copy
import json

from housing30 import D, F, k, BASE, parts, preflight
from review30 import REPLACE
import check29
import check28
from split30 import verify_split

PLANS={
    'access':check28.PLANS['access'],
    'lift':check28.PLANS['lift'],
    'closure':['48408f3a89ba04626bf7128f8172b3605c688448afdb1d3dd515971a6564b33d'],
    'stops':['840b54ad22f5d76c66afb66cf8c420c99b35ab9dadb609c988d3e6e0e37cd814'],
    'drop':['41fca28ab876e53f03916cf5d33a15855d4b72cc2dc1d256bb2ef7c12880c972'],
    'order':['1da8463c025e5b2b972378b1cc11e318c8563fd07ee3418afff77a688fb90937'],
    'service':['c5edc5f6c02055441a838189266ef062ff39a5b9f400fc06f9aeb2f8fff8c56c']
}
BLOCKED=['vertical lift near cap','vertical lift far cap']


def proof(r,name,v,stock):
    assert r['model']==v['model'] and r['runtime']==v['runtime'] and 'error' not in r
    for fld in ('script','method','access_source'):
        k.read(r[fld])
    conflicts=BLOCKED if name=='service' else []
    assert r['findings']==conflicts
    assert r['status']==('findings' if conflicts else 'completed')
    expected=k.old.FILES|{'bare':k.load(D.parent/'roller-k26/review/views.json')['part']}
    expected.update({key:stock[part]['step']for key,part in
                     [('frame','frame'),('frame-coupon','frame-coupon'),('cap','lid'),('strap','strap')]})
    total=controls=0
    for group,plan in zip(r['groups'],PLANS[name],strict=True):
        assert group['source_metrics_preserved']
        for item in group['imports']:
            role=item['role']
            assert item['file']==expected[role]==r['files'][role]
            assert k.sha(k.read(item['file']))==item['payload_sha256']
        rows=group['native_boolean_ledger']
        tests=[(x['label'],x['operation'],group['expect_empty'][x['label']])for x in rows]
        assert len(tests)==len(group['expect_empty'])==len(set(x[0]for x in tests))
        assert k.sha(json.dumps(tests).encode())==plan,name
        assert group['controls']==[i for i,t in enumerate(tests) if not t[2]]
        for i,x in enumerate(rows):
            assert x['id']==i and x['scratch_body_id'] not in (x['source_body_id'],x['tool_body_id'])
            empty=tests[i][2] and x['label'] not in conflicts
            k.old.check20.topology(x,x['scratch_body_id'],empty,x['result_metrics'])
        total+=len(rows)
        controls+=len(group['controls'])
    return total,controls


def assembly(v,stock):
    prior=preflight()
    opened=k.load(F/'reopen.json')
    scan=k.load(F/'scan.json')
    assert v['source']==BASE['model'] and v['stock']==stock
    assert v['runtime']==BASE['runtime']==opened['runtime']
    assert opened['model']==v['model'] and opened['unchanged'] and opened['views_match']
    for r in (v['file_replay'],opened['reopen'],scan['file_replay']):
        assert r['named_views']==58 and r['feature_count']==54 and not r['error_count']
    k.read(v['model'])
    k.read(v['script'])
    doc=k.native(v['model'])
    assert doc['views'][:52]==prior['views'] and len(doc['views'])==58
    assert [q['name']for q in doc['views']]==v['views']
    assert doc['views'][55]['visible_body_ids']==v['active']==BASE['active']
    for key in ('document','assembly','body_appearances','visibility'):
        assert doc[key]==prior[key]
    expected=copy.deepcopy(prior['body_features'])
    for i,key in REPLACE.items():
        expected[i-1].update(file_name='K30 '+key+'.step',
                             data_base64=base64.b64encode(k.read(stock[key]['step'])).decode())
    expected[37]['translation']['x']=-37
    assert doc['body_features']==expected
    for i,row in BASE['poses'].items():
        if int(i) not in (31,32,33,34,36,37,38,39):
            assert v['poses'][i]==row
    for r,n in zip(opened['captures'],v['views'][-6:],strict=True):
        assert r['view']==n
        k.read(r['photo'])
    for key,z in (('frame',123),('lid',154)):
        m=stock[key]['mesh']
        assert m['connected_components']==1 and not m['boundary_edge_count'] and not m['nonmanifold_edge_count']
        assert m['bbox_max_mm'][2]==z and stock[key]['pose']=='assembly Z up'
    # K29 scan uses identical checks for coverage and native empty topology.
    # Its local views path is revision-specific so supply the current directory.
    previous=check29.F
    try:
        check29.F=F
        print('Total width and fixed radius bound',check29.scan(scan,v))
    finally:
        check29.F=previous
    split=k.load(D/'split-edges.json')
    assert split['runtime']==v['runtime']
    k.read(split['script'])
    for role,profile in split['profiles'].items():
        assert profile['step']==stock[role]['step']
    verify_split(split['profiles'])


def verify():
    assert __debug__
    v=k.load(F/'views.json')
    stock=parts()
    assembly(v,stock)
    results={name:proof(k.load(D/(name+'.json')),name,v,stock)for name in PLANS}
    assert list(map(sum,zip(*results.values())))==[363,152]
    print('Native checks and positive controls',results)
    print('Total',list(map(sum,zip(*results.values()))),'blocked with lid installed',BLOCKED)
    s=k.load(D/'slicing.json')
    for f in s['files']:
        k.read(f)
    for p in s['geometry']['normal_parts']:
        assert p['stl']==stock[p['name'].split('-')[0]]['stl']
    for key in ('liner','cushion'):
        assert stock[key]==BASE['stock'][key]
    assert s['geometry']['passed'] and s['bed_margin_mm']>1.25
    for ref in k.load(D.parent/'roller-k28/slicing.json')['TPU']['files']:
        k.read(ref)
    print('Matched core, lid, unchanged drive inserts, access and closure receipts.')


if __name__=='__main__':
    verify()
