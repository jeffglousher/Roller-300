"""Read-only check of the native study, pitch sensitivity and off-axis optical proposal."""
import hashlib, json, math, zipfile
from pathlib import Path
D=Path(__file__).resolve().parent
ROOT=D.parents[2]
def load(p):
    return json.loads(p.read_bytes())
def verify(r):
    p=ROOT/r['path']
    assert p.stat().st_size==r['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'],p
    return p
def bounds(k,i,dx=0):
    return [[x+dx,y,z] for x,y,z in (k['poses'][str(i)][n] for n in ('bbox_min','bbox_max'))]
def limit(a,b):
    # Largest separating interval. Positive means disjoint on at least one axis.
    return max(max(p-v,u-q) for p,q,u,v in zip(*a,*b))
def check():
    assert __debug__
    s=load(D/'study.json')
    photos=load(D/'captures.json')
    assert photos['model']==s['model'] and photos['errors']==0
    for r in [s['script'],s['original'],*photos['images'].values()]: verify(r)
    k=load(verify(s['source']))
    h=load(verify(s['hub']))
    assert k['model']==s['original'] and s['replayed']
    with zipfile.ZipFile(verify(s['model'])) as z:
        doc=json.loads(z.read('model.json'))
        assert len(doc['document']['history']['features'])==s['features']
        assert len(doc['views'])==34
    assert s['exact']['stock_frame_pack'][1]>0 and len(s['blocked'])==5
    assert all(v==0 for n,(d,v) in s['exact'].items() if n!='stock_frame_pack')
    assert s['exact']['revised_frame_pack'][0]==2 and s['frame_mesh']==dict(
        connected_components=1,boundary_edge_count=0,nonmanifold_edge_count=0)
    b=s['dims']
    (x0,y0,z0),(x1,y1,z1)=b['A110B']
    (bx,by,bz),(face,_,bt)=b['A1903']
    wx=b['Wall bracket'][0][0]
    r=-bounds(k,k['left']['tread_contact'])[0][0]
    assert (x0+x1,y0+y1,x1-x0,y1-y0,z1-z0)==(0,0,147,50,44)
    assert x0==face and (z0+z1)/2==(bt+bz)/2==58
    assert (r,face-wx,bx-wx,-wx-r,bz,b['Sled'][0][0]-x0)==(123,63,40,13.5,6.5,3)
    obstacles={**b,'frame stock bounds':bounds(k,k['singles']['frame']),
        'cross tie':[[-19.7,-31,30],[19.7,31,60]]}
    obstacles.update({side+'.'+n:bounds(k,i) for side in ('left','right') for n,i in k[side].items()})
    # Include all existing hub parts as obstacles, even those that will move.
    obstacles.update({'hub.'+n:bounds(h,i,-33) for n,i in h['parts'].items()})
    def screen(label,fn):
        gaps=[(limit(box,v),n) for n,v in obstacles.items() if (box:=fn(v)) is not None]
        sep,name=min(gaps)
        assert sep>0,(label,sep,name)
        print(label, 'smallest separating interval',round(sep,2),name)
    # Lens point, standard 66 x 41 degree full field, full width along X.
    x,y,z=88,61,115
    screen('sensor envelope',lambda v:[[x-14,y-14,z],[x+14,y+14,z+15]])
    for extra in (0,1):
        a,c=(math.tan(math.radians(f+extra)) for f in (33,20.5))
        def cone(v):
            low=max(0,v[0][2])
            if low>z or v[1][2]<0:return None
            dx,dy=a*(z-low),c*(z-low)
            return [[x-dx,y-dy,low],[x+dx,y+dy,z]]
        screen('frustum +%d degrees per half angle'%extra,cone)
        print('floor patch',round(2*z*a,1),round(2*z*c,1))
    # Screen ideal straight segments from four outboard guide tips to the floor.
    # Physical guide bends, spread, exposure and flux are unverified.
    obstacles['camera reserve']=[[x-14,y-14,z],[x+14,y+14,z+15]]
    for side in (-1,1):
        for xx in (46,56):
            def beam(v):
                lo,hi=max(0,v[0][2]),min(125,v[1][2])
                if lo>hi:return None
                p,q=sorted(side*(61-23*t/125) for t in (lo,hi))
                return [[88-(88-xx)*hi/125,p,lo],[88-(88-xx)*lo/125,q,hi]]
            screen('light %d,%d'%(xx,side*38),beam)
    for deg in (-5,-3,0,3,5):
        t=math.radians(deg)
        dx=-x0*(1-math.cos(t))+(r-58)*math.sin(t)
        dz=x0*math.sin(t)+(r-58)*(1-math.cos(t))
        print('pitch / rear center delta X Z',deg,round(dx,3),round(dz,3))
    print('PASS',s['features'],'features,',len(photos['images']),'native captures')
if __name__=='__main__': check()

