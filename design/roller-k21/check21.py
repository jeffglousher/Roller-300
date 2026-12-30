"""Check source matching, complete operation sets, both alternatives and sliced plate evidence."""
from centers21 import check as centers
from assembly21 import *
from scan20 import candidates
import struct
def book():
    assert __debug__ and centers()==load(D/'centers.json')
    runtime=runtime_receipt()
    assert runtime==BASE['runtime']
    parts={}
    for p in [*builds(),D/'guard/build.json']:
        b=load(p)
        assert b['status']=='replayed' and b['runtime']==runtime
        for v in b['inputs']:read(v)
        d=native(b['model'])
        assert b['features']==len(d['document']['history']['features'])
        for k,v in b['parts'].items():
            assert k not in parts
            raw=read(v['step'])
            assert raw.count(b'MANIFOLD_SOLID_BREP(')==1,k
            if 'mesh'in v:
                read(v['stl'])
                m=v['mesh']
                assert m['connected_components']==1 and m['boundary_edge_count']==m['nonmanifold_edge_count']==0
            parts[k]=v
    for folder,count,num in [('review',69,38),('bench',10,2)]:
        v=load(D/folder/'views.json')
        a=load(D/folder/'reopen.json')
        doc=native(v['model'])
        assert a['runtime']==runtime and a['model']==v['model'] and a['views_match'] and a['unchanged']
        assert a['reopen']['error_count']==0 and a['reopen']['feature_count']==v['features']==count
        assert a['reopen']['named_views']==len(doc['views'])==num
        for item in a['captures']:read(item['photo'])
        for k,i in v.get('ids',v.get('added')).items():
            f=doc['body_features'][i-1]
            assert f['body_id']==i and base64.b64decode(f['data_base64'])==read(parts[k]['step'])
        if folder=='review':
            old=native(BASE['model'])
            assert doc['views'][:29]==old['views']
            for i,f in enumerate(doc['body_features'][:51],1):
                if i in (31,34):assert base64.b64decode(f['data_base64'])==read(parts['frame'if i==31 else'frame-coupon']['step'])
                else:assert f==old['body_features'][i-1]
            review=v
            trial=doc['views'][2]['visible_body_ids']
    assert review['files']==selected21()
    scan=load(D/'scan.json')
    assert scan['model']==review['model'] and scan['source_preserved'] and scan['status']=='completed' and scan['runtime']==runtime
    read(scan['script']);read(scan['source'])
    p={int(i):v for i,v in review['poses'].items()}
    jobs={(i,i)for i in p}|candidates(review['docked'],p,.501)|candidates(trial,p,.501)|{(31,i)for i in (53,54,55,60,61)}
    assert len(jobs)==len(scan['operations'])==292
    for op in scan['operations']:
        a,b=op['a'],op['b']
        jobs.remove((a,b))
        assert op['empty_native_topology']==(a!=b and (a,b)not in [(1,3),(2,4)])
    assert not jobs and scan['flags']==[[1,3],[2,4]]
    assert scan['width_mm']==296.6
    base=load(K20/'register.json')
    # All unchanged wheel parts lie outside the transverse extent of the loaded sweep.
    for i in range(17,31):
        assert p[i]['bbox_min'][1]>42 or p[i]['bbox_max'][1]<-42
    studies={}
    for k,n in [('hardware',66),('frame',17),('slide',45),('sample',29),('drop',24),('gate-check',34)]:
        file=D/(k+'.json')
        r=load(file)
        assert r['status']=='completed' and r['runtime']==runtime and not r['findings']
        read(r['source'])
        for v in r['files'].values():read(v)
        for v in r.get('references',r.get('inputs',[])):read(v)
        g,=r['groups']
        rows=g['native_boolean_ledger']
        assert g['source_metrics_preserved'] and len(rows)==len(g['expect_empty'])==n
        assert {x['label']:x['empty_native_topology']for x in rows}==g['expect_empty']
        assert [rows[i]['label']for i in g['controls']if rows[i]['empty_native_topology']]==(['rear travel 0.79']if k=='gate-check'else[])
        assert all(not x['empty_native_topology']for x in rows if x['label'].startswith('positive '))
        studies[k]=dict(report=ref(file),operations=n,controls=len(g['controls']))
    # Check both actual gate holes at the bed, outside the original station set.
    raw=read(parts['gate']['stl'])
    for y in (-35.5,35.5):
        ring={(a,b) for t in struct.iter_unpack('<12fH',raw[84:]) for j in (3,6,9)for a,b,z in [t[j:j+3]]
              if abs(z-37.2)<1e-4 and abs(math.hypot(a+111,b-y)-2.25)<.0001}
        assert len(ring)>32 and max(a for a,b in ring)-min(a for a,b in ring)>4.49
    jobs={}
    for k in ('holder','chassis','cradle','shoe','gate'):
        v=load(D/k/'verified.json')
        for label in ('script','helper','parent'):read(v[label])
        j=v['job']
        for row in j['files']:read(row)
        assert j['settings']['enable_support']=='0' and j['settings']['print_sequence']=='by object'
        for row in j['paths']['order']:
            src=parts.get(row['name'],load(K20/'joint/build.json')['parts']['lid'])
            assert src['stl']==row['stl'] and row['max_source_error_mm']<.0001
        jobs[k]=dict(report=ref(D/k/'verified.json'),grams=j['grams'],seconds=j['seconds'],cost_USD=j['estimated_USD'])
    def total(keys):
        return {k:sum(jobs[key][k]for key in keys)for k in ('grams','seconds','cost_USD')}
    old=load(K20/'holder/verified.json')['job']
    assert jobs['holder']['grams']<old['grams']
    # Separate electronics branch may move or be absent. Save the source-matched boundary as evidence.
    if sys.argv[1:]==['--record']:
        e=ROOT/'electronics/stack-01'
        sources={k:ref(e/(k+'.json'))for k in ('joint','joint-static','delta','joint-captures')}
        joint,static,delta,cap=(json.loads(read(v))for v in sources.values())
        assert all(v==selected21()[k]for k,v in joint['inputs'].items())and not joint['cut_four_arm_bores']
        assert delta['source']==static['source']==sources['joint'] and delta['model']==joint['model']==cap['model']
        read(joint['model'])
        assert not delta['overlap'] and delta['exact_count']==len(delta['exact'])==226
        assert all(v[-1]<=.00001 for v in delta['exact'].values())
        ext=dict(references=sources,inputs=joint['inputs'],model=joint['model'],exact=delta['exact_count'],overlap=delta['overlap'],
                 pitch=static['pitch'],mass_cases=static['mass']['examples'],photos=cap['images'])
    else:ext=load(D/'register.json')['electrical_snapshot']
    assert all(v==selected21()[k]for k,v in ext['inputs'].items())
    return dict(release=False,scope='K21 disconnected fit study. Arm hardware and dock separate. No real pack qualification.',
       assembly=review['model'],bench=load(D/'bench/views.json')['model'],inherited=ref(K20/'register.json'),
       unchanged_inputs=ref(K20/'fit/verified.json'),drivetrain=base['stack_mm'],parts=parts,jobs=jobs,
       hardware=dict(cradle=['4 M4x20','4 flat washers','4 AF7 nuts'],shoe=['4 M4x12','4 flat washers','4 AF7 nuts','2 webbing loops 10 x 0.8 envelope'],
            gate='Replace both rear M4x12 with M4x20. Same nuts and washers. No dock.',
            arm_reservation='4 M4x16 with washers and nuts in S02 only.'),
       pair_report=ref(D/'scan.json'),centers=ref(D/'centers.json'),studies=studies,electrical_snapshot=ext,
       battery=total(['cradle','shoe']),bench_lower=total(['cradle','shoe','gate']),bench_frame_and_lower=total(['chassis','cradle','shoe','gate']),
       holder_savings=dict(grams=old['grams']-jobs['holder']['grams'],seconds=old['seconds']-jobs['holder']['seconds']))
if __name__=='__main__':
    out=D/'register.json'
    v=book()
    if sys.argv[1:]==['--record']:
        assert not out.exists()
        save(out,v)
    assert load(out)==v
    print('Verified',len(v['parts']),'parts and references,',len(v['jobs']),'plates,',sum(i['operations']for i in v['studies'].values()),'service operations, 292 scan operations')
    print(v['battery'],v['bench_lower'],v['bench_frame_and_lower'],v['holder_savings'])
