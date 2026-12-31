"""Check actual K29 toolpaths on both halves and both sides in the X2D project."""
import hashlib
import re
from xml.etree import ElementTree as ET
from lid29 import D, K28, parts, k, json
from plate29 import JOB, PROJECT, RECORD, LAYOUT, PROFILE, height_profile, pack, ZipFile
from audit28 import SLICER, compare_stl, local_segments, paths25, check25
from section28 import geometry_layers


def split_edges(ss,upper,hand):
    # At the split plane each slot has two transverse shoulders on both flanks.
    # Expected centerlines include the 0.21 half-line offset on concave surfaces.
    result=[]
    reach=27.91 if upper else 27.81
    transitions=[82.39,94.41,112.89,124.91] if upper else [82.79,94.01,113.29,124.51]
    for side in (-1,1):
        rows=[(a*side,b*hand,c*side,d*hand)for a,b,c,d in ss]
        def has(x,lo,hi,lines=rows):
            spans=sorted((min(b,d),max(b,d))for a,b,c,d in lines if max(abs(a-x),abs(c-x))<.015)
            pos=lo+.08
            for u,v in spans:
                if u<=pos+.008:
                    pos=max(pos,v)
            assert pos>=hi-.08,(upper,side,hand,x,pos,hi)
        has(41.29,80.01,127.29)
        for y in (80.01,127.29):
            has(y,25.71,41.29,[(b,a,d,c)for a,b,c,d in rows])
        for j,(lo,hi)in enumerate(zip([80.01]+transitions,transitions+[127.29])):
            has(reach if j%2 else 25.71,lo,hi)
        observed=[]
        for y in transitions:
            value,=[(b+d)/2 for a,b,c,d in rows if max(abs(b-y),abs(d-y))<.012
                    and min(a,c)<25.8 and max(a,c)>reach-.1]
            observed.append(round(value,4))
        result.append(dict(side=side,shoulder_paths_mm=observed))
    return result


def fit(paths):
    def segs(index,z):
        name,part,x,y,ang=LAYOUT[index]
        return local_segments(paths[name][z],x,y,ang,index==0)
    frames={}
    for hand in (-1,1):
        frames[str(hand)]=split_edges(segs(0,410),False,hand)
        for z in range(412,433,2):
            for side in (-1,1):
                paths25.perimeter(segs(0,z),side*34.5,104*hand,6.58,11.58)
        for z in (110,112,512):
            ss=segs(0,z)
            assert any(abs(b*hand-6.21)<.01 and abs(b-d)<.01 and min(a,c)<-6 and max(a,c)>6
                       for a,b,c,d in ss)==(z==110)
            for side in (-1,1):
                assert any(max(abs(u*side-10.41),abs(p*side-10.41))<.01 and
                           min(v*hand,q*hand)<7 and max(v*hand,q*hand)>30
                           for u,v,p,q in ss)==(z>110)
                # The lower frame flares from the narrower plinth to the servo rails.
                outer=22.79 if z==512 else 19.49
                assert any(max(abs(u*side-outer),abs(p*side-outer))<.01 and
                           min(v*hand,q*hand)<1 and max(v*hand,q*hand)>41.7 for u,v,p,q in ss)
    result={}
    for i in (1,2):
        name=LAYOUT[i][0]
        for z in range(274,311,2):
            for side in (-1,1):
                paths25.perimeter(segs(i,z),side*34.5,104,7.92 if side==1 else 8.52,12.92)
        pads=[]
        rails=[]
        for z in (202,204,205,206,207,208,210):
            ss=segs(i,z)
            cross=[any(max(abs(b-t),abs(d-t))<.01 and min(a,c)<-6 and max(a,c)>6
                       for a,b,c,d in ss)for t in (12.21,25.79)]
            assert cross==[z<=205]*2
            if cross[0]:
                pads.append(z)
            elif z<=208:
                for side in (-1,1):
                    paths25.perimeter(ss,side*17.5,21.2,10.58,41.18)
                rails.append(z)
            else:
                assert all(min(b,d)>42 for a,b,c,d in ss)
        opening=(max(paths['frame'])-110+max(rails)-max(pads))/10
        assert opening==40.5
        result[name]=dict(split=split_edges(segs(i,310),True,1),case_opening_mm=opening,
                          rail_layers_mm=[z/10 for z in rails],case_surface_mm=max(pads)/10)
    return dict(frame=frames,lids=result)


def verify():
    assert __debug__ and pack.engine()==k.load(K28/'slicing.json')['engine']
    for f in (PROJECT,JOB):
        with ZipFile(f)as z:
            assert z.testzip() is None
            cfg=json.loads(z.read(pack.CONF))
            assert all(cfg[n]==v for n,v in check25.SETTINGS.items())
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
        row.update(name=name,**compare_stl(stock[part],mesh,x,y,a))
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
        assert [i['name']for i in bed['bbox_objects']]==['K29 '+v[0] for v in LAYOUT]
        a,b,c,d=bed['bbox_all']
        assert min(a,b,256-c,256-d)>3
        code=z.read('Metadata/plate_1.gcode')
        assert hashlib.md5(code).hexdigest()==z.read('Metadata/plate_1.gcode.md5').decode().strip().lower()
        check25.temperature(code,70)
        assert not re.search(rb'^; FEATURE: (Support|Prime tower|Inner wall)',code,re.M)
    paths=geometry_layers(code,True)
    section=fit(paths)
    bridges={name:paths25.bridges(list(blocks.values())) for name,blocks in paths.items()}
    data=dict(files=[k.ref(f)for f in (PROJECT,JOB,RECORD,D/'plate29.py',D/'audit29.py',
              K28/'profile28.py',K28/'section28.py',K28/'audit28.py')],engine=pack.engine(),
              fit=section,grams=mass,seconds=int(meta['prediction']),usd=mass*float(cfg['filament_cost'][0])/1000,
              gcode_sha256=k.sha(code),geometry=geo,bridges=bridges,bed_margin_mm=min(a,b,256-c,256-d))
    out=D/'slicing.json'
    if out.exists():
        assert k.load(out)==data
    else:
        k.save(out,data)
    print('K29',mass,data['seconds'],data['usd'],data['bed_margin_mm'])
    print(section['lids']['lid-L'])


if __name__=='__main__':
    verify()
