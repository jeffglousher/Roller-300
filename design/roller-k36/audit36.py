"""Test the saved editable K36 project against native stock and actual extrusion paths."""
from plate36 import *
from collections import Counter

CHOICE='faces'
SETTINGS=options(5,top=4)|dict(minimum_sparse_infill_area='500')


def screen(blocks):
    # Positive extrusion only. Coordinates in the plate plane about the axle.
    ring=[]
    insert=[]
    collar=[]
    flats=[]
    support=Counter()
    cover=Counter()
    spokes=[[] for _ in range(8)]
    core=[0.]*8
    def turn(theta):
        return complex(math.cos(theta),math.sin(theta))
    for i,block in enumerate(blocks,1):
        assert re.findall(r'^; OBJECT_ID: (\d+)',block,re.M)==['8']
        wall=[]
        types=Counter()
        for (x,y,u,v),role in paths25.lines(block):
            if role=='Custom':continue
            p,q=complex(x-128,y-128),complex(u-128,v-128)
            mid=(p+q)/2
            r=abs(mid)
            length=abs(p-q)
            if role in ('Outer wall','Overhang wall'):
                wall.append((p,q))
            types[role]+=length
            if 4<=i<=47 and role=='Sparse infill':
                index=math.floor((math.atan2(mid.imag,mid.real)%(2*math.pi))/(math.pi/4))%8
                if 45<r<95:core[index]+=length
                if 114<r<122:support[index]+=length
            if i<=52 and r>35 and role in ('Bottom surface','Top surface','Bridge','Internal solid infill'):
                cover[i]+=length
        assert wall
        inner=[(p,q)for p,q in wall if max(abs(p),abs(q))<19]
        assert 101<sum(abs(p-q)for p,q in inner)<109,(i,'inner')
        if i<50:
            assert all(16.59<abs(p)<16.82 for p,q in inner)
        else:
            # Four extended flats around the drive socket at 45 degrees.
            for j in range(4):
                unit=turn((2*j+1)*math.pi/4)
                line=[(p/unit,q/unit) for p,q in inner if max(abs((p/unit).real-15.24),abs((q/unit).real-15.24))<.055]
                span=sum(abs(p-q) for p,q in line)
                assert span>11.8,(i,j,span)
                flats.append(min(a.real for a,b in line))
            insert.append(i)
        if i<=52:
            outer=[(p,q) for p,q in wall if min(abs(p),abs(q))>122]
            length=sum(abs(p-q) for p,q in outer)
            assert 768<length<773 and all(122.52<abs(p)<122.79 for p,q in outer),(i,length)
            # Check each outer track, reject a duplicated arc hiding a gap.
            angles=sorted(math.atan2(p.imag,p.real) for p,q in outer)
            assert max(b-a for a,b in zip(angles,angles[1:]+[angles[0]+math.tau]))<.055
            ring.append(length)
            # Both continuous edge tracks along each of eight spokes.
            body=[(p,q)for p,q in wall if 30<abs(p)<109 and 30<abs(q)<109]
            for j in range(8):
                unit=turn((j+.5)*math.pi/4)
                for sign in (-1,1):
                    edge=sign*(6.60 if i==1 else 6.76)
                    spans=[]
                    for a,b in body:
                        p,q=a/unit,b/unit
                        if max(abs(p.imag-edge),abs(q.imag-edge))<.06 and min(p.real,q.real)>0:
                            spans.append(sorted((p.real,q.real)))
                    x=40.
                    for lo,hi in sorted(spans):
                        if lo<=x+.12:x=max(x,hi)
                    assert x>=95,(i,j,sign,spans)
                    spokes[j].append(i)
            if 4<=i<=47:
                assert types['Sparse infill']>1600
        else:
            assert types['Sparse infill']==0,(i,types)
            assert types['Internal solid infill']+types['Top surface']>650,(i,types)
            assert 19.5<max(abs(p)for p,q in wall)<20.3
            collar.append(i)
    assert len(ring)==52 and len(collar)==33 and len(insert)==36
    assert all(len(v)==104 for v in spokes)
    assert min(core)>1200 and min(support[j]for j in range(8))>1200
    assert all(cover[i]>29000 for i in (1,2,3,48,49,50,51,52)),cover
    return dict(full_rim_layers=len(ring),rim_track_mm=[round(min(ring),3),round(max(ring),3)],
                checked_spoke_edges=sum(map(len,spokes)),four_flat_layers=len(insert),solid_collar_layers=len(collar),
                spoke_gyroid_path_mm=[round(x,2)for x in core],rim_gyroid_path_mm=[round(support[j],2)for j in range(8)],
                flat_min_centerline_radius_mm=round(min(flats),3))


