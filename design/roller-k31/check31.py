"""Read-only checks on the K31 study, including the retained rejection cases."""
import re
from review31 import *


def check_scan(v, p):
    s=k.load(F/'scan.json')
    k.read(s['script'])
    assert s['restored'] and s['model']==v['model'] and s['runtime']==v['runtime']
    assert s['views']==k.ref(F/'views.json') and set(p)==set(WHOLE)-WHEELS
    assert s['pairs']==math.comb(len(p),2)==1275 and s['controls']==51 and s['padding_mm']==.501
    close=k.candidates(p,p,.501)
    assert s['close']==len(close)==137
    todo=sorted(close|{(i,i)for i in p})
    flags=[]
    for j,((x,y),row) in enumerate(zip(todo,s['rows'],strict=True)):
        assert row['block']==j//40 and row['pair']==[x,y]
        b=100+j%40
        hit=row['hit']
        if x==y:
            assert hit and all(math.dist(row['metrics'][n],p[x][n])<.01 for n in ('bbox_min','bbox_max'))
        elif hit:
            flags.append([x,y])
        data=None if hit else dict(body_id=b,faces=[],edges=[])
        rec=dict(empty_native_topology=not hit,full_topology_sha256=row['topology'],
                 native_topology_counts=dict(faces=row['faces'],edges=row['edges']),raw_native_topology=data)
        k.old.check20.topology(rec,b,not hit,row['metrics'])
    assert flags==s['flags']==[[1,3],[2,4],[63,66],[64,66]]


def assembly(v):
    files=get_stock()|{n:k.ref(F/(n+'.step'))for n in ('hub','board')}
    assert v['files']==files and v['model']==k.ref(MODEL) and v['source']==K30['model']
    k.read(v['script'])
    base=k.load(P/'build.json')
    k.read(base['script'])
    assert PRIOR['replayed'] and base['replayed'] and base['prior']==PRIOR['model']
    assert base['features']==len(k.native(base['model'])['document']['history']['features'])==120
    for part in base['parts'].values():
        assert k.read(part['step']).count(b'MANIFOLD_SOLID_BREP(')==1
        k.read(part['stl'])
        m=part['mesh']
        assert m['connected_components']==1 and m['boundary_edge_count']==m['nonmanifold_edge_count']==0
    d=k.native(v['model'])
    planned=compose(files)
    for n in ('document','body_features','visibility','body_appearances','assembly'):
        assert d[n]==planned[n],n
    assert v['features']==len(d['body_features'])==70 and d['views'][:58]==planned['views']
    assert len(v['views'])==64 and v['views']==[j['name']for j in d['views']]
    assert all(j['status']['state']=='ok'for j in d['document']['history']['features'])
    assert d['views'][58]['visible_body_ids']==v['active']==WHOLE
    q=k.load(F/'reopen.json')
    assert q['model']==v['model'] and q['runtime']==v['runtime']==base['runtime']==PRIOR['runtime']
    assert q['matched'] and q['unchanged'] and q['reopen']['error_count']==0
    assert q['reopen']['feature_count']==70 and q['reopen']['named_views']==64
    for photo,(i,n)in zip(q['captures'],VIEWS,strict=True):
        assert photo==dict(view=v['views'][i],photo=k.ref(F/(n+'.png')))
    roll=D.parent/'roller-k23/roll.json'
    assert k.ref(roll)['sha256']=='d7a35321df71c98a424bde2a8d7efc2a8e213f17a144f41a40a1b08919fdab2e'
    proof=k.load(roll)
    assert proof['runtime']==v['runtime'] and proof['status']=='completed' and not proof['findings']
    for b,n in [(17,'wheel'),(19,'tread_contact'),(21,'rim-ring'),(23,'trim')]:
        assert proof['files'][n]==files[n]
        assert base64.b64decode(d['body_features'][b-1]['data_base64'])==k.read(files[n])
    check_scan(v,{int(i):r for i,r in v['metrics'].items()})


