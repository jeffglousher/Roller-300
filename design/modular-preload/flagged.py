"""Localize the four overhang-wall layers without retaining printer instructions."""
from accepted import *
import re

def window(raw,target):
    layer=0
    feature=''
    x=y=None
    rows={}
    for line in raw.splitlines():
        if line==b'; CHANGE_LAYER':layer+=1
        if layer>max(target):break
        if line.startswith(b'; FEATURE: '):feature=line[11:].decode().strip()
        if not layer or not line.startswith((b'G0 ',b'G1 ',b'G2 ',b'G3 ')):continue
        cmd={k:float(v) for k,v in re.findall(rb' ([XYE])(-?[0-9.]+)',line)}
        x=cmd.get(b'X',x)
        y=cmd.get(b'Y',y)
        if not any(t-1<=layer<=t for t in target) or not ({b'X',b'Y'}&cmd.keys()) or cmd.get(b'E',0)<=0:continue
        rad=round(math.hypot(x-128,y-128),2)
        if rad>16 and layer<100:continue
        runs=rows.setdefault(layer,[])
        if not runs or runs[-1]['type']!=feature:
            runs.append(dict(type=feature,count=0,start=rad,lo=rad,hi=rad))
        item=runs[-1]
        item.update(lo=min(item['lo'],rad),hi=max(item['hi'],rad),count=item['count']+1,end=rad)
    return {k:dict(n=len(v),runs=v[:12],tail=v[-4:]if len(v)>12 else [])for k,v in rows.items()}

def review(dest):
    assert not dest.exists() and __debug__
    r=job(__file__)|dict(slices={})
    for k,folder in [('receiver','socket-e'),('donor-servo-adapter',None),('wheel','wheel-d')]:
        v=partset(folder)[k] if folder else load(HERE/'print-register.json')[k]
        match=load(OUT/folder/'plates.json')['plates'][k] if folder else load(WORK/'dense.json')['M3'][k]
        with tempfile.TemporaryDirectory(dir=OUT,prefix='private-') as t:
            slicer.WORK=Path(t)
            p=slice_at_count(k,read(v['stl']),v['pose'],90,Path(t))
            for field in ('toolpaths','estimate_g','profile_bindings','source_sha256','process','orientation'):
                assert p[field]==match[field],(k,field)
            with zipfile.ZipFile(Path(t)/'sliced.3mf')as z:
                local=window(z.read('Metadata/plate_1.gcode'),p['toolpaths']['flagged_layers']['Overhang wall'])
            r['slices'][k]=dict(source=v['stl'],pose=v['pose'],bands=p['extrusion_endpoints'],local=local)
            print(k,p['extrusion_endpoints'],flush=True)
            save(dest,r)
    confirm(r)
    r['status']='localized'
    save(dest,r)
if __name__=='__main__':review(OUT/sys.argv[1])
