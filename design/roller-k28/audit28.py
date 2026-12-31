"""Compare K28 CAD exports, editable layouts and actual X2D paths without sending."""
import hashlib
import math
import re
from statistics import median
from plates28 import D, k, P, JOBS, FLEX, RIGID, pack, flex24, parts, ZipFile, ET, json
import paths25
import check25

SLICER=pack.print11.slicer
OLD=k.load(D.parent/'roller-k24/flex/verified.json')['job']


def compare_stl(item,mesh,x,y,angle):
    stl=item['stl']
    k.read(stl)
    funcs=SLICER.create_project.__globals__
    src=funcs['read_stl'](k.ROOT/stl['path'])
    mat=funcs['MATRICES'][item['pose']]
    spin=complex(math.cos(math.radians(angle)),math.sin(math.radians(angle)))
    def tr(a):
        u,v,w=[sum(a[j]*mat[3*j+i] for j in range(3)) for i in range(3)]
        z=complex(u,v)*spin
        return z.real,z.imag,w
    co=[tr(a) for t in src for a in t]
    dx,dy,h=zip(*co)
    shift=(x-(min(dx)+max(dx))/2,y-(min(dy)+max(dy))/2,-min(h))
    if item['pose']=='assembly Z up':
        s=complex(x,y)+complex(0,69.75)*spin
        shift=(s.real,s.imag,-min(h))
    err=max(abs(a[j]+shift[j]-b[j]) for a,b in zip(co,(q for t in mesh for q in t),strict=True) for j in range(3))
    assert err<.0001,(err,item['pose'])
    return dict(stl=stl,pose=item['pose'],source_error_mm=err)


def local_segments(layer,x,y,angle,frame):
    spin=complex(math.cos(math.radians(angle)),-math.sin(math.radians(angle)))
    def undo(i,j):
        v=complex(i-x,j-y)*spin
        return v.real,v.imag if frame else 69.75-v.imag
    return [(*undo(a,b),*undo(c,d)) for (a,b,c,d),f in paths25.lines(layer) if f=='Outer wall']


def rigid_paths(g):
    layers=g.decode().split('; CHANGE_LAYER\n')[1:]
    assert len(layers)==256
    result={}
    for i,(name,key,x,y,angle) in enumerate(RIGID,8):
        blocks=[]
        for j,layer in enumerate(layers,1):
            assert abs(float(re.search('^; Z_HEIGHT: ([0-9.]+)',layer,re.M)[1])-j*.2)<.001
            ids=sorted(int(i) for i in re.findall(r'^; OBJECT_ID: (\d+)',layer,re.M))
            assert ids==([8,9,10] if j<=155 else [8])
            if i in ids:
                before,after=layer.split('; start printing object, unique label id: '+str(i)+'\n')
                blocks.append(after.split('; stop printing object,')[0])
        assert len(blocks)==paths25.HEIGHTS[key]
        checks=0
        if key=='frame':
            checks=paths25.seats(blocks,x,y,angle,True)['perimeters']
            # Both grooves and middle land in the same layer near the split.
            for j in (195,200,204):
                segs=local_segments(blocks[j-1],x,y,angle,True)
                for hand in (-1,1):
                    for sign in (-1,1):
                        for lo,hi,radius in [(83.7,92.8,27.6),(94.6,112.7,25.5),(114.2,123.7,27.6)]:
                            target=math.sqrt(radius**2-(41-.2*(j-.5))**2)+.21
                            # Bambu can split a wall across several consecutive moves.
                            spans=[]
                            for a,b,c,d in segs:
                                if max(abs(sign*a-target),abs(sign*c-target))<.04:
                                    spans.append(sorted((b*hand,d*hand)))
                            end=lo
                            for u,v in sorted(spans):
                                if u<=end+.005:
                                    end=max(end,v)
                            assert end>=hi,(j,hand,sign,target,end,spans)
                            checks+=1
        else:
            for j in range(137,156):
                segs=local_segments(blocks[j-1],x,y,angle,False)
                for side,width in [(1,7.92),(-1,8.52)]:
                    paths25.perimeter(segs,side*34.5,104,width,12.92)
                    checks+=1
            for side in (-1,1):
                paths25.perimeter(local_segments(blocks[103],x,y,angle,False),side*16.5,19,8.58,11.58)
                checks+=1
        result[name]=dict(layers=len(blocks),checks=checks,bridges=paths25.bridges(blocks))
    return result


def inner_flats(block,x,y,target):
    # Sample the two unrelieved drive segments on each side of each insert.
    vals={}
    for (a,b,c,d),f in paths25.lines(block):
        if f!='Outer wall':
            continue
        p,q=[complex(u-x,v-y)*complex(.5**.5,.5**.5) for u,v in [(a,b),(c,d)]]
        for axis in (0,1):
            if axis:
                p*=1j
                q*=1j
            if abs(p.real-q.real)>.01 or abs(abs(p.real)-target)>.04:
                continue
            for sign in (-1,1):
                left,right=sorted([p.imag*sign,q.imag*sign])
                if left<=5<=right:
                    vals[axis,p.real>0,sign]=abs((q.real+p.real)/2)
    assert len(vals)==8,vals
    return vals


