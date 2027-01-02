"""Read-only, fail-closed checks for the matched K38 exports, native records and profiles."""
import csv
from full38 import *
from clear38 import clearance
from scan38 import plan, expected
from plate38 import LAYOUT, FILES, pack, PROFILE, profile
import re


def topology(t):
    m=t.get('result_metrics',t.get('metrics'))
    yes=not t['empty_native_topology']
    assert yes==(t['native_topology_counts']['faces']>0)==(m['triangle_count']>0)==(m['vertex_count']>0)
    assert len(t['full_topology_sha256'])==64
    return yes


def model_checks():
    assert __debug__
    refs=sources()
    t=k.load(P/'seats.json')
    assert t['sources']==refs and t['radius']==R==27.54
    k.read(t['script'])
    for role,prefix,count in [('lid','Race ',4),('frame','6907 pocket ',2)]:
        item=t[role]
        doc=k.native(item['model'])
        assert item['replayed'] and doc['views']==k.native(SRC[role]['model'])['views']
        arcs=[q['snapshot']for q in doc['sketches']if q['name'].startswith(prefix) and not q['name'].endswith('flats')]
        assert len(arcs)==count
        assert all(s['entities'][0][1]['radius']==R and s['params']['params'][0]['value']==2*R for s in arcs)
        if role=='lid':
            assert [s['extent']['distance'] for s in doc['extrudes'] if s['sketch_name'].startswith('Crown tangent ')]==[R,R]
    frame=k.load(D/'chassis/build.json')
    assert k.native(frame['model'])['views'][:4]==k.native(B['model'])['views']
    assert frame['seats']==k.ref(P/'seats.json')
    assert frame['parts']['lid']==t['lid']['parts']['lid']
    sample=k.load(D/'coupon/build.json')
    assert sample['sources']=={str(i):q for i,q in inputs().items()}
    skid=k.load(S/'build.json')
    assert k.native(skid['model'])['views'][:5]==k.native(K32['model'])['views']
    for build in (frame,sample,skid,t['lid'],t['frame']):
        assert build['replayed']
        k.read(build['model'])
        if 'script' in build:
            k.read(build['script'])
            assert build['runtime']==V['runtime']
        for n,item in build['parts'].items():
            assert k.read(item['step']).count(b'MANIFOLD_SOLID_BREP(')==1,n
            if 'mesh' in item:
                k.read(item['stl'])
                m=item['mesh']
                assert m['connected_components']==1 and not m['boundary_edge_count'] and not m['nonmanifold_edge_count']
    old=k.native(V['model'])
    src=V['model']
    for folder,index,features,views,changes in [(F,F/'views.json',89,74,set(REPLACE)),(D,DATA,92,77,set(PARTS))]:
        v=k.load(index)
        doc=k.native(v['model'])
        r=k.load(folder/'reopen.json')
        assert r['matched'] and r['unchanged'] and r['model']==v['model']
        assert r['script']==v['script'] and v['source']==src and v['runtime']==r['runtime']==V['runtime']
        k.read(v['script'])
        assert r['reopen']['error_count']==0
        assert r['reopen']['feature_count']==features==v['features']==len(doc['body_features'])
        assert r['reopen']['named_views']==views==len(doc['views'])
        assert doc['views'][:len(old['views'])]==old['views']
        assert v['views']==[q['name']for q in doc['views']]
        assert len({q['id']for q in doc['views']})==views
        assert set(map(int,v['files']))==changes
        for i,f in enumerate(doc['body_features'],1):
            if i in changes:
                assert k.read(v['files'][str(i)])==base64.b64decode(f['data_base64'])
            else:
                assert f==old['body_features'][i-1],i
        for photo in r.get('captures',[]):
            k.read(photo['photo'])
        if 'capture' in r:
            k.read(r['capture'])
        old,src=doc,v['model']
    # Bound the inherited full-wheel envelope by exact STEP identity and unchanged placement.
    roll=k.load(D.parent/'roller-k23/roll.json')
    assert roll['status']=='completed' and not roll['findings'] and roll['runtime']==V['runtime']
    assert roll['groups'][0]['source_metrics_preserved']
    for i,n in [(17,'wheel'),(19,'tread_contact'),(21,'rim-ring'),(23,'trim'),(48,'key'),(50,'nut')]:
        assert k.read(roll['files'][n])==base64.b64decode(doc['body_features'][i-1]['data_base64'])
    assert abs(roll['groups'][0]['poses']['rim-ring']['bbox_max'][1]-148.3)<.0001
    assert abs(296.6+2*sum([.30,.15,.40,.35,.20])-299.4)<1e-6
    print('Native source and export bindings, 77 views, matched treaded wheel and width budget')