def separation():
    assert k.ref(k.ROOT/'electronics/stack-05/assembly.json')['sha256']=='48d83cb79106fba28eac9e3781c2761ba18f6dac4a4e419c9d3c439ca5ca4de9'
    p=S05['poses']
    keep={n:box for n,box in p.items() if not n.startswith(('left','right','frame'))}
    assert len(keep)==303
    # Conservative bounding boxes. Include the S05 dock and all recorded service envelopes.
    plates=[([-94,b,29],[94,e,217])for b,e in [(-82.5,-78.5),(78.5,82.5)]]
    ears=[([a,b,105],[d,e,133])for a,d in [(-74,-58),(58,74)]for b,e in [(-82.5,-67),(67,82.5)]]
    tools=[([a-4.5,b-4.5,133],[a+4.5,b+4.5,270])for a in (-66,66)for b in(-73,73)]
    def distance(a,b):
        return math.hypot(*(max(l-u,v-h,0)for l,h,v,u in zip(*a,*b,strict=True)))
    for boxes,expected in [(plates,2.2),(ears,1.1),(tools,3.6111)]:
        least=min((distance(a,b),n) for a in boxes for n,b in keep.items())
        assert abs(least[0]-expected)<.0001,least
        print('S05 box screen',least[1],round(least[0],3),'mm')
    width=p['left rim-ring'][1][1]-p['right rim-ring'][0][1]
    assert abs(width-296.6)<.001 and 300-width-2*.30>2.799
    assert p['Slot frame'][0]==[-128,-63,30]
    angle=math.degrees(math.asin(123/math.hypot(128,93))-math.atan2(93,128))
    assert 15.02<angle<15.03
    print('Rear pad to floor at %.3f degrees, rigid full wheels' % angle)

    house=[([-x,min(s*y,s*z),82],[x,max(s*y,s*z),154])
           for x,y,z in ((25.5,0,56.9),(31,56.9,79.8),(41.5,79.8,127.5)) for s in (-1,1)]
    nearest=min((distance(a,b),n) for a in house for n,b in keep.items()
                if n.startswith(('PI ','FC ','RUN ','PD ','PWM','J','C1 boot')))
    assert nearest[1]=='FC 6' and .75<nearest[0]<.751


# Expected native operation names, types, order and predicates for each completed run.
PLANS={
    'drive':'34ddcd02b4438c1e4a69b382c87374303f12a039c2773d1a22772872b0a31b2b',
    'joints':'7acddb9c6b04f612039fb3714d8a8601a235fa75aaec7850e2e0b99628ed090c',
    'fit':'64850d93f33d4136402a2015458051acaf0028fe8e69fd37c39dc085b1161d2b',
    'integrated/recheck':'d868be1dc8b930d8f849b06776731a918013f3bafe81c5bace00584a94ad4c0c',
    'integrated/board':'0b3466cac8d285503a4cc6cc7c3dd0a861f1ca271f34448d03b6acfdde33cde9',
    'integrated/expanded':'dddf1a6b462149702eaa75fdd58e7c070b38b20d7a645b9d689d08bc2a55b02f',
    'integrated/pitch':'3d7390304fbbcbe501c178e4550bc8deca164888233e00c170616ec5c41497ee',
}
FINDINGS={
    'fit':['base vs Left','base vs Right'],
    'integrated/board':['actual component volume inside gauge'],
    'integrated/expanded':['actual board inside offset gauge'],
}


