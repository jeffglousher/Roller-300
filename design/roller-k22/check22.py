"""Reconcile K22 saved CAD, fit gauges, mesh, interface screens and X2D job receipts."""
from interface22 import *
from scan22 import jobs
import struct

zones={'carrier':([-128,-63,29.2],[22,63,82]),'slide':([-298,-25,36],[19,25,80]),'feed':([-96.5,-31,0],[-43.5,31,185]),'release':([-101,-11,80.8],[-39,11,265.8]),'gate':([-135,-41,-10],[-104,41,277.2]),'plug':([19,-21,41],[75,21,75])}
def screen(bounds):
    return {k:sorted(n for n,(lo,hi)in bounds.items() if all(l-v<=.501 and u-h<=.501 for l,h,u,v in zip(*z,lo,hi))) for k,z in zones.items()}
def selected(e):
    groups={i:g for g,ids in e['groups'].items()for i in ids}
    omit={'checks','drive','station','tie','M4','sled','battery','bank cable','shoe bolts'}
    return {n:e['poses'][n]for n,i in e['parts'].items()if groups[i] not in omit and n!='hub Original'}
def mechanical(r):
    return {str(i):[r['poses'][str(i)][k]for k in ('bbox_min','bbox_max')]for i in r['installed']if i<=51}

def external():
    ext={}
    for path,name in [(E/'joint.json','S02'),(E3/'assembly.json','S03')]:
        data=load(path)
        read(data['model'])
        assert data['inputs']['frame']==files()['frame']
        ext[name]=dict(source=ref(path),model=data['model'],bounds=selected(data),
                       arms={k+'-arm':data['geometry'][n]['file'] for k,n in [('left','Arm 1'),('right','Arm -1')]})
        for row in ext[name]['arms'].values():read(row)
    c=load(E3/'clearance.json')
    t=load(E3/'k22.json')
    assert c['source']==ext['S03']['source'] and t['model']==c['model']==ext['S03']['model']
    assert t['parts']=={k:v['step']for k,v in parts().items()} and not t['overlap']
    assert len(t['pairs'])==26 and all(v[1]==0 for v in t['pairs'].values())
    m=c['exact']['RUN 2 / Plug release']
    assert m[0]=='access' and m[2]==0 and data['poses']['Plug release']==list(zones['plug'])
    ext['S03'].update(release=m,cross_check=t['pairs'],assembly_test=ref(E3/'clearance.json'),carrier_test=ref(E3/'k22.json'))
    return ext

def bores():
    b=load(D/'carrier/build.json')
    s=native(b['model'])['sketches']
    p=[(x,y)for y in (-49,49)for x in (-11,11)]
    l=[(x,y)for x in (-11,11)for y in (-34,34)]
    g=[(-111,y)for y in (-35.5,35.5)]
    assert (p,l,g)==(POINTS,LEGS,GATE)
    expected={k+' '+str(u):[*u,d]for k,d,seq in [('Access',10.4,p),('Limit',10.4,p),('Shank',4.5,p),('Gate',4.5,g),('S02 foot',4.5,l)]for u in seq}
    circles=[(a['name'],e)for a in s for _,e in a['snapshot']['entities']if e.get('type')=='circle']
    assert len(circles)==len(expected)==18 and set(dict(circles))==set(expected)
    for k,e in circles:
        x,y,d=expected[k]
        assert e['center']==dict(x=x,y=y) and abs(2*e['radius']-d)<1e-6,k
    carrier=b['parts']['carrier']
    m=carrier['mesh']
    assert m['connected_components']==1 and not (m['boundary_edge_count'] or m['nonmanifold_edge_count'])
    assert m['bbox_min_mm']==[-128,-63,30] and m['bbox_max_mm']==[22,63,82]
    tris=list(struct.iter_unpack('<12fH',read(carrier['stl'])[84:]))
    assert len(tris)==m['triangle_count']
    pts={t[j:j+3]for t in tris for j in (3,6,9)}
    down={}
    for t in tris:
        if t[2]>=-.001:continue
        xyz=[t[j:j+3]for j in (3,6,9)]
        z=round(xyz[0][-1],3)
        assert z in (30,71,71.2,71.4) and all(abs(c-z)<1e-4 for _,_,c in xyz)
        if z>30:assert any(all(math.hypot(a-x,b-y)<5.201 for a,b,_ in xyz)for x,y in p)
        down[str(z)]=down.get(str(z),0)+1
    rings=[]
    for seq,levels in [(p,[(30,10.4),(82,4.5)]),(l,[(30,4.5),(34,4.5)]),(g,[(30,4.5),(37.2,4.5)])]:
        for x,y in seq:
            for z,d in levels:
                arcs=sorted(math.atan2(b-y,a-x)for a,b,c in pts if abs(c-z)<1e-4 and abs(math.hypot(a-x,b-y)-d/2)<1e-4)
                assert len(arcs)>=32 and max(v-u for u,v in zip(arcs,arcs[1:]+[arcs[0]+math.tau]))<.2,(x,y,z)
                rings.append([x,y,z,d,len(arcs)])
    return dict(circles=expected,rings_xyzd_count=rings,downward_triangles_at_z=down)

