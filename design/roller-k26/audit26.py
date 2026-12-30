"""Verify both editable plates, offline Bambu output and critical paths."""
from plates26 import *
import paths25, check25, re, hashlib, collections, contextlib, io
src=P/(NAME+'.3mf')
dst=P/'audit'/(NAME+'.gcode.3mf')
def geometry():
    get=print11.slicer.verify_sliced_geometry.__globals__['placed_normal_meshes']
    k25=load(pack.D/'verified.json')
    original=ROOT/k25['files'][0]['path']
    read(k25['files'][0])
    before=dict(zip([r['name']for r in k25['geometry']['parts']],get(original),strict=True))
    part=load(W/'wheel.json')['part']
    read(part['stl'])
    bare=print11.slicer.create_project.__globals__['read_stl'](ROOT/part['stl']['path'])
    result=[]
    singles=get(P/'01-Frame-and-drives.3mf')+get(P/'02-Bare-wheels.3mf')
    for (name,key,x,y,angle),mesh,actual,single in zip(DRIVE+PAIR,get(src),get(dst),singles,strict=True):
        offset=307.2 if key=='bare-128' else 0.
        if offset:
            refmesh=[[(u+x,v-123+y,140.3000030517578-h) for u,h,v in t] for t in bare]
            source=part['stl']
        else:
            refmesh=before[name]
            source=next(r['source'] for r in k25['geometry']['parts'] if r['name']==name)
        read(source)
        def err(matrix,du):
            return max(abs(a+(du if j==0 else 0)-b) for t,s in zip(refmesh,matrix,strict=True)
                       for p,q in zip(t,s,strict=True)for j,(a,b) in enumerate(zip(p,q,strict=True)))
        errors=[err(mesh,offset),err(actual,offset),err(single,0)]
        assert max(errors)<.0001,(name,errors)
        result.append(dict(name=name,source=source,max_error_mm=max(errors),triangles=len(mesh)))
    return result

def wheelpaths(g):
    result=[]
    layers=g.decode().split('; CHANGE_LAYER\n')[1:]
    assert len(layers)==81
    for i,(n,_,x,y,_) in enumerate(PAIR,22):
        full=[]
        for j,layer in enumerate(layers,1):
            assert sorted(re.findall('^; OBJECT_ID: (\\d+)',layer,re.M))==['22','23']
            chunks=layer.split(f'; start printing object, unique label id: {i}\n')
            assert len(chunks)==2
            body=chunks[1].split('; stop printing object,')[0]
            full.append(body)
            segs=[(complex(a-x,b-y),complex(c-x,d-y))for (a,b,c,d),f in paths25.lines(body)if f=='Outer wall']
            radii=[abs(a)for a,b in segs]
            if j<=51:
                circle=[(a,b)for a,b in segs if abs(a)>63 and abs(b)>63]
                assert max(radii)<64 and len(circle)>100
                length=sum(abs(a-b)for a,b in circle)
                assert 397<length<405,(j,length)
                for k in range(6):
                    phase=k*math.pi/3
                    center=complex(math.sin(phase)*44,math.cos(phase)*44)
                    hole=sum(abs(a-b)for a,b in segs if 12.9<abs(a-center)<13.6 and 12.9<abs(b-center)<13.6)
                    assert 79<hole<87,(j,k,hole)
            else:assert 19<max(radii)<21
        result.append(dict(name=n,full_rim_layers=51,windows=6,layers=len(full),bridges=paths25.bridges(full)))
    return result
