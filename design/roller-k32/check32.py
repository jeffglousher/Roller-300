"""Validate the K32 study read-only. Never start the slicer, GUI, printer or electronics."""
from scan32 import *
from balance32 import estimate

PLANS={
    'seats':'71a5d01bf764e1f368eb92a39a3d5681983cc2893064af471cfc1bc5147d1765',
    'service':'37684ee639930029cd449a4f21fd6a7bbb04ff993bafb01f27ff826d54fe3b38',
    'attitude':'bed2c0916bfbb86f98ab826fbdc8b061fbae0d46ebb567c86408a1fd20651838',
    'reach':'0f96c19ad6ecab2a040b6f2ca1c1a95905ef44198bfe40a60e1dd4b28437392e',
}


def box(t):
    return t['bbox_min'],t['bbox_max']


def gap(a,b):
    return math.hypot(*(max(l-v,u-h,0)for l,h,u,v in zip(*a,*b,strict=True)))


def moved(n):
    return [[x+SHIFT,y,z]for x,y,z in S05['poses'][n]]


def package(v):
    files=stock()
    assert v['files']==files and v['model']==k.ref(MODEL) and v['source']==V['model']
    d=k.native(v['model'])
    template=assemble(files)
    for key in ('document','assembly','body_features','visibility','body_appearances'):
        assert d[key]==template[key],key
    assert d['views'][:64]==template['views'] and len(d['views'])==70
    assert d['views'][-1]['visible_body_ids']==v['active']==sorted(ACTIVE)
    assert v['views']==[i['name']for i in d['views']]
    assert v['features']==len(d['document']['history']['features'])==len(d['body_features'])==89
    assert all(row['status']['state']=='ok'for row in d['document']['history']['features'])
    r=k.load(F/'reopen.json')
    assert r['matched'] and r['unchanged'] and r['model']==v['model']
    assert r['runtime']==v['runtime']==V['runtime'] and r['script']==v['script']
    k.read(r['script'])
    assert r['reopen']['feature_count']==89 and r['reopen']['named_views']==70 and r['reopen']['error_count']==0
    for (i,name),photo in zip(enumerate(VIEWS,64),r['captures'],strict=True):
        assert photo==dict(view=v['views'][i],photo=k.ref(F/(name+'.png')))
    assert k.load(D/'balance.json')==estimate()


def print_check():
    b=k.load(DATA/'build.json')
    d=k.native(b['model'])
    assert len(d['document']['history']['features'])==b['features']==147
    assert all(t['status']['state']=='ok'for t in d['document']['history']['features'])
    assert b['views']==[v['name']for v in d['views']] and len(d['views'])==5
    p=b['part']
    assert k.read(p['step']).count(b'MANIFOLD_SOLID_BREP(')==1
    m=p['mesh']
    assert m['connected_components']==1 and m['boundary_edge_count']==m['nonmanifold_edge_count']==0
    assert box(b['replay'][0])==([-116,-63,30],[34,63,82])
    s=k.load(DATA/'slice.json')
    for key in ('project','source','script','result','template'):
        k.read(s[key])
    assert s['source']==p['stl'] and s['geometry']['passed'] and s['placement_error']<.0001
    assert s['profile']==k.load(S/'slices.json')['profile'] and not s['support_paths']
    with zipfile.ZipFile(k.ROOT/s['project']['path'])as z:
        assert z.testzip() is None and not any(n.endswith('.gcode')for n in z.namelist())
        cfg=json.loads(z.read('Metadata/project_settings.config'))
        assert {n:cfg[n]for n in s['profile']}==s['profile']
        assert cfg['enable_support']=='0' and cfg['sparse_infill_pattern']=='gyroid'
    q=k.load(DATA/'result.json')
    pl,=q['sliced_plates']
    assert q['return_code']==0 and not pl['warning_message']
    assert sum(f['total_used_g']for f in pl['filaments'])==s['grams'] and round(s['grams'],2)==60.70
    assert s['seconds']==pl['total_predication'] and round(s['seconds'])==7503


def check_scan(v,p):
    t=k.load(F/'scan.json')
    k.read(t['script'])
    assert set(p)==TAKE and len(TAKE)==70
    assert t['model']==v['model'] and t['runtime']==v['runtime'] and t['source']==k.ref(F/'views.json')
    assert t['restored'] and t['controls']==70 and t['padding']==.501 and t['close']==48 and t['pairs']==1239
    strikes=[]
    for j,(pair,row)in enumerate(zip(pairs(p),t['rows'],strict=True)):
        assert tuple(row['pair'])==pair and row['block']==j//32
        a,b=pair
        m=row['result_metrics']
        empty=row['empty_native_topology']
        k.old.check20.topology(row,100+j%32,empty,m)
        if a==b:
            assert not empty and all(math.dist(x,y)<.01 for x,y in zip(box(m),box(p[a])))
        elif not empty:
            strikes.append([a,b])
    assert strikes==t['hits']==[[i,i+1]for i in range(81,89)]
    print('Delta scan',t['pairs'],'pairs,',t['close'],'native comparisons, eight consecutive cable joints')