def inertia(code,conf,mass):
    # Integrate actual deposited E on linear part moves as in K23. No travel or purge.
    header,body=code.split(b'; CHANGE_LAYER\n',1)
    assert header.rfind(b'M83')>header.rfind(b'M82') and b'\nM82' not in body
    scale=math.pi*(float(conf['filament_diameter'][0])/2)**2*float(conf['filament_density'][0])/1000
    x=y=None
    total=moment=debt=0.
    ignore=True
    for line in body.splitlines():
        if line.startswith(b'; FEATURE: '):
            ignore=line[11:].strip()in (b'Custom',b'Brim')
        elif line.startswith((b'G1 ',b'G2 ',b'G3 ')):
            a,b=x,y
            p={k:float(v) for k,v in re.findall(rb'\b([XYE])([-.0-9]+)',line.split(b';')[0])}
            x,y=p.get(b'X',x),p.get(b'Y',y)
            d=p.get(b'E',0.)
            actual=max(0.,d-debt)
            debt=max(0.,debt-d)
            if not actual or ignore:continue
            assert line.startswith(b'G1 ') and None not in (x,y,a,b)
            m=actual*scale
            total+=m
            moment+=m*sum((u*u+u*v+v*v)/3 for u,v in [(a-128,x-128),(b-128,y-128)])
    assert abs(total-mass)<.05,(total,mass)
    return dict(deposited_g=round(total,4),wheel_kg_m2=round(moment*1e-9,9))


def audit():
    assert __debug__
    part=wheel()
    out=PLATE/'audit.json'
    chosen=k.load(D/'trials'/(CHOICE+'.json'))
    assert chosen['settings']==SETTINGS and chosen['engine']==pack.engine()
    with tempfile.TemporaryDirectory(dir=D)as t:
        tmp=Path(t)
        job=tmp/'wheel.gcode.3mf'
        if not PROJECT.exists():
            PLATE.mkdir(exist_ok=True)
            project(PROJECT,tmp,part,SETTINGS)
        report=pack.slice_project(PROJECT,tmp,job)
        stats=inspect(job,report,part,SETTINGS)
        assert stats['tenths']==EXPECTED and stats['peak_mm']<20
        assert stats==chosen,(stats['sha256'],chosen['sha256'])
        for path in (PROJECT,job):
            with ZipFile(path)as z:
                assert z.testzip() is None
                if path==PROJECT:assert not any(p.endswith('.gcode')for p in z.namelist())
                obj,=ET.fromstring(z.read(pack.META)).findall('object')
                one,=obj.findall('part')
                assert one.get('subtype')=='normal_part'
                assert not any(e.get('key')in (check25.SETTINGS|SETTINGS)for e in obj.findall('.//metadata'))
                cfg=json.loads(z.read(pack.CONF))
                assert all(cfg[n]==v for n,v in (check25.SETTINGS|SETTINGS).items())
                assert list(map(float,z.read(PROFILE).split(b'|')[1].split(b';')))==list(map(float,HEIGHTS.split(b'|')[1].split(b';')))
        engine=pack.print11.slicer
        geometry=engine.verify_sliced_geometry(PROJECT,job)
        get=engine.verify_sliced_geometry.__globals__['placed_normal_meshes']
        mesh,=get(PROJECT)
        original=engine.create_project.__globals__['read_stl'](k.ROOT/part['stl']['path'])
        err=max(abs(actual-ideal)for before,after in zip(original,mesh,strict=True)
            for (x,y,z),p in zip(before,after,strict=True)
            for actual,ideal in zip(p,(x+128,z+5,140.3-y),strict=True))
        assert err<.0001
        with ZipFile(job)as z:
            code=z.read('Metadata/plate_1.gcode')
            moment=inertia(code,cfg,stats['grams'])
            print(moment,flush=True)
            fit=screen(layers(code)[0])
            print(fit,flush=True)
            photo=z.read('Metadata/top_1.png')
        if not out.exists():
            (PLATE/'top.png').write_bytes(photo)
            k.save(PLATE/'slice.json',report)
        assert photo==(PLATE/'top.png').read_bytes()
        evidence=[D/'plate36.py',D/'audit36.py',PROJECT,PLATE/'slice.json',PLATE/'top.png',W/'wheel.json']
        evidence.extend(sorted((D/'trials').glob('*.json')))
        result=dict(files=[k.ref(p)for p in evidence],selected=CHOICE,source_error_mm=err,
                    geometry=geometry,stats=stats,paths=fit,inertia=moment)
        if not out.exists():k.save(out,result)
        assert k.load(out)==result
        print('Verified',stats['grams'],stats['seconds'],stats['peak_mm'])


if __name__=='__main__':audit()
