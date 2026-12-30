"""Offline source-bound M5 broad phase and floor light/vision screen."""
import json,itertools,math,struct,sys,hashlib,zipfile
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(here.parent/'hub-r06'))
from verify import rays,identity
def load(p):return json.loads(p.read_bytes())
def check(r):assert identity(root/r['path'])==r,r
def distance(a,b):
    return math.sqrt(sum(max(l-t,u-h,0)**2 for l,h,u,t in zip(*a,*b)))
def main():
    assert __debug__
    m=load(here/'m5/assembly.json')
    contacts=load(here/'m5/contacts.json')
    assert contacts['model']==m['model']
    for row in [m['model'],*m['inputs']]:check(row)
    cad=load(here/'m5/captures.json')
    assert cad['model']==m['model']
    for row in cad['images'].values():check(row)
    frame=root/'design/roller-coupon'
    views=load(frame/'M5/views.json')
    reopened=load(frame/'M5/reopen.json')
    assert views['model']==reopened['model'] and reopened['reopen']['error_count']==0 and reopened['views_match'] and reopened['unchanged']
    check(views['model']);check(views['files']['frame'])
    doc=load(here/'checks.json')
    for folder,k in [(here,'source'),(here/'HOLD','plots')]:
        for key,h in doc[k].items():assert hashlib.sha256((folder/key).read_bytes()).hexdigest()==h,key
    machine={}
    for side in ['left','right','singles']:
        for k,i in views[side].items():
            if k in ['frame-coupon','wheel-center']:continue
            b=views['poses'][str(i)]
            machine[side+'.'+k]=[b['bbox_min'],b['bbox_max']]
    dock={k:[[x-33,y,z] for x,y,z in (m['poses'][str(i)]['bbox_min'],m['poses'][str(i)]['bbox_max'])] for k,i in m['parts'].items()}
    pairs={(a,b) for a,b in itertools.combinations(dock,2) if {a,b}!={'Original','Pro'} and max(max(l-t,u-h)for l,h,u,t in zip(*dock[a],*dock[b]))<=.51}
    assert pairs=={(a,b) for a,b,d,hit in contacts['pairs']}
    assert {(a,b) for a,b,d,hit in contacts['pairs'] if hit}=={(f'M2.5 stem {x} {s}',f'Nut gauge {x} {s}') for x in [73,87] for s in [-1,1]}
    dock['Cover'][1][2]=226
    dock['Rise']=[[39,-38.5,225],[57.5,38.5,230]]
    radius=max(math.hypot(x,z-123) for a,b in dock.values() for x in (a[0],b[0]) for z in (a[2],b[2]))
    gaps=sorted((distance(a,b),name,k) for name,a in dock.items() for k,b in machine.items())
    # The sole's enclosing box hides all four head recesses. Confirm the
    # native features and compare the maximum screw envelopes to their walls.
    with zipfile.ZipFile(here/'m5/Dock.limo') as arc:
        history=arc.read('model.json').decode()
    pockets={}
    refined=[]
    for d,a,k in gaps:
        if a=='Sole' and '.M4.' in k:
            lo,hi=machine[k]
            x=14.95 if lo[0]>0 else -14.95
            y=19 if lo[1]>0 else -19
            assert f'"Head pocket {x+33:.2f} {y}"' in history
            gap=min(lo[0]-x+6.5,x+6.5-hi[0],lo[1]-y+6.5,y+6.5-hi[1],149.8-hi[2])
            assert gap>1.99
            pockets[k]=dict(center=[x,y],before_mm=round(d,3),after_mm=round(gap,3))
            d=gap
        refined.append((d,a,k))
    assert len(pockets)==4
    gaps=sorted(refined)
    print('closest',gaps[:5])
    assert gaps[0][0]>0 and radius<123
    allbounds={**dock,**machine}
    for name,o,fov in [('Thermal lens',[62.3,13,206],[56,42]),('Depth',[62.35,0,160.8],[60,60])]:
        hits=rays(name,(0,1,(1,2)),o,fov,allbounds)
        print(name,hits);assert not hits
    lens=[37,0,147.8]
    def floor(items):return rays('Floor lens',(2,-1,(1,0)),lens,[66,41],items)
    candidates=floor(allbounds)
    path=frame/'integral/frame.stl'
    mesh=identity(path)
    assert mesh['sha256'] in (frame/'integral/build.json').read_text()
    triangles=[list(zip(*[iter(t)]*3)) for t in struct.iter_unpack('<12x9f2x',path.read_bytes()[84:])]
    bounds={i:[list(map(min,zip(*pts))),list(map(max,zip(*pts)))] for i,pts in enumerate(triangles)}
    assert all(abs(x-y)<.1 for j,op in enumerate([min,max]) for x,y in zip(machine['singles.frame'][j],map(op,zip(*[box[j]for box in bounds.values()]))))
    hits=floor(bounds)
    wheel=root/'design/modular-preload/wheel-d/wheel.stl'
    wheel_part=load(wheel.parent/'build.json')['parts']['wheel']
    assert wheel_part['stl']==identity(wheel) and wheel_part['step']==views['files']['wheel']
    check(views['files']['wheel'])
    tris=[list(zip(*[iter(t)]*3)) for t in struct.iter_unpack('<12x9f2x',wheel.read_bytes()[84:])]
    for side,sign in [('left',1),('right',-1)]:
        w={}
        for j,tr in enumerate(tris):
            pts=[(sign*x,sign*y,z) for x,y,z in tr]
            w[j]=[list(map(min,zip(*pts))),list(map(max,zip(*pts)))]
        assert all(abs(x-y)<.1 for j,op in enumerate([min,max]) for x,y in zip(machine[side+'.wheel'][j],map(op,zip(*[box[j]for box in w.values()]))))
        assert not floor(w)
    x_max=max([bounds[k][1][0] for k in hits]+[allbounds[k][1][0]for k in candidates if k not in ['singles.frame','left.wheel','right.wheel']])
    print('floor',candidates,'frame max X',x_max)
    rods={}
    for x,y in itertools.product((28,48),(-22,22)):
        cone=[[x-3.2,y-3.2,0],[x+3.2,y+3.2,147.94]]
        rods[f'{x},{y}']=[k for k,b in machine.items() if k!='singles.frame' and distance(b,cone)==0]
        if any(distance(b,cone)==0 for b in bounds.values()):rods[f'{x},{y}'].append('frame')
    print('rod axial obstruction candidates',rods)
    assert not any(rods.values()) and x_max<lens[0]
    result=dict(release=False,pockets=pockets,wheel_mesh=wheel_part['stl'],triangles_per_wheel=len(tris),hub=m['model'],chassis=views['model'],frame_mesh=mesh,chassis_bodies=len(machine),
        shift_mm=[-33,0,0],hub_bodies=len(m['parts']),pairs=len(pairs),nearby=[[round(d,4),a,b] for d,a,b in gaps if d<=2.01],
        silhouette_margin_mm=round(123-radius,3),floor_candidates=candidates,frame_triangles=len(bounds),last_possible_shadow_x=round(x_max,4),
        rods=rods,scope='Static bounds in the installed pose only. The camera is at X37. Rod check uses vertical 6.4 mm square columns, without photometry.')
    (here/'fit.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':main()
