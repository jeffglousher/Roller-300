"""Screen straight bridge moves for spacing between prior-layer path crossings.
A slicer line length alone does not measure the free span in the print.
"""
from review24 import *
import re
from collections import defaultdict

def lines(block):
    p={}
    feature=None
    for line in block.splitlines():
        if line.startswith('; FEATURE: '):feature=line[11:].strip()
        if not line.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
        last=p.copy()
        v={k:float(x)for k,x in re.findall(r'\b([XYE])([-.0-9]+)',line.split(';')[0])}
        p.update(v)
        if v.get('E',0)<=0 or not ('X'in v or 'Y'in v):continue
        if not line.startswith('G1 ') or not {'X','Y'}<=last.keys():
            assert feature!='Bridge'
            continue
        yield (last['X'],last['Y'],p['X'],p['Y']),feature

def cells(s):
    x,y,u,v=s
    for i in range(math.floor(min(x,u)/4),math.floor(max(x,u)/4)+1):
        for j in range(math.floor(min(y,v)/4),math.floor(max(y,v)/4)+1):
            yield i,j

def crossing(s,t):
    x,y,u,v=s
    u-=x
    v-=y
    a,b,w,z=t
    w-=a
    z-=b
    d=u*z-v*w
    if abs(d)<1e-10:return
    q=((a-x)*z-(b-y)*w)/d
    r=((a-x)*v-(b-y)*u)/d
    if 0<=q<=1 and 0<=r<=1:return q

def score(s,previous):
    length=math.dist(s[:2],s[2:])
    near=set()
    for key in cells(s):near.update(previous.get(key,()))
    pts=sorted({p for t in near if (p:=crossing(s,t))is not None}|{0.,1.})
    gap,i=max((b-a,j)for j,(a,b)in enumerate(zip(pts,pts[1:])))
    return dict(move_mm=round(length,3),interval_mm=round(length*gap,3),interior_crossings=len(pts)-2,
                xy=s if isinstance(s,list)else list(s),fraction=[round(v,5)for v in pts[i:i+2]])

def inspect(folder,retain):
    path=folder/'verified.json'
    report=load(path)
    rec=report['job']
    with ZipFile(ROOT/rec['files'][1]['path'])as z:raw=z.read('Metadata/plate_1.gcode')
    assert sha(raw)==rec['gcode_sha256']
    blocks=raw.decode().split('; CHANGE_LAYER\n')[1:]
    view={}
    for obj in rec['paths']['order']:
        name=obj['name']
        for n,checks in report['bridges'][name].items():
            i=int(n)-1
            assert i>0
            grid=defaultdict(list)
            for s,f in lines(blocks[i-1]):
                for k in cells(s):grid[k].append(s)
            tests=[score(s,grid)for s,f in lines(blocks[i])if f=='Bridge']
            assert len(tests)==checks['count']
            big=max(tests,key=lambda x:x['move_mm'])
            assert big['move_mm']==checks['longest_move_mm']
            view.setdefault(name,{})[n]=dict(paths=len(tests),longest_move=big,largest_interval=max(tests,key=lambda x:x['interval_mm']))
        blocks=blocks[obj['layers']:]
    assert not blocks
    for k,v in view.items():
        n=max(v,key=lambda i:v[i]['largest_interval']['interval_mm'])
        m=max(v,key=lambda i:v[i]['longest_move']['move_mm'])
        print(k,'largest spacing',n,v[n]['largest_interval']['interval_mm'],'longest at',m,v[m]['longest_move'],flush=True)
    retain[folder.name]=dict(input=ref(path),parts=view)

def review(record=False):
    assert __debug__
    assert crossing((0,0,8,0),(2,-3,2,4))==.25
    assert crossing((0,0,8,0),(2,1,2,4))is None
    assert score((0,0,8,0),{(0,0):[(2,-3,2,4),(4,-1,4,1)]})['interval_mm']==4
    data=dict(script=ref(Path(__file__)),jobs={},scope='Each G1 bridge move versus prior-layer positive extrusion G1 centerlines. Counts intersections, ignores arc support, bead width, overlaps and actual adhesion. No physical span or strength qualification.')
    for f in (K21/'chassis',D/'side',K20/'lock',K20/'fit',K23/'repeat'):
        inspect(f,data['jobs'])
    f=D/'bridges.json'
    if record:
        assert not f.exists()
        save(f,data)
    assert load(f)==data
if __name__=='__main__':
    assert sys.argv[1:] in ([],['--record'])
    review(bool(sys.argv[1:]))
