"""Verify actual clamp layers in both slices, including the rejected control."""
from profile28 import (D, P, PROJECT, SOURCE, JOB, RECORD, PROFILE, height_profile,
                       RIGID, ZipFile, ET, hashlib, json, re, k, pack, parts,
                       check25, paths25, local_segments, SLICER, compare_stl)


def geometry_layers(gcode, fine):
    layers=gcode.decode().split('; CHANGE_LAYER\n')[1:]
    zz=[2*i for i in range(1,257)]
    if fine:
        zz=sorted(zz+[205,207])  # integer tenths of a millimetre
    paths={name:{} for name,*_ in RIGID}
    for z,layer in zip(zz,layers,strict=True):
        assert abs(float(re.search('^; Z_HEIGHT: ([0-9.]+)',layer,re.M)[1])-z/10)<.001
        ids=sorted(int(i) for i in re.findall(r'^; OBJECT_ID: (\d+)',layer,re.M))
        assert ids==([8,9,10] if z<=310 else [8])
        for i in ids:
            _,block=layer.split('; start printing object, unique label id: '+str(i)+'\n')
            paths[RIGID[i-8][0]][z]=block.split('; stop printing object,')[0]
    return paths


def section(paths):
    # Inspect the bed at the inner edge and the full-length rail walls.
    _,_,x,y,a=RIGID[0]
    frame=paths['frame']
    def flat(s,y):
        return abs(s[1]-y)<.01 and abs(s[3]-y)<.01 and min(s[0],s[2])<-6 and max(s[0],s[2])>6
    for z in (110,112,512):
        seg=local_segments(frame[z],x,y,a,True)
        for hand in (-1,1):
            assert any(flat(s,hand*6.21) for s in seg)==(z==110)
            for side in (-1,1):
                assert any(abs(u*side-10.41)<.01 and abs(p*side-10.41)<.01 and
                           min(v*hand,q*hand)<7 and max(v*hand,q*hand)>30
                           for u,v,p,q in seg)==(z>110)
    result={}
    for name,_,x,y,a in RIGID[1:]:
        cover=paths[name]
        span=[]
        feet=[]
        for z,block in cover.items():
            if z<202 or z>212:
                continue
            seg=local_segments(block,x,y,a,False)
            center=[any(flat(s,t) for s in seg) for t in (12.21,25.79)]
            assert center[0]==center[1]
            if center[0]:
                assert not feet
                span.append(z)
            elif z<=208:
                for side in (-1,1):
                    paths25.perimeter(seg,side*16.5,19,8.58,11.58)
                feet.append(z)
            else:
                assert all(min(b,d)>26 or max(b,d)<12 for _,b,_,d in seg)
        assert span[0]==202 and feet[-1]==208
        for side in (-1,1):
            for z in range(274,311,2):
                paths25.perimeter(local_segments(cover[z],x,y,a,False),
                                  side*34.5,104,7.92 if side==1 else 8.52,12.92)
        step=feet[-1]-span[-1]
        result[name]=dict(rail_z_mm=max(frame)/10,bed_z_mm=11,center_top_mm=span[-1]/10,
                          feet_layers_mm=[z/10 for z in feet],step_mm=step/10,
                          case_opening_mm=(max(frame)-110+step)/10)
    return result


def verify():
    assert __debug__
    old=k.load(D/'slicing.json')
    assert old['engine']==pack.engine()
    for f in old['PETG']['files']:
        k.read(f)
    with ZipFile(P/'K28-Holder.gcode.3mf') as z:
        rejected=section(geometry_layers(z.read('Metadata/plate_1.gcode'),False))
        assert all(v['case_opening_mm']==40.4 for v in rejected.values())
    with ZipFile(SOURCE) as a,ZipFile(PROJECT) as b:
        assert set(b.namelist())==set(a.namelist())|{PROFILE}
        for n in a.namelist():
            raw=a.read(n)
            assert b.read(n)==(raw.replace(b'K28-Holder',b'K28-Fit')if n in (pack.XML,pack.META)else raw)
    for f in (PROJECT,JOB):
        with ZipFile(f)as z:
            assert z.testzip() is None
            cfg=json.loads(z.read(pack.CONF))
            assert all(cfg[n]==v for n,v in check25.SETTINGS.items())
            def profiles(data):
                lines=data.decode().strip().splitlines()
                assert len(lines)==3
                return [(i,list(map(float,v.split(';')))) for i,v in (s.split('|') for s in lines)]
            assert profiles(z.read(PROFILE))==profiles(height_profile())
    geo=SLICER.verify_sliced_geometry(PROJECT,JOB)
    get=SLICER.verify_sliced_geometry.__globals__['placed_normal_meshes']
    stock=parts()
    for row,mesh,(name,part,x,y,a) in zip(geo['normal_parts'],get(PROJECT),RIGID,strict=True):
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
        assert [i['name']for i in bed['bbox_objects']]==['K28 '+v[0] for v in RIGID]
        a,b,c,d=bed['bbox_all']
        assert min(a,b,256-c,256-d)>3
        code=z.read('Metadata/plate_1.gcode')
        assert hashlib.md5(code).hexdigest()==z.read('Metadata/plate_1.gcode.md5').decode().strip().lower()
        check25.temperature(code,70)
        assert not re.search(rb'^; FEATURE: (Support|Prime tower|Inner wall)',code,re.M)
    paths=geometry_layers(code,True)
    checked=section(paths)
    assert all(v['case_opening_mm']==40.5 and v['feet_layers_mm']==[20.6,20.7,20.8] for v in checked.values())
    # Both slices must preserve all previously inspected saddle and pad layers.
    with ZipFile(P/'K28-Holder.gcode.3mf')as z:
        control=geometry_layers(z.read('Metadata/plate_1.gcode'),False)
    for z in (390,400,408,*range(412,433,2)):
        def outline(block):
            def norm(s):
                return tuple(sorted((tuple(round(v,3) for v in s[:2]),tuple(round(v,3) for v in s[2:]))))
            return sorted(norm(s)for s,f in paths25.lines(block) if f=='Outer wall')
        assert outline(paths['frame'][z])==outline(control['frame'][z]),z
    bridges={name:paths25.bridges(list(blocks.values())) for name,blocks in paths.items()}
    data=dict(files=[k.ref(f) for f in (PROJECT,JOB,RECORD,D/'profile28.py',D/'section28.py',D/'slicing.json')],
              rejected_uniform=rejected,fit=checked,grams=mass,seconds=int(meta['prediction']),
              usd=mass*float(cfg['filament_cost'][0])/1000,gcode_sha256=k.sha(code),
              geometry=geo,bridges=bridges)
    out=D/'fit-slice.json'
    if out.exists():
        assert k.load(out)==data
    else:
        k.save(out,data)
    print('K28-Fit',data['grams'],data['seconds'],data['usd'],max(i['max_interval_mm'] for b in bridges.values()for i in b))
    print(checked)


if __name__=='__main__':
    verify()
