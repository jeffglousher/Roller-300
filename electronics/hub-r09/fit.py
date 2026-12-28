"""Offline source-bound M5 broad phase and floor light/vision screen."""
import json,itertools,math,struct,sys,hashlib,zipfile
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(here.parent/'hub-r06'))
from verify import rays,identity
def load(p):return json.loads(p.read_bytes())
def check(r):assert identity(root/r['path'])==r,r

def check_harness(seated):
    """Match the retained native replay, exported parts and images to this assembly."""
    folder=here/'harness'
    report=load(folder/'check.json')
    captures=load(folder/'captures.json')
    assert not report['release'] and report['application']==seated['application']
    assert report['model']==captures['model'] and captures['errors']==0
    assert report['inputs'][1]==seated['model']
    for row in [report['model'],*report['inputs'],*report['parts'],*captures['images'].values()]:
        check(row)
    assert len(report['parts'])==6 and set(captures['images'])=={'depth','installed','restraints','route'}
    with zipfile.ZipFile(folder/'Harness.limo') as archive:
        model=json.loads(archive.read('model.json'))
    assert len(model['document']['history']['features'])==report['features']
    assert seated['parts'].items()<=report['ids'].items()
    assert len(set(report['ids'].values()))==report['body_count']==len(seated['parts'])+3
    pairs={(a,b):d for a,b,d in report['checked_pairs_mm']}
    assert len(pairs)==267 and min(pairs.values())>=0
    assert pairs['Depth stop 1','Depth plug']>=.5
    for side in (-1,1):
        assert pairs['Depth PCB',f'M2.5 stem 87 {side}']>=.4
    for label,points,length,trial in [
            ('T2','t2_trial_points_mm','t2_minimum_wire_mm','t2_trial_catalog_mm'),
            ('DEPTH','depth_wire_waypoints_mm','depth_polyline_mm','depth_trial_catalog_mm')]:
        route=report[points]
        measured=round(sum(map(math.dist,route,route[1:])),2)
        assert measured==report[length] and measured<report[trial]
        print(label,'nominal path',measured,'mm, trial',report[trial],'mm')
    assert min(report['collector_axis_margins_mm'])>1
    print('Harness evidence matches',len(pairs),'native pairs. Flexible leads still require testing.')

def distance(a,b):
    return math.sqrt(sum(max(l-t,u-h,0)**2 for l,h,u,t in zip(*a,*b)))
def main():
    assert __debug__
    m=load(here/'installed/assembly.json')
    check_harness(m)
    contacts=load(here/'installed/contacts.json')
    assert contacts['model']==m['model']
    for row in [m['model'],*m['inputs']]:check(row)
    cad=load(here/'installed/captures.json')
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
    # Lower rigid parts 30 mm with cover off. Box sweeps only for the core.
    def sweep(held,group):
        hits=[]
        for key in sorted(group):
            a,b=dock[key]
            for other in sorted(held):
                l,h=dock[other]
                if all(min(t+dz,v)-max(s,u)>.001 for s,t,u,v,dz in zip(a,b,l,h,[0,0,30])):
                    if key=='Pi packages' and other.startswith('Pi seat 26.5'):
                        continue  # vertical land cut through full component envelope
                    if key=='Rear bridge' and other in ('Power boot','Data boot'):
                        # For a vertical descent the beam is closest at the final pose.
                        # Feet are centered at Y 1 and 15.25. Both boots end by Y -3.9.
                        assert max(dock[k][1][1] for k in ('Power boot','Data boot')) < -2.2
                        assert h[2]+.999 < 190.5
                        continue
                    hits.append([key,other])
        return hits
    base={k for k in dock if k.startswith(('Pi seat','Front LED','Down LED','Emitter','Guide ','Front post ','USB C ','M2.5 head','M2.5 stem','Nut gauge')) or k in ('Pi socket','J8 Micro B','PCB','U7 controller') or k[0] in 'UCRDQ' and k[1:].isdigit()}
    computer={'Pi','Pi header','Pi packages','Power boot','Data boot'}
    order=[computer,{'OTG end','GH cable','QT cable'},{'Rear bridge'}, {k for k in dock if k.startswith('Isolator')}]
    negative=sweep(base|{'Rear bridge'},computer)
    assert ['Power boot','Rear bridge'] in negative and ['Data boot','Rear bridge'] in negative
    results=[]
    for stage in order:
        hit=sweep(base,stage)
        assert not hit,hit
        results.append(dict(step=sorted(stage),against=len(base),hits=hit))
        base.update(stage)
    for variant in ('Original','Pro'):
        unit={variant,'Flight processor','Flight lower parts','Power GH6','Servo leads','Serial 2'}
        hit=sweep(base,unit)
        assert not hit,hit
        results.append(dict(step=sorted(unit),against=len(base),hits=hit))
    gaps_usb={a+' / '+b:round(distance(dock[a],dock[b]),2) for a,b in [('Power boot','OTG end'),('Pi','OTG end'),('GH cable','Pi'),('QT cable','Servo leads')]}
    gaps_usb['Boot top / bridge underside']=round(190.5-dock['Data boot'][1][2],2)
    assert min(gaps_usb.values())>=1
    print('assembly order',negative,gaps_usb)
    dock['Cover'][1][2]=226
    dock['Rise']=[[39,-38.5,225],[57.5,38.5,230]]
    radius=max(math.hypot(x,z-123) for a,b in dock.values() for x in (a[0],b[0]) for z in (a[2],b[2]))
    gaps=sorted((distance(a,b),name,k) for name,a in dock.items() for k,b in machine.items())
    # The sole's enclosing box hides all four head recesses. Confirm the
    # native features and compare the maximum screw envelopes to their walls.
    with zipfile.ZipFile(here/'installed/Dock.limo') as arc:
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
    result=dict(release=False,order=results,bridge_first_conflicts=negative,plug_gaps_mm=gaps_usb,pockets=pockets,wheel_mesh=wheel_part['stl'],triangles_per_wheel=len(tris),hub=m['model'],chassis=views['model'],frame_mesh=mesh,chassis_bodies=len(machine),
        shift_mm=[-33,0,0],hub_bodies=len(m['parts']),pairs=len(pairs),nearby=[[round(d,4),a,b] for d,a,b in gaps if d<=2.01],
        silhouette_margin_mm=round(123-radius,3),floor_candidates=candidates,frame_triangles=len(bounds),last_possible_shadow_x=round(x_max,4),
        rods=rods,scope='Static chassis screen. Vertical sweeps cover the named rigid core groups only. The camera is at X37. Rod check uses vertical 6.4 mm square columns, without photometry.')
    (here/'fit.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':main()
