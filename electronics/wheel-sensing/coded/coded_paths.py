"""Check the actual offline slicer paths in both materials and the prime tower envelope."""
import math,re
from make import widths
import numpy as np
params=re.compile(rb'([XYIJE])(-?(?:\d+\.?\d*|\.\d+))')
def check(name,mat,code,q):
    blocks=code.split(b'; CHANGE_LAYER\n')[1:]
    layers=len(blocks)
    sizes=widths if name=='wheel' else widths[:8]
    count=len(sizes)
    assert len(q['filaments'])==2 and not q['warning_message']
    assert layers==(160 if name=='wheel' else 64),layers
    tool=0
    f=None
    x=y=None
    tower=[]
    zwhite=set()
    sample={0:[],1:[]}
    for n,raw in enumerate(blocks,1):
        for l in raw.splitlines():
            if l.startswith(b'; FEATURE: '):
                f=l[11:].strip()
            if l.startswith((b'T0 ',b'T1 ')):tool=int(l[1:2])
            if not l.startswith((b'G0 ',b'G1 ',b'G2 ',b'G3 ')):continue
            d={k:float(v) for k,v in params.findall(l)}
            a,b=x,y
            x,y=d.get(b'X',a),d.get(b'Y',b)
            if a==None or b==None or (a,b)==(x,y) or d.get(b'E',0)<=0 or f in (b'Custom',None):continue
            isprime=f==b'Prime tower'
            if not isprime and tool==1:zwhite.add(n)
            if n!=64 and not isprime:continue
            path=[(a,b),(x,y)]
            if l.startswith((b'G2 ',b'G3 ')):
                ox,oy=a+d.get(b'I',0),b+d.get(b'J',0)
                r=math.hypot(a-ox,b-oy)
                ang=math.atan2(b-oy,a-ox)
                sign=1 if l.startswith(b'G3 ') else -1
                delta=sign*((sign*(math.atan2(y-oy,x-ox)-ang))%(2*math.pi))
                part=max(1,math.ceil(abs(r*delta)/.4))
                path=[(ox+r*math.cos(ang+delta*i/part),oy+r*math.sin(ang+delta*i/part))for i in range(part+1)]
            if isprime:tower.extend(path)
            else:sample[tool].extend(zip(path,path[1:]))
    print('white layers',sorted(zwhite),'tower extremes',np.min(tower,0),np.max(tower,0))
    lo=np.min(tower,0)-.5
    hi=np.max(tower,0)+.5
    assert min(lo)>0 and max(hi)<256
    margin=np.linalg.norm(128-np.clip(128,lo,hi))-(122.2+3.1 if name=='wheel' else 64)
    assert margin>2,margin
    assert zwhite==set(range(61,65)),zwhite
    # At nominal and +/-1.5 mm radius. Five samples across each stripe, avoiding boundaries.
    points=[]
    for i in range(count):
        for k in [.2,.35,.5,.65,.8]:
            angle=math.radians(-sum(sizes[:i])-k*sizes[i])
            for r in [95.5,97.0,98.5]:
                points.append([mat[9]+r*math.cos(angle),mat[10]+123+r*math.sin(angle)])
    def nearest(segments):
        a,b=np.asarray(segments).transpose(1,0,2)
        u=b-a
        norm=np.maximum(np.sum(u*u,axis=1),1e-10)
        vals=[]
        for pt in points:
            d=pt-a
            du=np.clip(np.sum(d*u,axis=1)/norm,0,1)
            vals.append(np.sqrt(np.min(np.sum((d-u*du[:,None])**2,axis=1))))
        return np.array(vals)
    dd=np.array([nearest(sample[i])for i in [0,1]])
    good=np.repeat(1-np.arange(count)%2,15)
    best=dd[good,np.arange(len(good))]
    other=dd[1-good,np.arange(len(good))]
    print(name,len(points),best.max(),other.min(),sum(best>=other))
    assert best.max()<.36 and other.min()>1
    return dict(layer_examined=64,layers=layers,white_layers=sorted(zwhite),prime_box_mm=[lo.tolist(),hi.tolist()],
                tower_to_bounded_print_mm=round(margin,3),samples=len(points),max_expected_distance_mm=round(float(best.max()),4),
                min_other_distance_mm=round(float(other.min()),4),estimated_g=round(sum(i['total_used_g'] for i in q['filaments']),3),
                seconds=round(q['total_predication']))
