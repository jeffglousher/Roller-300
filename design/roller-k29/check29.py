"""Check K29 against unchanged K28 parts and the retained native and slicer evidence."""
import base64
import math
from lid29 import D, F, K28, L, BASE, parts, preflight, k
import check28
import faces29

CLOSURE='4261ef000f133c1560785379b8e1a61fc5ad7777f4a0f155ebc0c929c36682c6'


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
    prior=preflight()
    stock=parts()
    v=k.load(F/'views.json')
    opened=k.load(F/'reopen.json')
    assert v['runtime']==BASE['runtime']==opened['runtime'] and v['source']==BASE['model']
    assert v['model']==opened['model'] and opened['views_match'] and opened['unchanged']
    assert opened['reopen']['error_count']==0 and opened['reopen']['named_views']==52
    assert v['features']==opened['reopen']['feature_count']==54
    k.read(v['script'])
    doc=k.native(v['model'])
    assert doc['views'][:48]==prior['views'] and len(doc['views'])==52
    assert doc['views'][-1]['visible_body_ids']==v['active']==BASE['active']
    assert v['stock']==stock
    for key in ('assembly','document','body_appearances'):
        assert doc[key]==prior[key]
    for i,(f,b)in enumerate(zip(doc['body_features'],prior['body_features'],strict=True),1):
        if i==32:
            assert f==dict(b,file_name='K29 lid.step',
                           data_base64=base64.b64encode(k.read(stock['lid']['step'])).decode())
        else:
            assert f==b
        if i not in (32,33):
            assert v['poses'][str(i)]==BASE['poses'][str(i)]
    for row,view in zip(opened['captures'],v['views'][-4:],strict=True):
        assert row['view']==view
        k.read(row['photo'])
    mesh=stock['lid']['mesh']
    assert mesh['connected_components']==1 and mesh['boundary_edge_count']==mesh['nonmanifold_edge_count']==0
    profiles=k.load(D/'faces.json')
    assert profiles['runtime']==v['runtime']
    k.read(profiles['script'])
    assert faces29.verify(profiles)
    assert profiles['profiles']['K29 lid']['source']==stock['lid']['step']
    assert profiles['profiles']['K28 base']['source']==stock['frame-coupon']['step']
    print('Width and fixed radius, mm',scan(k.load(F/'scan.json'),v))
    plans={n:check28.PLANS[n] for n in ('stops','lift','access')}|{'closure':[CLOSURE]}
    totals={n:check28.operations(k.load(D/(n+'.json')),v,stock,p)for n,p in plans.items()}
    assert list(map(sum,zip(*totals.values())))==[235,95]
    print('Operations and positive controls',totals)
    # The two unsuccessful gauges must stay traceable and outside these totals.
    failed=k.load(D/'close.json')
    revised=k.load(D/'close-full.json')
    for r in (failed,revised):
        assert r['model']==v['model']
        k.read(r['script'])
    assert failed['status']=='failed' and 'Axial range 0 reject more 1' in failed['error']
    assert revised['status']=='findings' and revised['findings']==['Axial range 1 contains 0.8']
    # Servo entry and the inserts are unchanged. Verify those original inputs.
    drop=k.load(K28/'drop.json')
    assert check28.operations(drop,BASE,stock,check28.PLANS['drop'])==[24,13]
    for record in [k.load(D/'slicing.json'),k.load(K28/'slicing.json')['TPU']]:
        for ref in record['files']:
            k.read(ref)
        for part in record['geometry']['normal_parts']:
            name=part['name'].split('-')[0]
            assert part['stl']==stock[name]['stl']
    print('Native assembly, both split planes, lid, hardware and slices match')


if __name__=='__main__':
    verify()
