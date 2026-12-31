"""Verify K28 source identity, native receipts and retained offline slice evidence."""
import base64
import json
import math
from parts28 import k, D, F, BASE, parts, preflight, FIT
from review28 import REPLACE

PLANS={
    'stops':['4c04919c682694a6fc045a744a896d69cf0cf679d7d34489f412b59a26456da5'],
    'close':['991416111128d5bb9124277a2bcc8ccda418cdb2d3f1d85a84170920b117e453'],
    'lift':['8e9e12e35558f243f612468824ef76dda1692f2118bb29a1e33b2987101eff8f'],
    'drop':['3403df00290a8b4bf3283c26a9927ed3df82aa54eec9ec6c0dea0ba8e61158ae'],
    'access':['e3bd76582957f7f2f2ca51e02abb972e3f5d30f2447ceb3ad6cd4e8b0c61104d',
              '81d142212745eacac51ea8bfbba26c5d49896664a1dad468c30532c8d1c4da0b']
}


def operations(r,v,stock,plan):
    assert r['model']==v['model'] and r['runtime']==v['runtime']
    assert r['status']=='completed' and r['findings']==[] and 'error' not in r
    k.read(r['script'])
    k.read(r['method'])
    totals=[0,0]
    expected=k.old.FILES|{key:stock[part]['step'] for key,part in
                          [('frame','frame'),('frame-coupon','frame-coupon'),('cap','lid')]}
    for g,signature in zip(r['groups'],plan,strict=True):
        assert g['source_metrics_preserved']
        for item in g['imports']:
            role=item['role']
            assert item['file']==r['files'][role]==expected[role]
            assert item['payload_sha256']==k.sha(k.read(item['file']))
        rows=g['native_boolean_ledger']
        tests=[(x['label'],x['operation'],g['expect_empty'][x['label']])for x in rows]
        assert k.sha(json.dumps(tests).encode())==signature
        assert len(rows)==len(g['expect_empty'])==len(set(x[0]for x in tests))
        assert g['controls']==[i for i,t in enumerate(tests) if not t[2]]
        for i,x in enumerate(rows):
            assert x['id']==i and x['scratch_body_id'] not in (x['source_body_id'],x['tool_body_id'])
            k.old.check20.topology(x,x['scratch_body_id'],tests[i][2],x['result_metrics'])
        totals[0]+=len(rows)
        totals[1]+=len(g['controls'])
    return totals


def scan(s,v):
    assert s['views']==k.ref(F/'views.json') and s['restored'] and 'error' not in s
    assert s['model']==v['model'] and s['runtime']==v['runtime']
    assert s['script']==v['script']
    assert s['flags']==[[1,3],[2,4]]
    a={i:v['poses'][str(i)] for i in v['active']}
    pairs=k.candidates(a,a,.501)
    assert s['padding_mm']==.501 and len(pairs)==s['close']==102
    assert len(a)==s['controls']==37 and math.comb(len(a),2)==s['pairs']==666
    todo=sorted(pairs|{(i,i)for i in a})
    for j,(row,pair) in enumerate(zip(s['rows'],todo,strict=True)):
        body=100+j%42
        assert row['block']==j//42 and row['pair']==list(pair)
        hit=pair[0]==pair[1] or list(pair) in s['flags']
        assert row['hit'] is hit
        raw=None if hit else dict(body_id=body,faces=[],edges=[])
        t=dict(empty_native_topology=not hit,full_topology_sha256=row['topology'],
               raw_native_topology=raw,native_topology_counts={n:row[n]for n in ('faces','edges')})
        k.old.check20.topology(t,body,not hit,row['metrics'])
        if pair[0]==pair[1]:
            for n in ['bbox_min','bbox_max']:
                assert math.dist(a[pair[0]][n],row['metrics'][n])<.01
    width=max(p['bbox_max'][1]for p in a.values())-min(p['bbox_min'][1]for p in a.values())
    assert abs(width-295.8)<.001 and s['width_mm']==295.8
    # Radial exclusion only. This does not qualify a sensor bracket or a harness.
    extent=max(math.hypot(p[x][0],p[z][2]-123)for i,p in a.items() if i not in (53,54)
               for x in ('bbox_min','bbox_max')for z in ('bbox_min','bbox_max'))
    assert extent<58.34 and math.hypot(65,195-123)==97 and 64<97-4-1
    return round(width,3),round(extent,3)


def verify():
    assert __debug__
    prior=preflight()
    stock=parts()
    v=k.load(F/'views.json')
    opened=k.load(F/'reopen.json')
    assert v['runtime']==BASE['runtime']==opened['runtime'] and v['source']==BASE['model']
    assert v['model']==opened['model'] and opened['views_match'] and opened['unchanged']
    assert opened['reopen']['error_count']==0 and opened['reopen']['named_views']==48
    assert v['features']==opened['reopen']['feature_count']==54
    k.read(v['script'])
    doc=k.native(v['model'])
    assert doc['views'][:43]==prior['views'] and len(doc['views'])==48
    assert doc['views'][-1]['visible_body_ids']==v['active']==BASE['active']
    assert v['stock']==stock
    for key in ('assembly','document','body_appearances'):
        assert doc[key]==prior[key]
    for i,(f,b)in enumerate(zip(doc['body_features'],prior['body_features'],strict=True),1):
        if i in REPLACE:
            name=REPLACE[i]
            assert f==dict(b,file_name='K28 '+name+'.step',
                           data_base64=base64.b64encode(k.read(stock[name]['step'])).decode())
        else:
            assert f==b
        if i not in (*REPLACE,33):
            assert v['poses'][str(i)]==BASE['poses'][str(i)]
    for row,view in zip(opened['captures'],v['views'][-5:],strict=True):
        assert row['view']==view
        k.read(row['photo'])
    for name in ('frame','lid','cushion','liner'):
        mesh=stock[name]['mesh']
        assert mesh['connected_components']==1 and mesh['boundary_edge_count']==mesh['nonmanifold_edge_count']==0
    for name,peg,socket in [('cushion',14,21),('liner',25,30)]:
        c,_,_,outer,bore,*_=FIT[name]
        assert abs(2*(c+outer)-socket-.1)<1e-6 and abs(peg-2*(c+bore)-.1)<1e-6
    print('Width and fixed radius, mm',scan(k.load(F/'scan.json'),v))
    results={n:operations(k.load(D/(n+'.json')),v,stock,plan)for n,plan in PLANS.items()}
    assert list(map(sum,zip(*results.values())))==[240,98]
    print('Operations and positive controls',results)
    for record in ('slicing.json','fit-slice.json'):
        data=k.load(D/record)
        for group in ([data['TPU'],data['PETG']] if 'TPU' in data else [data]):
            for f in group['files']:
                k.read(f)
    print('Native review, exports and slice files match')


if __name__=='__main__':
    verify()
