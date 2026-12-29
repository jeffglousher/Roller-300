"""Inspect the two finished TPU toolpaths. Compare against the original single-object slices."""
from flex13 import *
from slice13 import JOBS
from collections import defaultdict
import math

def collect(path,objects):
    with ZipFile(path)as z:
        data=z.read('Metadata/plate_1.gcode')
        assert hashlib.md5(data).hexdigest()==z.read('Metadata/plate_1.gcode.md5').decode().strip().lower()
    assert re.search(rb'^M83\b',data,re.M) and not re.search(rb'^M82\b',data,re.M)
    out=defaultdict(list)
    width=None  # Bambu emits a width tag only when the bead width changes.
    for block in data.decode().split('; CHANGE_LAYER\n')[1:]:
        ids=re.findall(r'^; OBJECT_ID: (\d+)',block,re.M)
        assert len(ids)==1
        key,x,y=objects[int(ids[0])-8]
        layer=[]
        out[key].append(layer)
        pos=[None,None]
        role=None
        for l in block.splitlines():
            if l.startswith('; FEATURE: '):role=l[11:].strip()
            if l.startswith('; LINE_WIDTH: '):width=float(l.split()[-1])
            if not re.match(r'^G[0123] ',l):continue
            v={a:float(b) for a,b in re.findall(r'\b([XYE])([-\d.]+)',l.split(';')[0])}
            if 'X' not in v and 'Y' not in v:continue
            n=[round(v['X']-x,4) if 'X'in v else pos[0], round(v['Y']-y,4) if 'Y'in v else pos[1]]
            if v.get('E',0)>0 and role not in (None,'Custom','Brim'):
                assert l.startswith('G1 ') and width and None not in pos,(len(out[key]),key,l,width,role,pos)
                assert max(abs(m) for m in pos+n)<18
                layer.append((pos,n,width,role,v['E']))
            pos=n
    return out

def evidence(layers):
    c=Counter()
    sparse=[]
    for i,layer in enumerate(layers,1):
        assert layer
        for a,b,w,role,e in layer:
            c[role]+=e
            if role=='Sparse infill' and i not in sparse:sparse.append(i)
    return dict(model_E_mm=round(sum(c.values()),5),xy_extrusion_mm={k:round(v,5)for k,v in c.items()},sparse_layers=sparse,layers=len(layers))

def gap(layer,point):
    # Signed distance from a nominal XY bead outline, using the indicated line width.
    best=1e9
    for (x,y),(a,b),w,role,e in layer:
        u,v=a-x,b-y
        m,n=point[0]-x,point[1]-y
        t=max(0,min(1,(m*u+n*v)/max(u*u+v*v,1e-10)))
        best=min(best,math.hypot(m-u*t,n-v*t)-w/2)
    return best

def audit():
    study=load(D/'tpu-study.json')
    meta=load(D/'plates/verified.json')
    assert study['exe']==meta['exe'] and study['engine']==meta['engine']
    path=D/'plates/02-TPU-gyroid.gcode.3mf'
    new=collect(path,JOBS['02-TPU-gyroid'])
    result=dict(script=ref(Path(__file__)),study=ref(D/'tpu-study.json'),sliced=ref(path),installed={},sample_layer=13)
    rows={}
    for k,p in CONTROL.items():
        old=collect(p,[(k,128,128)])[k]
        a=study['tests'][k]
        base=evidence(old)
        assert a['control']==ref(p) and base=={key:a['base'][key]for key in base}
        assert base['sparse_layers']==[]
        b=evidence(new[k])
        assert b['layers']==len(old) and b['sparse_layers']==list(range(4,len(old)-2))
        b['reduction_pct']=round(100*(1-b['model_E_mm']/base['model_E_mm']),2)
        assert 10<b['reduction_pct']<17
        # Find a circular region at mid-band covered by the old paths and clear of all
        # new paths on the sample layer. Each center lies inside the same nominal solid.
        r,flat=(8.225,4) if k=='cushion' else (13.725,5)
        candidate=[]
        for angle in [math.pi/4+i*math.pi/2 for i in range(4)]:
            for sign in (1,-1):
                for d in range(-4,5):
                    t=sign*(flat+d*.2)
                    center=[round(r*math.cos(angle)-t*math.sin(angle),4),round(r*math.sin(angle)+t*math.cos(angle),4)]
                    before,after=(gap(layer[12],center) for layer in (old,new[k]))
                    if before<0:candidate.append((after,before,center))
        after,before,center=max(candidate)
        assert after>.15,(k,after)
        b['gap_example']=dict(xy_relative_mm=center,clear_radius_mm=round(after,4),control_clearance_mm=round(before,4))
        rows[k]=[old[12],new[k][12]]
        result['installed'][k]=b
    return result,rows

if __name__=='__main__':
    assert __debug__
    r,_=audit()
    print(r['installed'])
    path=D/'tpu-paths.json'
    if sys.argv[1:]==['--record']:
        assert not path.exists()
        save(path,r)
    else:assert load(path)==r