def service(ext):
    result={}
    for k,n,control_count in [('translation',41,25),('straps',48,16),('mount',60,26),('s03-mount',60,26)]:
        v=load(D/(k+'.json'))
        e=ext['S03'if k=='s03-mount'else'S02']
        assert v['status']=='completed' and not v['findings'] and v['runtime']==K['runtime']
        assert v['files']==files()|e['arms'] and v['electrical']==e['source']
        for field in ('source','script','helper'):
            if field in v:read(v[field])
        g,=v['groups']
        assert g['source_metrics_preserved']
        for i in g['imports']:assert i['file']==v['files'][i['role']] and i['file']['sha256']==i['payload_sha256']
        rows=g['native_boolean_ledger']
        assert len(rows)==n==len(g['expect_empty']) and len(set(g['controls']))==control_count
        assert {x['label']:x['empty_native_topology']for x in rows}==g['expect_empty']
        assert {rows[i]['empty_native_topology']for i in g['controls']}==({False,True}if k=='translation'else{False})
        for x in rows:assert x['empty_native_topology']==(not any(x['native_topology_counts'].values()))
        result[k]=dict(operations=n,controls=control_count,report=ref(D/(k+'.json')))
    return result

def check(ext):
    r=load(D/'review/views.json')
    doc=native(r['model'])
    old=native(K['model'])
    assert r['runtime']==K['runtime'] and r['files']==files() and r['prior']==K['model']
    assert len(doc['body_features'])==len(r['poses'])==len(doc['document']['history']['features'])==67
    assert doc['body_features'][:51]==old['body_features'][:51] and doc['views'][:29]==old['views'][:29]
    assert len(doc['views'])==42 and [v['name']for v in doc['views']]==r['views']
    for row in [*r['inputs'],r['script'],*files().values()]:read(row)
    for k,i in r['added'].items():assert base64.b64decode(doc['body_features'][i-1]['data_base64'])==read(files()[k])
    for k,n in [('review',5),('finish',3)]:
        a=load(D/k/'reopen.json')
        h=a['reopen']
        assert a['model']==r['model'] and a['views_match'] and not h['error_count'] and h['feature_count']==67 and h['named_views']==42
        assert len(a['captures'])==n
        for photo in a['captures']:read(photo['photo'])
    assert a['unchanged']
    for k,n in [('carrier',199),('bands',14)]:
        b=load(D/k/'build.json')
        assert b['features']==n==len(native(b['model'])['document']['history']['features']) and b['status']=='replayed'
        assert b['runtime']==r['runtime']
        for row in b['inputs']:read(row)
    scan=load(D/'scan.json')
    pairs,ids,dock,bench=jobs(r)
    assert scan['source_preserved'] and scan['status']=='completed' and not scan['flags']
    assert scan['model']==r['model'] and scan['runtime']==r['runtime'] and scan['width_mm']==296.6
    assert len(dock)==scan['docked_candidates'] and len(bench)==scan['bench_candidates']
    assert len(pairs)==scan['tests']==len(scan['operations'])==56 and len(ids)==19
    assert pairs=={(v['a'],v['b'])for v in scan['operations']}
    for v in scan['operations']:
        assert v['empty_native_topology']==(v['a']!=v['b'])==(not any(v['native_topology_counts'].values()))
    for k in ('script','source','inherited','helper'):read(scan[k])
    assert load(K21/'scan.json')['flags']==[[1,3],[2,4]]
    hw=load(K21/'hardware.json')
    assert not hw['findings'] and hw['status']=='completed' and hw['files']['frame']==files()['frame']
    for xy in POINTS:assert hw['groups'][0]['expect_empty']['side nut '+str(xy)]
    screens={k:screen(v['bounds'])for k,v in ext.items()}
    screens['drive']=screen(mechanical(r))
    for k,q in screens.items():
        assert not (q['slide'] or q['feed'] or q['gate'])
        if k=='drive':
            assert q['release']==q['carrier']==['31'] and not q['plug']
        else:
            assert not q['release'] and q['plug']==['PD 1','PD 2','PD 3']+(['RUN 2']if k=='S03'else[])
            assert len(q['carrier'])==18 and all('Arm 'in name for name in q['carrier'])
    slices={}
    prior=load(K21/'register.json')
    for k,order,key in [('plate',['carrier'],'battery'),('bench',['gate','carrier'],'bench_lower')]:
        v=load(D/k/'verified.json')
        j=v['job']
        for row in [*j['files'],v['script'],v['helper'],v['parent']]:read(row)
        assert not load(ROOT/j['files'][2]['path'])['sliced_plates'][0]['warning_message']
        assert [p['name']for p in j['paths']['order']]==order
        f,=j['filaments']
        assert f['support_g']==f['prime_tower_g']==0 and f['material']=='PETG'
        s=j['settings']
        assert [s[a]for a in ('print_sequence','enable_support','layer_height','wall_loops','sparse_infill_density','sparse_infill_pattern')]==['by object','0','0.2','4','15%','gyroid']
        p=prior[key]
        slices[k]=dict(receipt=ref(D/k/'verified.json'),order=order,grams=j['grams'],seconds=j['seconds'],cost_USD=j['estimated_USD'],
                       saved_g=p['grams']-j['grams'],saved_seconds=p['seconds']-j['seconds'])
    evidence=[ref(x)for x in sorted(D.rglob('*'))if x.is_file() and x.suffix in {'.json','.py','.png'} and x.name!='register.json']
    return dict(assembly=r['model'],carrier=parts()['carrier'],frame=files()['frame'],gate=files()['gate'],
                runtime=r['runtime'],post_sets='4 M4x20',optional_dummy_gate_sets='2 M4x20',optional_arm_sets='4 M4x16',
                webbing='2 loose-ended 10 x 0.8 mm gauges, closure TBD',prior=ref(K21/'register.json'),hardware=ref(K21/'hardware.json'),
                slices=slices,bores=bores(),service=service(ext),zones_mm=zones,screens=screens,external=ext,evidence=evidence)

if __name__=='__main__':
    assert __debug__ and sys.argv[1:]in ([],['--record'],['--external'])
    dst=D/'register.json'
    if sys.argv[1:]==['--record']:
        assert not dst.exists()
        save(dst,check(external()))
    saved=load(dst)
    if sys.argv[1:]==['--external']:assert external()==saved['external']
    assert json.loads(json.dumps(check(saved['external'])))==saved
    print('K22 source, mesh, installed pairs, service, external snapshots and both X2D jobs agree')
    print(saved['slices'])