def records(v):
    parts=v['files']|V['files']
    for name,digest in PLANS.items():
        r=k.load(D/(name+'.json'))
        assert r['runtime']==v['runtime'] and r['status']=='completed' and r['findings']==[]
        k.read(r['script'])
        g,=r['groups']
        assert g['source_metrics_preserved']
        for ref in g['imports']:
            key=ref['role']
            assert r['files'][key]==parts[key]==ref['file'] and ref['payload_sha256']==parts[key]['sha256']
        rows=g['native_boolean_ledger']
        plan=[(z['label'],z['operation'],g['expect_empty'][z['label']])for z in rows]
        assert k.sha(json.dumps(plan).encode())==digest and len(plan)==len(g['expect_empty'])
        assert g['controls']==[j for j,(_,_,empty)in enumerate(plan)if not empty]
        for j,(z,(_,_,empty))in enumerate(zip(rows,plan,strict=True)):
            assert z['id']==j
            k.old.check20.topology(z,z['scratch_body_id'],empty,z['result_metrics'])
        print(name,len(plan),'operations,',len(g['controls']),'positive controls')


def bounds(p):
    assert (SHIFT,REAR,FRONT,BANDS,TILT,WALL)==(12,-116,31,(-79,-37),13,-190)
    for i in TAKE-CHANGED:
        assert p[i]==V['metrics'][str(i)]
    for i,n in [(62,'A110B'),(71,'Band -91'),(72,'Band -49'),(73,'C1 boot'),(74,'A1903'),
                (75,'Dock backing'),(76,'Dock stop -1'),(77,'Dock stop 1')]:
        assert all(math.dist(u,v)<.002 for u,v in zip(box(p[i]),moved(n)))
    assert box(p[61])==([-116,-63,30],[34,63,82])
    groups=S05['groups']
    old={i for g in ('station','bank cable','loom PD','arms','drive','tie','checks','battery','straps','M4')
         for i in groups[g]}
    other={n:b for n,b in S05['poses'].items()if S05['parts'][n] not in old and n!='hub Original'}
    assert len(other)==248
    access={n:moved(n)for n in S05['poses']if n.startswith(('Grip ','Thread ','Pack sweep','Plug release'))}
    extra={i:box(p[i])for i in CHANGED}|access
    contacts={(i,n)for i,a in extra.items()for n,b in other.items()if gap(a,b)<.001}
    # These are the ONLY unscreened S05 pairs. Native checks in service and reach cover them.
    expected={(61,'FC 5'),(61,'RUN 4'),(61,'RUN 5'),(62,'FC 5'),(89,'J2 C exposed'),
              ('Pack sweep','FC 5'),('Plug release','RUN 2')}
    assert contacts==expected|{(61,n)for n in other if n.startswith(('Bolt Arm','Nut Arm','Washer Arm'))}
    assert len(contacts)==19
    for i in range(84,90):
        assert all(math.dist(x,y)<.002 for x,y in zip(box(p[i]),S05['poses']['PD '+str(i-80)]))
    for key,b in access.items():
        if key=='Pack sweep':
            fixed=TAKE-STATION-CABLE-{61,62,71,72,31,63,64}
        elif key=='Plug release':
            fixed=TAKE-STATION-CABLE-{31,61,62,63,64}
        else:
            fixed=TAKE-STATION-{31,32,33,61,71,72}
        assert all(gap(b,box(p[i]))>.001 for i in fixed),key
    # A straight level-floor approach at matched fixed pitch. In axle coordinates, when
    # separated by s > 0 horizontally, all robot points are +s*cos(TILT) farther forward.
    assert min(p[i]['bbox_min'][0]for i in TAKE-STATION)==REAR
    assert min(b[0][0]for b in other.values())>REAR
    assert max(p[i]['bbox_max'][0]for i in STATION)==REAR and math.cos(RAD)>0
    roll=prior.D.parent/'roller-k23/roll.json'
    assert k.ref(roll)['sha256']=='d7a35321df71c98a424bde2a8d7efc2a8e213f17a144f41a40a1b08919fdab2e'
    y=min(min(abs(a[1]),abs(b[1]))for n,(a,b)in S05['poses'].items()
          if n.startswith(('left ','right ')) and n.split()[1].startswith(('wheel','rim','trim','tread')))
    assert y>108.399 and max(abs(t[1])for i in STATION for t in box(p[i]))==90
    assert max(abs(t[1])for i in STATION-{80}for t in box(p[i]))==76
    print('Matched straight approach, wall strip lateral margin %.2f mm, backing %.2f mm'%(y-90,y-76))
    assert min(123-hi[0]*math.sin(RAD)+(lo[2]-123)*math.cos(RAD)
               for lo,hi in [*(box(p[i])for i in TAKE-STATION),*other.values()])>10
    for i in (78,79):
        mn,mx=box(p[i])
        assert abs(mn[0]-min(wall_x(14),wall_x(106)))<.001 and mx[0]==BACK
        assert (mn[2],mx[2])==(14,106)
    assert k.load(G/'index.json')['length']==sum(map(math.dist,PD,PD[1:]))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Require assertions')
    v=k.load(F/'views.json')
    p={int(i):q for i,q in v['metrics'].items()}
    package(v)
    print_check()
    check_scan(v,p)
    records(v)
    bounds(p)
    print('K32 mechanical study verified. Physical fit, actual hang angle and dock registration open.')
