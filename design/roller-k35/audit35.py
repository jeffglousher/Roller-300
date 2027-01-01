"""Check the final K35 editable plate against native stock and the actual G-code."""
from slice35 import *
import math
import hashlib
from audit30 import blocks,check25,paths25,SLICER,SEATS

RECORD=A/'slice.json'
OUT=A/'audit.json'


def section(paths):
    def lines(i,z,roles=('Outer wall',)):
        name,part,x,y,angle=LAYOUT[i]
        spin=complex(math.cos(math.radians(angle)),-math.sin(math.radians(angle)))
        def inv(u,v):
            d=complex(u-x,v-y)*spin
            return d.real,(0 if i==0 else 69.75)-d.imag
        return [(*inv(a,b),*inv(c,d)) for (a,b,c,d),f in paths25.lines(paths[name][z])if f in roles]
    def covers(ss,x,y0,y1,tol=.035):
        spans=sorted((min(b,d),max(b,d))for a,b,c,d in ss if max(abs(a-x),abs(c-x))<tol)
        p=y0
        for u,v in spans:
            if u<=p+.01:p=max(p,v)
        return p>=y1
    def bridge(z,lo,hi,half):
        ss=lines(0,z,('Bridge',))
        # Require anchored lines across the gap with both ends landing on material.
        cross=[(a,b,c,d)for a,b,c,d in ss if lo<(b+d)/2<hi and abs(a-c)>2*half-.3]
        assert len(cross)>=(hi-lo)*1.8,(z,lo,len(cross))
        for a,b,c,d in cross:
            assert abs(b-d)<.3 and min(a,c)<-half and max(a,c)>half,(a,b,c,d)
        return [len(cross),round(max(abs(a-c)for a,b,c,d in cross),3)]
    out={}
    for hand in (-1,1):
        datum=lines(0,6)
        for sign in (-1,1):
            paths25.perimeter(datum,sign*34.5,104*hand,7.66,14.70)
            for z in (6,20,106,206,260,300):
                ss=lines(0,z)
                assert covers(ss,sign*10.29,*sorted([hand*7,hand*30]))
            assert not covers(lines(0,302),sign*10.29,*sorted([hand*7,hand*30]))
            for z in (6,20,100,180,200,260,320,350,358):
                ss=lines(0,z)
                height=z/10-.1
                radius=math.sqrt(27.6**2-height*height) if height<27.6/math.sqrt(2) else math.sqrt(2)*27.6-height
                for lo,hi in SEATS:
                    assert covers(ss,sign*(radius+.21),*sorted([hand*(lo+.4),hand*(hi-.4)]),.06),(hand,sign,z,lo)
            assert covers(datum,sign*41.29,*sorted([hand*83,hand*127.1]))
            # Continuous band at the seam, two separate legs after the relief.
            for z in (6,80,100,200,300,408):
                ss=lines(0,z)
                cross=[(b,a,d,c)for a,b,c,d in ss]
                for face in (82.29,78.71):
                    for lo,hi in ([(42,83.5)] if z<90 else [(42,47.5),(78.5,83.5)]):
                        assert covers(cross,hand*face,*sorted((sign*lo,sign*hi))), (hand,sign,z,face,lo)
                    if z>90:
                        assert not covers(cross,hand*face,*sorted((sign*56,sign*72)))
                if z>140:
                    for flank in (47.79,78.21):
                        assert covers(ss,sign*flank,*sorted((hand*79.1,hand*81.9))), (z,sign,flank)
                edge=math.sqrt(94**2-(z/10-.1)**2)-.21
                assert covers(ss,sign*edge,*sorted((hand*79.1,hand*81.9)),.08),(z,sign,edge)
            assert covers(datum,sign*25.69,*sorted([hand*95,hand*112]))
        out[str(hand)]=dict(servo=[bridge(302,*sorted([hand*lo,hand*hi]),10.08)
                                   for lo,hi in [(7,30),(35,47)]],
                            bearings=[bridge(362,*sorted([hand*(lo+.4),hand*(hi-.4)]),3.35)
                                      for lo,hi in SEATS])
    for i in (1,2):
        for z in range(312,333,2):
            ss=lines(i,z)
            for side in (-1,1):
                paths25.perimeter(ss,side*34.5,104,6.58,13.58)
        for z in (204,205,206,208):
            ss=lines(i,z)
            for t in (12.21,25.79):
                assert covers([(b,a,d,c)for a,b,c,d in ss],t,-9,9)==(z<=205)
        ss=lines(i,310)
        for sign in (-1,1):
            assert covers(ss,sign*41.29,80.2,127)
            assert covers(ss,sign*25.71,95,112)
            for lo,hi in SEATS:
                assert covers(ss,sign*28.03,lo,hi)
        out[LAYOUT[i][0]]=dict(step_mm=10.5,case_opening_mm=30+10.5,locator_layers=11)
    # Check the positive-extrusion tracks. All slots are in print XY.
    for i,(name,role,x,y,ang) in enumerate(LAYOUT):
        rot=complex(math.cos(math.radians(ang)),math.sin(math.radians(ang)))
        def at(u,v):
            return complex(x,y)+rot*complex(u,(69.75 if i else 0)-v)
        def radius(a,b,p):
            d=b-a
            t=min(1,max(0,((p-a)/d).real)) if d else 0
            return abs(a+t*d-p)
        # Circumferential coverage of all holes at 0.6 mm above the bed.
        ss=[(complex(a,b),complex(c,d)) for (a,b,c,d),f in paths25.lines(paths[name][6])if f=='Outer wall']
        count=0
        for hand in ([1] if i else [-1,1]):
            for u,v,_,_ in h.STATIONS:
                p=at(hand*u,hand*v)
                r=5.41 if i else 2.46
                near=[(a,b) for a,b in ss if abs(a-p)<r+.2 or abs(b-p)<r+.2]
                assert min(radius(a,b,p) for a,b in ss)>r-.09
                for j in range(36):
                    t=j*math.pi/18
                    q=p+r*complex(math.cos(t),math.sin(t))
                    assert min(radius(a,b,q) for a,b in near)<.09,(name,u,v,j)
                count+=1
        targets=[(0,37),(0,68),(0,103.5)] if i else [(0,hand*v)for hand in [-1,1]for v in [67,103.5]]
        results=[]
        for u,v in targets:
            p=at(u,v)
            minimum=1e6
            for z,block in paths[name].items():
                for (a,b,c,d),f in paths25.lines(block):
                    if min(a,c)-10<=p.real<=max(a,c)+10 and min(b,d)-10<=p.imag<=max(b,d)+10:
                        minimum=min(minimum,radius(complex(a,b),complex(c,d),p))
            assert 5<minimum<10,(name,u,v,minimum)
            results.append([u,v,round(minimum,3)])
        out[name+' paths']=dict(holes=count,opening_center_to_nearest_path_mm=results)
    return out


