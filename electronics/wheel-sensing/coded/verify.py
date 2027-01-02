"""Check the coded design from native mesh through offline timestamp replay."""
from pathlib import Path
import csv, io, itertools, json, math, re, subprocess, sys, tempfile
from zipfile import ZipFile
import numpy as np
from coded_plates import p, ref, load, read, save, compose, CONF
from make import D, SUPPORT, WHITE, widths, pattern, mesh_review
from validate_axial import bounds, mesh
R=D.parent/'recessed'
H=D.parents[1]/'installed-s05/hub-r10'


def faces(tris, sizes):
    # A flat radial end face is two triangles at one polar angle. Confirm the
    # outward normal flips from a white start to a white end at each boundary.
    angles = np.degrees(np.arctan2(123-tris[:,:,2],tris[:,:,0])) % 360
    flat = np.ptp(angles,axis=1)<.005
    cut = tris[flat]
    norm = np.cross(cut[:,1]-cut[:,0],cut[:,2]-cut[:,0])
    alpha = np.mean(angles[flat],axis=1)
    order = np.argsort(alpha)
    tangent = np.radians(alpha)
    facing = norm[:,0]*np.sin(tangent)+norm[:,2]*np.cos(tangent)
    edges = np.cumsum([0.]+sizes[:-1])
    assert len(cut)==len(edges)*2
    assert np.allclose(alpha[order], np.repeat(edges,2), atol=.0001,rtol=0)
    assert np.all(np.sign(facing[order])==np.repeat([1,-1]*(len(edges)//2),2))
    return np.round(alpha[order][::2],3).tolist()


def discrimination(edges):
    # Independent of the decoder, compare all starting sectors in both directions.
    # Compare only like initial colors. Eliminate absolute speed by a scale ratio.
    sizes=np.diff(edges+[360]).tolist()
    assert sizes==widths
    trials=(D/'trials.rs').read_text('utf8')
    refs=re.search(r'const FACES:.*?=\s*\[([^\]]*)\];',trials,re.S)[1]
    assert [int(n)/2 for n in re.findall(r'\d+',refs)]==edges+[360]
    stats={}
    for n in (3,4,5):
        words=[(i,d,np.array([sizes[(i+d*k)%48] for k in range(n)]))
               for i in range(48) for d in [-1,1]]
        direction=position=math.inf
        for (i,d,a),(j,e,b) in itertools.combinations(words,2):
            if i%2!=j%2: continue
            ratio=(a/b).max()/(a/b).min()
            position=min(position,ratio)
            if d!=e:direction=min(direction,ratio)
        worst=max(sum(sizes[(i+d*k)%48] for k in range(-1,n)) for i,d,_ in words)
        stats[str(n)]=dict(min_opposite_ratio=round(float(direction),6),
                           min_distinct_ratio=round(float(position),6),
                           max_degrees_including_partial=worst)
    assert stats['3']['min_opposite_ratio']==stats['4']['min_distinct_ratio']==1.
    assert stats['4']['min_opposite_ratio']>1.20**2
    assert stats['5']['min_distinct_ratio']>1.20**2
    return stats


def pincheck():
    # Compare the actual R10 copper pad names, pin export and populated BOM.
    pins={(r,p):net for r,p,_,net in list(csv.reader((H/'pins.csv').read_text('utf8').splitlines()))[1:]}
    bom={ref:row['Comment'] for row in csv.DictReader((H/'review-bom.csv').read_text('utf-8-sig').splitlines())
         for ref in row['Designator'].split(',')}
    pads={}
    for fp in (H/'Hub.kicad_pcb').read_text('utf8').split('\n\t(footprint ')[1:]:
        name=re.search(r'\(property "Reference" "([^"]+)"',fp)[1]
        for pad in fp.split('\n\t\t(pad "')[1:]:
            p=pad.split('"')[0]
            net=re.search(r'\(net "([^"]+)"\)',pad.split('\n\t\t)')[0])
            if net:pads[name,p]=net[1].lstrip('/')
    for j,r,side,pin in [('J5','R18','L','18'),('J6','R19','R','16')]:
        for table in (pins,pads):
            assert [table[j,k] for k in '123']==['GND','PI_3V3','TACH_'+side]
            assert (j,'4') not in table
            assert table[r,'1']=='TACH_'+side and table[r,'2']==table['J1',pin]=='RPM_'+side
        assert bom[j]=='BM03B-SRSS-TB' and bom[r]=='RC0603FR-071KL'
    assert pins['J1','15']==pins['J1','29']=='NC' and len(bom)==56
    assert all(pads['J1',k].startswith('unconnected-') for k in ['15','29'])
    return load(H/'comparison.json')['feedback']


def software(edges,register):
    # Exercise the actual Rust API AND the CSV path with mesh-derived timestamps.
    with tempfile.TemporaryDirectory(dir=D) as t:
        exe=Path(t)/'tests.exe'
        replay=Path(t)/'replay.exe'
        def build(src,out,*flags):
            subprocess.run(['rustc','--edition=2021','-Dwarnings','-O',*flags,D/src,'-o',out],
                           check=True,cwd=t)
        build('reader.rs',exe,'--test')
        tests=subprocess.run([exe,'--nocapture','--test-threads=1'],check=True,
                             text=True,stdout=subprocess.PIPE,cwd=t).stdout
        assert 'test result: ok. 10 passed' in tests
        print(tests,flush=True)
        build('replay.rs',replay)
        rows=['ns,side,event,seq']
        # Scan from the first printed boundary in the increasing code direction.
        # Same trace on opposite sides must yield opposite vehicle-relative signs.
        for i,deg in enumerate(edges+[360]):
            ts=round(deg/180*1e9)
            for side in 'LR':
                rows.append(f"{ts},{side},{'white' if i%2==0 else 'black'},{i+1}")
        rows.extend(['2000000001,R,reset,','2500000000,L,poll,'])
        result=subprocess.run([replay],input='\n'.join(rows)+'\n',text=True,stdout=subprocess.PIPE,
                              cwd=t,check=True)
        got=list(csv.DictReader(io.StringIO(result.stdout)))
        assert len(got)==100
        for i in range(49):
            for row,sign in zip(got[i*2:i*2+2],(-1,1)):
                if i<4:assert row['state']=='Unknown' and not row['direction']
                if 4<=i<8:assert row['state']=='Tentative' and not row['rpm']
                if i>=8:
                    assert row['state']=='Tracking' and float(row['rpm'])==sign*30
                    assert float(row['angle_deg'])==(sign*edges[i%48])%360
                    assert float(row['travel_deg'])==sign*(edges+[360])[i]
        assert [r['state'] for r in got[-2:]]==['Unknown','Quiet']
        assert all(not r['angle_deg'] and not r['rpm'] for r in got[-2:])
        from review_checks import verify_review
        return dict(review=verify_review(edges,build,replay,register),replay_rows=len(got),tests=[s for s in tests.splitlines() if s.startswith('test tests::')])


def audit():
    assert __debug__
    data=dict(physical_test=False,release=False,files=[],projects={})
    def register(path):
        data['files'].append(ref(path))
        return load(path) if path.suffix=='.json' else None
    for path in sorted(D.glob('*.py'))+sorted(D.glob('*.rs')):register(path)
    for path in [pattern,R/'optical_plates.py',R/'track.py',R/'validate_axial.py',
                 H/'Hub.kicad_pcb',H/'pins.csv',H/'review-bom.csv',H/'comparison.json']:
        register(path)
    data['R10']=pincheck()
    wc=register(D/'wheel/captures.json')
    assert wc['errors']==0
    for view in wc['images'].values():read(view)
    parts=p.items()
    for key,num in [('wheel',24),('coupon',4)]:
        native=register(D/key/'wheel.json')
        job=register(D/(key+'-slice.json'))
        register(D/(key+'-top.png'))
        if key=='wheel':
            assert wc['model']==native['model']
            assert parts['wheel']['step']==native['wheel'] and parts['wheel']['stl']==native['shape']
        for file in (native['code'],native['base'],native['pattern'],native['model'],job['project'],job['parent']):read(file)
        for label,m in native['meshes'].items():
            reviewed=mesh_review(read(m['file']))
            assert reviewed==m['checks'] and not reviewed['boundary_edge_count'] and not reviewed['nonmanifold_edge_count']
            assert reviewed['connected_components']==(num if label=='marks' else 1)
        assert native['angles_deg']==widths[:2*num]
        mark_mesh=mesh(native['meshes']['marks']['file'])
        edges=faces(mark_mesh,widths[:2*num])
        if key=='wheel':
            read(native['wheel'])
            read(native['shape'])
            data['angles']=edges
            data['windows']=discrimination(edges)
            data['rust']=software(edges,register)
        x,y,z=mark_mesh.reshape(-1,3).T
        rr=np.hypot(x,z-123)
        assert np.allclose([rr.min(),rr.max(),y.min(),y.max()],[93,101,127.5,128.3],atol=.001)
        assert set(WHITE)=={(r,y) for r in (93,101) for y in (127.5,128.3)}
        assert all(93<=r<=101 and 127.5<=y<=140.3 for r,y in SUPPORT)
        with tempfile.TemporaryDirectory(dir=D)as td:
            f=Path(td)/'recompose.3mf'
            assert compose(key,f)==job['transform']
            with ZipFile(f)as z,ZipFile(D/('K23-'+key+'-coded.3mf'))as orig:
                assert orig.testzip()is None and set(z.namelist())==set(orig.namelist())
                assert all(z.read(n)==orig.read(n) and 'gcode' not in n for n in z.namelist())
                cfg=json.loads(z.read(CONF))
                assert cfg['enable_support']=='0' and cfg['layer_height']=='0.2'
                assert cfg['filament_type']==['PETG','PETG'] and cfg['filament_colour']==['#000000','#FFFFFF']
        m=job['measurements']
        assert m['layer_examined']==64 and m['samples']==30*num and m['white_layers']==[61,62,63,64]
        assert m['max_expected_distance_mm']<.36 and m['min_other_distance_mm']>1
        assert m['tower_to_bounded_print_mm']>2 and not job['summary']['warning_message']
        assert job['summary']['filament_change_times']==4
        data['projects'][key]=m
    # K23 loads AF7 nuts from the chassis side. Use the circumscribed circle
    # along the entire axial approach, independently of the nut orientation.
    service=register(p.D/'rim.json')
    text=read(service['script']).decode()
    assert "a.nut('Access AF7',7,111.1,123,85,132.9)" in text
    assert service['files']['wheel']==parts['wheel']['step'] and service['status']=='completed' and not service['findings']
    nut_margin=111.1-7/math.sqrt(3)-101
    assert nut_margin>6 and 111.1-3.5-101>6
    for name in ('rim-ring','tread'):
        s=parts[name]['stl']
        data['files'].append(s)
        assert bounds(mesh(s))[0].min()>101
    fit=register(R/'mount.json')
    read(fit['script'])
    scene=json.loads(read(fit['source']))
    assert len(fit['checks'])==26 and len(scene['parts'])==fit['base_poses']==352
    assert all(v[1]==0 for row in fit['checks'].values() for v in row['nearby'].values())
    cable=min(v[0]for k,row in fit['checks'].items()if 'lead' in k for v in row['nearby'].values())
    assert cable>=1
    # Added matter is enclosed in a filled 93..101 mm annulus at |Y|>=127.5.
    # Check both rotations and straight withdrawal, including 1 radial and 3 axial
    # allowances on the wheel. Use unbounded axial extent outboard.
    fixed={k:v for k,v in scene['poses'].items() if k.split(' ')[-1] not in ('tread_contact','rim-ring','wheel')}
    fixed.update({k:r['bounds'] for k,r in fit['checks'].items()})
    a,b,_,c=bounds(np.asarray(list(fixed.values())))
    assert np.all((a>102)|(b<92)|(c<124.5))
    # Test the actual derivative at all phases by revolving every triangle's
    # R/Y bounds. A lower bound on distance uses the larger of axial and radial
    # separation. Apply the same allowances to the wheel, not to the fixed parts.
    w=load(D/'wheel/wheel.json')
    tris=np.concatenate([mesh(f['file']) for f in w['meshes'].values()]+
                        [mesh(parts[i]['stl'])for i in ['tread','rim-ring']])
    r0,r1,y0,_=bounds(tris)
    distances={}
    for name,row in fit['checks'].items():
        i,o,_,y=bounds(np.asarray([row['bounds']]))
        gap=np.maximum(np.maximum(r0-1-o,i-r1-1),y0-3-y).min()
        assert gap>5.8,(name,gap)
        distances[name]=round(float(gap),3)
    assert math.hypot(65,fit['z']-123)==97
    for side in ('L','R'):
        lo,hi=fit['checks'][side+' head space']['bounds']
        assert abs(max(abs(lo[1]),abs(hi[1]))-114.1)<.001
    data.update(nut_AF7_approach_margin_mm=round(nut_margin,3),min_lead_clearance_mm=cable,
                route_chords_mm={n:round(sum(map(math.dist,v,v[1:])),2)for n,v in fit['routes'].items()},
                original_housing_poses=fit['base_poses'],radial_allowance_mm=1,axial_allowance_mm=3,
                swept_mesh_lower_bounds_mm=distances,reader_gap_range_mm=[10.4,16.4],sensor_axis='axle',
                arc_sizes_mm=[round(97*math.radians(x),3) for x in sorted(set(widths))],full_cycles=24)
    return data

if __name__=='__main__':
    report=audit()
    if sys.argv[1:]==['--record']:
        assert (D/'review/before/verification.json').is_file()
        save(D/'verification.json',report)
    assert report==load(D/'verification.json')
    print(report['windows'],min(report['swept_mesh_lower_bounds_mm'].values()))