def records(v):
    uncut=PRIOR['parts']['base']['step']
    failed=k.load(P/'clearance.json')
    assert failed['status']=='failed' and 'Sketch name' in failed['error']
    k.read(failed['script'])
    for name,digest in PLANS.items():
        t=k.load(D/(name+'.json'))
        assert t['runtime']==v['runtime']
        k.read(t['script'])
        parts=v['files']|dict(uncut=uncut)
        if '/' not in name:
            assert t['model']==PRIOR['model']
            k.read(t['group_code'])
            parts['base']=uncut
        elif name=='integrated/recheck':
            assert t['model']==k.load(P/'build.json')['model']
        elif name=='integrated/pitch':
            for (n,a,z),(m,b) in zip(t['lowest_corner'],[(m,b) for b in (0,10,14.9,15.2,18)
                                                        for m in ('slot','pack')],strict=True):
                assert (n,a)==(m,b)
                angle=math.radians(a)
                assert abs(z-(123-128*math.sin(angle)-(93 if n=='slot' else 87)*math.cos(angle)))<1e-6
        else:
            assert t['model']==S05['model']
            src=k.native(t['model'])['body_features']
            f,=[f for f in src if f.get('body_id')==507]
            assert k.sha(base64.b64decode(f['data_base64']))==t['payload']
            assert t['moves']==[f for f in src if 507 in f.get('body_ids',[])]
            for key,xyz in zip(('bbox_min','bbox_max'),S05['poses']['G PCB'],strict=True):
                assert math.dist(t['board_metrics'][key],xyz)<.002
        g,=t['groups']
        assert g['source_metrics_preserved']
        for ref in g['imports']:
            key=ref['role']
            assert ref['file']==parts[key]==t['files'][key]
            assert ref['payload_sha256']==parts[key]['sha256']
        rows=g['native_boolean_ledger']
        plan=[(z['label'],z['operation'],g['expect_empty'][z['label']]) for z in rows]
        assert k.sha(json.dumps(plan).encode())==digest,name
        assert len(g['expect_empty'])==len(plan)
        assert g['controls']==[j for j,(_,_,empty) in enumerate(plan) if not empty]
        findings=[]
        for j,(row,(label,_,expected)) in enumerate(zip(rows,plan,strict=True)):
            assert row['id']==j
            empty=row['empty_native_topology']
            k.old.check20.topology(row,row['scratch_body_id'],empty,row['result_metrics'])
            if empty!=expected:
                findings.append(label)
        assert findings==t['findings']==FINDINGS.get(name,[])
        assert t['status']==('findings' if findings else 'completed')
        print(name,len(rows),'operations, retained findings',findings)


def slices():
    from plate30 import pack
    parts=k.load(P/'build.json')['parts']
    for tag,which,count,grams,seconds in [('arches','arch',2,51.37,5345),('lower','base',1,118.79,16753)]:
        t=k.load(D/'slices'/tag/'evidence.json')
        for key in ('project','script','report'):
            k.read(t[key])
        assert not t['support_paths'] and not t['warnings'] and t['margin_mm']>=3.19
        assert round(t['grams'],2)==grams and t['seconds']==seconds
        assert t['engine']==k.load(h.D/'slicing.json')['engine']
        for field in ('job_sha256','gcode_sha256'):
            assert re.fullmatch('[0-9a-f]{64}',t[field])
        g=t['geometry']['normal_parts']
        assert len(g)==count
        for item in g:
            assert item['role']==which and item['stl']==parts[which]['stl']
            assert max(item['pose_error_mm'],item['maximum_vertex_coordinate_difference_mm'])<.0001
        with zipfile.ZipFile(k.ROOT/t['project']['path']) as project:
            assert project.testzip() is None and not any(n.endswith('.gcode')for n in project.namelist())
            cfg=json.loads(project.read(pack.CONF))
            for n,value in dict(enable_support='0',wall_loops='1',infill_direction='22.5',
                    print_sequence='by layer',sparse_infill_density='5%',sparse_infill_pattern='gyroid',
                    printer_model='Bambu Lab X2D',filament_type=['PETG']).items():
                assert cfg[n]==value


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Checks require assertions')
    v=k.load(F/'views.json')
    assembly(v)
    separation()
    records(v)
    slices()
    print('K31 study consistent. Retained findings and physical gates remain open.')
