"""Measure the pin split on every layer including the tips, also in the grouped plate."""
import re,math
def paths(k,data):
    if k not in ('key','01-release'):return {}
    x=y=None
    ox,oy=129.2,104 if k=='01-release' else 128
    layers=[]
    for line in data.decode().splitlines():
        if line.startswith('; CHANGE_LAYER'):layers.append(dict(half_gap=99,upper=0,lower=0))
        if line.startswith('; FEATURE: '):feature=line[11:].strip()
        if not layers or not line.startswith(('G1 ','G0 ','G2 ','G3 ')):continue
        v={a:float(b) for a,b in re.findall(r'\b([XYE])([+-]?[\d.]+)',line.split(';')[0])}
        px,py=x,y
        x,y=v.get('X',x),v.get('Y',y)
        if v.get('E',0)<=0 or not {'X','Y'}&set(v):continue
        if min(y,py)>oy+7 or max(y,py)<oy-7 or min(px,x)>ox+8 or max(px,x)<ox-29:continue
        assert line.startswith('G1 ') and feature not in ('Brim','Bridge','Internal bridge'),line
        if abs(px-x)<1e-9:lo,hi=0,1
        else:
            a,b=sorted(((ox-29-px)/(x-px),(ox+8-px)/(x-px)))
            lo,hi=max(0,a),min(1,b)
        q=[py+t*(y-py)-oy for t in (lo,hi)]
        assert q[0]*q[1]>0, (len(layers),feature,line)
        layer=layers[-1]
        layer['half_gap']=min(layer['half_gap'],*map(abs,q))
        if feature=='Outer wall' and abs(x-px)>8 and max(abs(i)for i in q)<2.1:
            layer['upper' if q[0]>0 else 'lower']+=1
    assert all(q['half_gap']==99 for q in layers[16:])
    assert len(layers)>=16 and all(i['upper'] and i['lower'] and 1.56<i['half_gap']<(1.92 if j==0 else 1.8) for j,i in enumerate(layers[:16])),layers[:16]
    return dict(leg_paths=layers[:16])