def scans():
    old=k.load(F/'views.json')
    final=k.load(DATA)
    p={int(i):m for i,m in old['metrics'].items()}
    assert set(p)==TAKE
    for job,count in [('static',246),('joints',63),('clearance',79)]:
        r=k.load(F/(job+'.json'))
        k.read(r['script'])
        assert r['model']==old['model'] and r['views']==k.ref(F/'views.json') and r['runtime']==V['runtime']
        assert r['restored'] and not r['unexpected'] and r['queries']==len(r['rows'])==count
        tasks=clearance(job,p) if job=='clearance' else plan(job,p)
        hits=[]
        for t,q in zip(r['rows'],tasks,strict=True):
            assert tuple(t['query'])==q
            assert topology(t)==expected('races' if job=='clearance' else job,*q)
            if q[0]!=q[1] and topology(t):
                hits.append(list(q))
        assert hits==r['hits']
        if job=='static':
            assert len(hits)==12 and not any(DELTA.intersection(q[:2]) for q in hits)
    failed=k.load(F/'races.json')
    assert 'triangulate body 121' in failed['error'] and not failed['rows'] and not failed['restored']
    recovery=k.load(F/'recovery.json')
    for n in ('failed','clearance','script'):
        k.read(recovery[n])
    assert recovery['rejected_probe']==list(plan('races',{})[21])
    r=k.load(S/'scan.json')
    assert r['restored'] and not r['hits'] and r['model']==final['model'] and r['runtime']==V['runtime']
    k.read(r['script'])
    final_p={int(i):m for i,m in final['metrics'].items()}
    assert set(final_p)==TAKE_FINAL
    for i in TAKE-{61}:
        assert p[i]==final_p[i]
    close={q for q in k.candidates(final_p,final_p,.501) if set(PARTS).intersection(q)}
    work=sorted(close|{(i,i)for i in TAKE_FINAL})
    assert len(work)==93 and len(close)==20
    for t,q in zip(r['rows'],work,strict=True):
        assert t['pair']==list(q) and topology(t)==(q[0]==q[1])
    print('Static coverage, arch offsets, race clearance and controlled failure recovery')


def corridors():
    jobs={'access':54,'axles':28,'lift':16,'lidpath':33,'drive':35,'wheel':48,'witness':76,'checks':87}
    for job,count in jobs.items():
        r=k.load((S if job=='checks' else F)/(job+'.json'))
        model=k.load(S/'build.json' if job=='checks' else DATA if job=='drive' else F/'views.json')['model']
        assert model==r['model'] and r['runtime']==V['runtime'] and r['status']=='completed' and not r['findings']
        k.read(r['script'])
        if 'method' in r:
            k.read(r['method'])
        assert sum(len(g['native_boolean_ledger']) for g in r['groups'])==count
        for g in r['groups']:
            assert g['source_metrics_preserved'] and g['controls']
            for item in g['imports']:
                assert item['file']==r['files'][item['role']]
                k.read(item['file'])
                assert item['file']['sha256']==item['payload_sha256']
            labels=set()
            for row in g['native_boolean_ledger']:
                assert topology(row)!=g['expect_empty'][row['label']]
                assert row['label'] not in labels
                labels.add(row['label'])
            assert labels==set(g['expect_empty'])
            if job=='witness':
                for n in ('bearing1','bearing2'):
                    for direction in ('down','up','positive X','negative X'):
                        key=n+' '+direction
                        assert all(g['expect_empty'][key+t]for t in [' in moved steel',' in housing',' outside centered steel'])
                    assert g['expect_empty'][n+' down also blocked at -0.13']
    assert abs(height(r['first_angle_deg']))<1e-7 and r['remaining_at_stop_mm']>9.8
    assert abs(r['remaining_at_stop_mm']-height(r['first_angle_deg'],-116,30))<1e-7
    print('Matched swept regions and fasteners, race witnesses and skid contact')


def projects():
    for tag in [*LAYOUT,'skid']:
        path=S/'slice.json' if tag=='skid' else FILES/tag/'evidence.json'
        rec=k.load(path)
        for key in ('project','report','script'):
            k.read(rec[key])
        assert not rec['support_paths'] and not rec['warnings'] and rec['geometry']['passed']
        assert rec['engine']==pack.engine()
        report=k.load(k.ROOT/rec['report']['path'])
        plate,=report['sliced_plates']
        assert report['return_code']==0 and not plate['warning_message']
        assert abs(plate['filaments'][0]['total_used_g']-rec['grams'])<.02
        assert len(rec['geometry']['normal_parts'])==(2 if tag=='skid' else len(LAYOUT[tag]))
        for t in rec['geometry']['normal_parts']:
            k.read(t['stl'])
            assert t['pose_error_mm']<.0001 and t['maximum_vertex_coordinate_difference_mm']<.0001
        with zipfile.ZipFile(k.ROOT/rec['project']['path']) as z:
            assert z.testzip() is None and not any(n.endswith('.gcode') for n in z.namelist())
            cfg=json.loads(z.read(pack.CONF))
            assert cfg['print_sequence']=='by layer' and cfg['enable_support']=='0'
            assert cfg['filament_type']==['PETG'] and cfg['sparse_infill_pattern']=='gyroid'
            assert (cfg['wall_loops'],cfg['sparse_infill_density'])==(('4','15%') if tag=='skid' else ('1','5%'))
            if tag in ('sample','lower','lids'):
                assert z.read(PROFILE)==profile(tag)
                audit=k.load(path.parent/'paths.json')
                k.read(audit['script'])
                if 'parser' in audit:
                    k.read(audit['parser'])
                assert audit['project']==rec['project'] and audit['engine']==rec['engine']
                for name,rows in audit['observations'].items():
                    assert len(rows)==(4 if name=='lower' else 2)
                    for t in rows:
                        if name in ('seat','lower'):
                            assert t['bridge_lines']==26 and t['longest_mm']<7
                        else:
                            assert t['last_closed']==3.44 and t['first_open']==3.56
        print(tag,round(rec['grams'],2),'g',rec['seconds'],'s')
    assert k.load(S/'rejected-sequential/result.json')['return_code']==-63
    for n,cols in [('fit.csv',6),('parts.csv',4)]:
        with (D/n).open(encoding='utf-8',newline='')as f:
            for row in csv.reader(f):
                assert len(row)==cols,row
    for name in re.findall(r'\]\((.*?)\)',(D/'README.md').read_text(encoding='utf-8')):
        assert (D/name).is_file(),name
    assert sum(t.stat().st_size for t in D.rglob('*')if t.is_file())<24*1024**2


if __name__=='__main__':
    model_checks()
    scans()
    corridors()
    projects()