def inspect_job(JOB,report):
    for f in (PROJECT,JOB):
        with ZipFile(f)as z:
            assert z.testzip() is None
            cfg=json.loads(z.read(pack.CONF))
            assert all(cfg[n]==v for n,v in (check25.SETTINGS|OPTIONS['fast']).items()),[(n,cfg[n],v)for n,v in (check25.SETTINGS|OPTIONS['fast']).items() if cfg[n]!=v]
            assert float(cfg['infill_direction'])==22.5
            if f==PROJECT:
                assert not any(p.endswith('.gcode')for p in z.namelist())
            def profiles(data):
                lines=data.decode().strip().splitlines()
                assert len(lines)==3
                return [(i,list(map(float,v.split(';')))) for i,v in (s.split('|') for s in lines)]
            assert profiles(z.read(PROFILE))==profiles(height_profile())
    geo=SLICER.verify_sliced_geometry(PROJECT,JOB)
    get=SLICER.verify_sliced_geometry.__globals__['placed_normal_meshes']
    st=stock()
    for row,mesh,(name,part,x,y,a) in zip(geo['normal_parts'],get(PROJECT),LAYOUT,strict=True):
        row.update(name=name,**u.compare(st[part],mesh,x,y,a,part))
    rec=report
    plate,=rec['sliced_plates']
    assert rec['return_code']==0 and not plate['warning_message']
    mass=plate['filaments'][0]['total_used_g']
    with ZipFile(JOB)as z:
        info,=ET.fromstring(z.read('Metadata/slice_info.config')).findall('plate')
        meta={m.get('key'):m.get('value') for m in info.findall('metadata')}
        assert not info.findall('warning') and meta['support_used']==meta['outside']=='false'
        assert abs(float(meta['weight'])-mass)<.01
        bed=json.loads(z.read('Metadata/plate_1.json'))
        assert not bed['is_seq_print']
        assert [i['name']for i in bed['bbox_objects']]==['K35 '+v[0] for v in LAYOUT]
        a,b,c,d=bed['bbox_all']
        assert min(a,b,256-c,256-d)>1.25
        code=z.read('Metadata/plate_1.gcode')
        assert hashlib.md5(code).hexdigest()==z.read('Metadata/plate_1.gcode.md5').decode().strip().lower()
        check25.temperature(code,70)
        assert not re.search(rb'^; FEATURE: (Support|Prime tower|Inner wall)',code,re.M)
    paths=blocks(code)
    fit=section(paths)
    bridges={name:paths25.bridges(list(blocks.values())) for name,blocks in paths.items()}
    peak=max(t['max_interval_mm']for v in bridges.values()for t in v)
    print('peak',peak,flush=True)
    data=dict(files=[k.ref(f)for f in (PROJECT,RECORD,D/'slice35.py',D/'audit35.py')],engine=pack.engine(),
              fit=fit,grams=mass,seconds=int(meta['prediction']),usd=mass*float(cfg['filament_cost'][0])/1000,
              gcode_sha256=k.sha(code),geometry=geo,bridges=bridges,bed_margin_mm=min(a,b,256-c,256-d))
    assert len(geo['normal_parts'])==3 and len(rec['sliced_plates'])==1
    assert peak<28
    with ZipFile(JOB)as z:
        assert z.read('Metadata/top_1.png')==(A/'top.png').read_bytes()
    if OUT.exists():
        saved=k.load(OUT)
        assert data['geometry']==saved['geometry'] and data['bridges']==saved['bridges']
        assert data['fit']==saved['fit'] and abs(data['grams']-saved['grams'])<.01
    else:
        k.save(OUT,data)
    print('verified',mass,data['seconds'],data['usd'],data['bed_margin_mm'],fit)


if __name__=='__main__':
    assert __debug__ and pack.engine()==k.load(h.D/'slicing.json')['engine']
    with tempfile.TemporaryDirectory(dir=D)as t:
        A.mkdir(exist_ok=True)
        if not PROJECT.exists():
            project(PROJECT,stock(),OPTIONS['fast'],Path(t))
        job=Path(t)/'test.gcode.3mf'
        rec=pack.slice_project(PROJECT,Path(t),job)
        assert not rec['return_code']
        if not RECORD.exists():
            k.save(RECORD,rec)
            with ZipFile(job)as z:
                (A/'top.png').write_bytes(z.read('Metadata/top_1.png'))
        inspect_job(job,rec)
