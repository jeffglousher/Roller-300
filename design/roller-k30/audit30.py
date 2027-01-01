"""Match K30 STL, project, sliced mesh and critical PETG toolpaths."""
import hashlib
import math
import re
from xml.etree import ElementTree as ET
from housing30 import D, K28, parts, k, json, SEATS
from plate30 import JOB, PROJECT, RECORD, LAYOUT, PROFILE, height_profile, pack, ZipFile
from audit28 import SLICER, paths25, check25


def compare(item,mesh,x,y,angle,part):
    # Invert assembly Z on both types. The lid's local XY origin is at Y69.75.
    assert item['pose']=='assembly Z up'
    stl=item['stl']
    k.read(stl)
    tris=SLICER.create_project.__globals__['read_stl'](k.ROOT/stl['path'])
    spin=complex(math.cos(math.radians(angle)),math.sin(math.radians(angle)))
    y0,top=(0,123) if part=='frame' else (69.75,154)
    def point(p):
        u=complex(x,y)+spin*complex(p[0],y0-p[1])
        return (u.real,u.imag,top-p[2])
    err=max(abs(a-b)for t0,t1 in zip(tris,mesh,strict=True)
            for p,q in zip(t0,t1,strict=True) for a,b in zip(point(p),q,strict=True))
    assert err<.0001,(part,err)
    return dict(stl=stl,pose=item['pose'],source_error_mm=err)


def blocks(code):
    out={name:{} for name,*_ in LAYOUT}
    first,*layers=code.decode().split('; CHANGE_LAYER\n')
    last=first.rsplit('; FEATURE: ',1)[-1].splitlines()[0]
    heights=sorted([*range(2,411,2),205,207])
    for z,layer in zip(heights,layers,strict=True):
        assert abs(float(re.search(r'^; Z_HEIGHT: ([0-9.]+)',layer,re.M)[1])-z/10)<.001
        ids=sorted(int(i)for i in re.findall(r'^; OBJECT_ID: (\d+)',layer,re.M))
        assert ids==([8,9,10] if z<=342 else [8])
        for i in ids:
            prefix,tail=layer.split('; start printing object, unique label id: '+str(i)+'\n')
            role=prefix.rsplit('; FEATURE: ',1)[-1].splitlines()[0] if '; FEATURE: ' in prefix else last
            # Bambu does not repeat an unchanged role at layer/object boundaries.
            out[LAYOUT[i-8][0]][z]='; FEATURE: '+role+'\n'+tail.split('; stop printing object,')[0]
        last=layer.rsplit('; FEATURE: ',1)[-1].splitlines()[0]
    return out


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
                h=z/10-.1
                radius=math.sqrt(27.6**2-h*h) if h<27.6/math.sqrt(2) else math.sqrt(2)*27.6-h
                for lo,hi in SEATS:
                    assert covers(ss,sign*(radius+.21),*sorted([hand*(lo+.4),hand*(hi-.4)]),.06),(hand,sign,z,lo)
            assert covers(datum,sign*41.29,*sorted([hand*80.3,hand*127.1]))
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
    return out


def verify():
    assert __debug__ and pack.engine()==k.load(K28/'slicing.json')['engine']
    for f in (PROJECT,JOB):
        with ZipFile(f)as z:
            assert z.testzip() is None
            cfg=json.loads(z.read(pack.CONF))
            assert all(cfg[n]==v for n,v in check25.SETTINGS.items())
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
    stock=parts()
    for row,mesh,(name,part,x,y,a) in zip(geo['normal_parts'],get(PROJECT),LAYOUT,strict=True):
        row.update(name=name,**compare(stock[part],mesh,x,y,a,part))
    rec=k.load(RECORD)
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
        assert [i['name']for i in bed['bbox_objects']]==['K30 '+v[0] for v in LAYOUT]
        a,b,c,d=bed['bbox_all']
        assert min(a,b,256-c,256-d)>1.25
        code=z.read('Metadata/plate_1.gcode')
        assert hashlib.md5(code).hexdigest()==z.read('Metadata/plate_1.gcode.md5').decode().strip().lower()
        check25.temperature(code,70)
        assert not re.search(rb'^; FEATURE: (Support|Prime tower|Inner wall)',code,re.M)
    paths=blocks(code)
    fit=section(paths)
    bridges={name:paths25.bridges(list(blocks.values())) for name,blocks in paths.items()}
    assert max(t['max_interval_mm']for v in bridges.values()for t in v)<28
    data=dict(files=[k.ref(f)for f in (PROJECT,JOB,RECORD,D/'plate30.py',D/'audit30.py')],engine=pack.engine(),
              fit=fit,grams=mass,seconds=int(meta['prediction']),usd=mass*float(cfg['filament_cost'][0])/1000,
              gcode_sha256=k.sha(code),geometry=geo,bridges=bridges,bed_margin_mm=min(a,b,256-c,256-d))
    out=D/'slicing.json'
    if out.exists():
        assert k.load(out)==data
    else:
        k.save(out,data)
    print('K30',mass,data['seconds'],data['usd'],data['bed_margin_mm'])
    print(fit)


if __name__=='__main__':
    verify()