def flex_paths(g,plate):
    flex24.audit11.SLOTS={n:4 for n,_,_ in FLEX}
    result=flex24.audit11.sequence(g,FLEX,plate,[4])
    prior=OLD['files'][1]
    k.read(prior)
    with ZipFile(k.ROOT/prior['path']) as z:
        old=z.read('Metadata/plate_1.gcode')
    first,last=(v.decode().split('; CHANGE_LAYER\n')[1:] for v in (old,g))
    assert len(first)==len(last)==132
    start=0
    for row,(n,x,y) in zip(result['order'],FLEX,strict=True):
        target,count=(7.11,38) if n.startswith('cushion') else (12.61,28)
        assert row['layers']==count and row['features']['Sparse infill']>0
        delta=[]
        for ix in (start+5,start+count//2,start+count-6):
            a=inner_flats(first[ix],x,y,target)
            b=inner_flats(last[ix],x,y,target+.05)
            delta.extend(b[key]-a[key] for key in a)
        assert all(.04<v<.06 for v in delta)
        row['flat_shift_mm']=dict(count=len(delta),low=min(delta),median=median(delta),high=max(delta))
        start+=count
    return result


def check(key):
    src=P/(JOBS[key]+'.3mf')
    dest=P/(JOBS[key]+'.gcode.3mf')
    stock=parts()
    flex=key=='TPU'
    layout=[(n,n[:-2],x,y,0) for n,x,y in FLEX] if flex else RIGID
    sl=P/(key+'.json')
    report=k.load(sl)
    assert report['return_code']==0
    rec,=report['sliced_plates']
    assert not rec['warning_message']
    settings=OLD['settings'] if flex else check25.SETTINGS
    for path in (src,dest):
        with ZipFile(path) as z:
            assert z.testzip() is None
            cfg=json.loads(z.read(pack.CONF))
            assert all(cfg[q]==v for q,v in settings.items())
            objects=ET.fromstring(z.read(pack.META)).findall('object')
            assert len(objects)==len(layout)
            if path==src:
                assert not any(p.endswith('.gcode')for p in z.namelist())
                for ob,(name,part,*_) in zip(objects,layout,strict=True):
                    assert ob.find("metadata[@key='name']").get('value')=='K28 '+name
                    assert [m.get('value')for m in ob.findall("metadata[@key='sparse_infill_density']")]==(['45%'] if part=='liner' else [])
    geo=SLICER.verify_sliced_geometry(src,dest)
    get=SLICER.verify_sliced_geometry.__globals__['placed_normal_meshes']
    for row,mesh,(name,part,x,y,angle) in zip(geo['normal_parts'],get(src),layout,strict=True):
        row.update(name=name,**compare_stl(stock[part],mesh,x,y,angle))
    with ZipFile(dest)as z:
        plate,=ET.fromstring(z.read('Metadata/slice_info.config')).findall('plate')
        meta={m.get('key'):m.get('value') for m in plate.findall('metadata')}
        assert not plate.findall('warning') and meta['support_used']==meta['outside']=='false'
        bed=json.loads(z.read('Metadata/plate_1.json'))
        assert bed['is_seq_print']==flex
        assert [i['name']for i in bed['bbox_objects']]==['K28 '+v[0] for v in layout]
        a,b,c,d=bed['bbox_all']
        assert min(a,b,256-c,256-d)>3
        g=z.read('Metadata/plate_1.gcode')
        assert hashlib.md5(g).hexdigest()==z.read('Metadata/plate_1.gcode.md5').decode().strip().lower()
        assert not re.search(rb'^; FEATURE: (Support|Prime tower)',g,re.M)
        if not flex:
            check25.temperature(g,70)
            assert b'; FEATURE: Inner wall' not in g
        paths=flex_paths(g,plate) if flex else rigid_paths(g)
        mass=rec['filaments'][0]['total_used_g']
        assert abs(float(meta['weight'])-mass)<.01
        print(key,round(mass,3),meta['prediction'],len(geo['normal_parts']),flush=True)
        return dict(files=[k.ref(v) for v in (src,dest,sl)],settings=settings,grams=mass,
                    seconds=int(meta['prediction']),usd=mass*float(cfg['filament_cost'][0])/1000,
                    gcode_sha256=k.sha(g),geometry=geo,paths=paths)


if __name__=='__main__':
    assert __debug__ and pack.engine()==k.load(k.D/'slicing.json')['engine']
    out=D/'slicing.json'
    data=dict(engine=pack.engine(),script=k.ref(D/'audit28.py'),builder=k.ref(D/'plates28.py'),
              prior_tpu=OLD['files'][1],TPU=check('TPU'),PETG=check('PETG'))
    if out.exists():
        assert k.load(out)==data
    else:
        k.save(out,data)