def verify():
    assert __debug__
    stats=load(P/'audit/slice.json')
    assert stats['return_code']==0 and len(stats['sliced_plates'])==2
    for path,num in [(P/'01-Frame-and-drives.3mf',14),(P/'02-Bare-wheels.3mf',2),(src,16),(dst,16)]:
        with ZipFile(path)as z:
            c=json.loads(z.read(CONF))
            assert z.testzip() is None and {k:c[k] for k in check25.SETTINGS}==check25.SETTINGS
            cfg=ET.fromstring(z.read(META))
            assert len(cfg.findall('object'))==num
            assert len(cfg.findall('plate'))==(2 if num==16 else 1)
            assert len(cfg.findall("object/part[@subtype='normal_part']"))==num
            assert not any(m.get('key')in set(check25.SETTINGS)-{'brim_type','brim_width'}for m in cfg.findall('object//metadata'))
            if path!=dst:
                assert not any(p.endswith('.gcode')for p in z.namelist())
                assert len(ET.fromstring(z.read(XML)).findall('.//'+CORE+'mesh'))==num
    jobs=[]
    with ZipFile(dst) as z:
        info=ET.fromstring(z.read('Metadata/slice_info.config'))
        for i,(data,p,layout)in enumerate(zip(stats['sliced_plates'],info.findall('plate'),[DRIVE,PAIR],strict=True),1):
            prefix='Metadata/plate_'+str(i)
            b=json.loads(z.read(prefix+'.json'))
            assert (P/'audit'/f'top-{i}.png').read_bytes()==z.read(f'Metadata/top_{i}.png')
            m={k.get('key'):k.get('value')for k in p.findall('metadata')}
            assert m['index']==str(i) and m['support_used']==m['outside']=='false'
            assert not data['warning_message'] and not b['is_seq_print'] and not p.findall('warning')
            assert not data['filament_change_times'] and len(data['filaments'])==1
            assert all(o.get('skipped')=='false'for o in p.findall('object'))
            assert [(int(o.get('identify_id')),o.get('name'))for o in p.findall('object')]==[
                (j,'K26 '+v[0])for j,v in enumerate(layout,8 if i==1 else 22)]
            assert [o['name']for o in b['bbox_objects']]==['K26 '+v[0]for v in layout]
            a,h,u,v=b['bbox_all']
            margin=min(a,h,256-u,256-v)
            assert margin>=3.8
            g=z.read(prefix+'.gcode')
            assert hashlib.md5(g).hexdigest().upper()==z.read(prefix+'.gcode.md5').decode()
            check25.temperature(g,70)
            assert not re.search(rb'^; FEATURE: (Support|Inner wall|Prime tower)',g,re.M)
            mass=data['filaments'][0]['total_used_g']
            sec=int(m['prediction'])
            assert abs(float(m['weight'])-mass)<.01 and abs(data['total_predication']-sec)<1
            assert abs(float(re.search(rb'total filament weight \[g\] : ([.0-9]+)',g)[1])-mass)<.01
            if i==1:
                paths25.LAYOUT=DRIVE
                paths25.LABELS={j:v[0]for j,v in enumerate(DRIVE,8)}
                with contextlib.redirect_stdout(io.StringIO()):res=paths25.inspect(g)
                paths=paths25.separate(g)
                for n,k,x,y,deg in DRIVE:
                    if k in ('receiver','nut'):res[n]['threads']=check25.pitch(paths[n],k,x,y)
                parts=list(res.values())
            else:res=parts=wheelpaths(g)
            worst=max(q['max_interval_mm'] for part in parts for q in part['bridges'])
            jobs.append(dict(plate=i,count=len(layout),grams=mass,seconds=sec,cost_USD=mass*float(c['filament_cost'][0])/1000,
                             gcode_sha256=sha(g),margin_mm=margin,max_bridge_interval_mm=worst,parts=res))
            print(i,mass,sec,margin,worst,flush=True)
    return dict(script=ref(Path(__file__)),engine=pack.engine(),helpers=[ref(p)for p in [D/'plates26.py',pack.D/'packed25.py',
            pack.D/'check25.py',pack.D/'paths25.py',pack.D/'verified.json']],files=[ref(p)for p in sorted(P.rglob('*'))if p.is_file()],
            jobs=jobs,geometry=geometry())
if __name__=='__main__':
    out=D/'slicing.json'
    audit=verify()
    if sys.argv[1:]==['--record']:
        assert not out.exists()
        save(out,audit)
    assert load(out)==audit
    print('Both plates verified.')
