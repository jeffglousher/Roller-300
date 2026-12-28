"""Conservative visibility from nominal lenses versus retained native display bounds."""
from pathlib import Path
import math
import json
from hashlib import sha256
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def get(p):
    return json.loads((HERE/p).read_bytes())


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def identity(p):
    raw=p.read_bytes()
    return dict(path=p.relative_to(ROOT).as_posix(),sha256=sha256(raw).hexdigest(),bytes=len(raw))


def boxes(j):
    return {k:[j["poses"][str(i)][s] for s in ("bbox_min","bbox_max")] for k,i in j["ids"].items()}


def instrument_limits():
    j=get("layout.json")
    m=get("../../design/modular-drive/M2/assembly.json")
    drive={"M2/spine":m["spine"]}
    for side in ("left","right"):
        drive.update({side+"/"+name:k for name,k in m[side].items()})
    machine=boxes(dict(ids=drive,poses=m["poses"]))
    hub=boxes(j)
    return hub,machine


def overlap(a,b):
    return all(min(hi,top)-max(lo,bottom)>.001
               for lo,hi,bottom,top in zip(*a,*b))


def rays(name,axis,origin,angles,all_boxes):
    # At any forward distance inside one axis-aligned box, the section is
    # nested in the section at the far end. This is a conservative screen.
    axis_i,sign,axes=axis
    hits=[]
    for item,(lo,hi) in all_boxes.items():
        if item==name:
            continue
        far=(hi[axis_i]-origin[axis_i]) if sign==1 else (origin[axis_i]-lo[axis_i])
        if far<=.001:
            continue
        # The PCB's overall box includes intentionally empty component space.
        if all(max(lo[i]-origin[i],origin[i]-hi[i],0)<=far*math.tan(math.radians(fov/2))
               for i,fov in zip(axes,angles)):
            hits.append(item)
    return hits


def screen(limits=None):
    hub,machine=limits if limits is not None else instrument_limits()
    all_boxes={**machine,**hub}
    pos=(0,1,(1,2))
    down=(2,-1,(1,0))
    optics=[('ThermalGlass',pos,[72,0,195],[50,37.2]),
            ('ThermalGlass',pos,[72,0,195],[56,42]),
            ('DepthAperture',pos,[82.5,0,150.795],[60,60]),
            ('CameraLens',down,[66,0,118],[66,41]),
            ('CameraLens',down,[66,0,118],[102,67])]
    results=[]
    for key,axis,origin,angles in optics:
        lo,hi=hub[key]
        require(abs(origin[axis[0]]-(hi if axis[1]==1 else lo)[axis[0]])<.005,key)
        results.append(dict(name=key,origin=origin,angles=angles,
                       possible_obstructions=rays(key,axis,origin,angles,all_boxes)))
    holds={k:v for k,v in hub.items() if k.startswith(('Tower','Seat'))}
    overlap_list=[]
    swept=[]
    for name,(a,b) in hub.items():
        for obj,box in machine.items():
            if overlap((a,b),box):
                overlap_list.append([name,obj])
        if name in holds:
            continue
        for obj,box in {**machine,**holds}.items():
            if overlap((a,[b[0],b[1],b[2]+44]),box):
                swept.append([name,obj])
    x,z=66,118
    wheel_r=123
    lateral=2*z*math.tan(math.radians(33))
    longitudinal=2*z*math.tan(math.radians(20.5))
    v=2*math.pi*wheel_r*61/60
    pixel=lateral/640
    pose=[]
    for angle in [-20,-15,-10,0,10,15,20]:
        # Nose down is positive rotation about +Y at the axle.
        t=math.radians(angle)
        lens_x=x*math.cos(t)+(z-wheel_r)*math.sin(t)
        height=wheel_r-x*math.sin(t)+(z-wheel_r)*math.cos(t)
        pose.append(dict(pitch_deg=angle,lens_height_mm=round(height,2),
                         centre_x_mm=round(lens_x-height*math.tan(t),2),
                         floor_rear_mm=round(lens_x-height*math.tan(t+math.radians(20.5)),2),
                         floor_front_mm=round(lens_x-height*math.tan(t-math.radians(20.5)),2)))
    return dict(cases=results,machine_count=len(machine),hub_count=len(hub),
                contact_candidates=overlap_list,lift_44_candidates=swept,
                floor_mm=[round(lateral,2),round(longitudinal,2)],mm_per_pixel=round(pixel,4),
                ideal_mm_s=round(v,2),one_pixel_us=round(1e6*pixel/v),pitch_cases=pose,
                depth_width_distance_mm=round(296.6/2/math.tan(math.radians(30)),2))

def verify():
    def bound(row):
        require(identity(ROOT/row['path'])==row,row['path'])
    for row in (get('layout.json'),get('installed.json'),get('captures.json'),
                get('pairs.json'),get('travel.json')):
        for key in ['model','source','M2','m2','layout','code','P08']:
            if key in row:
                bound(row[key])
        for source in row.get('sources',[])+list(row.get('inputs',{}).values()):
            bound(source)
        for capture in row.get('captures',[]):
            bound(capture['file'])
    data=get('installed.json')
    render=get('captures.json')
    require(render['errors']==0 and render['views']==9 and len(render['captures'])==5,'capture')
    with ZipFile(HERE/'R06-in-Roller.limo') as z:
        project=json.loads(z.read('model.json'))
        require(len(project['document']['history']['features'])==render['features'],'history')
        require(len(project['views'])==9,'saved views')
    m=get('../../design/modular-drive/M2/assembly.json')
    for key,i in data['ids'].items():
        original=m['spine'] if key=='spine' else m['right']['servo'] if key=='opposite' else (
            m['right'][key[6:]] if key.startswith('right-') else m['left'][key])
        for b in ('bbox_min','bbox_max'):
            require(all(abs(x-y)<.005 for x,y in zip(data['poses'][str(i)][b],
                        m['poses'][str(original)][b])),key)
    measured=get('pairs.json')
    pairs={tuple(p['labels']):p['result'] for p in measured['pairs']}
    bad={k for k,r in pairs.items() if r['interfering']}
    require(measured['complete'] and len(pairs)==len(measured['pairs'])==41,'native checks')
    require(bad=={('hood','TOPDON'),('hood','PCB'),('hood','DepthBoard'),
                  ('PCB','gh'),('PCB','sh_a')},'obstructions')
    for key,clear in [(('ThermalPlug','PCB'),3),(('ThermalPlug','CameraBridge'),3.5),
                      (('PowerPlug','P08'),.1),(('FCstack','PCB'),12)]:
        require(abs((pairs.get(key) or pairs[key[::-1]])['minimum_clearance_mm']-clear)<.001,key)
    r=screen()
    require(r['machine_count']==77 and r['hub_count']==37,'assembly counts')
    require(not any(row['possible_obstructions'] for row in r['cases'][:4]),'sightlines')
    require('M2/spine' in r['cases'][4]['possible_obstructions'],'wide control')
    travel=get('travel.json')['observations']
    require([item['rise'] for item in travel]==[0,5,10,15,20,44],'samples')
    names=set(travel[0]['gaps'])
    require(len(names)==6 and all(set(row['gaps'])==names for row in travel),'P08 candidates')
    # Separation decreases by at most the length of a pure translation. Use
    # nearest sample so no intermediate shift is more than half a step away.
    bound_mm=min(min(min(a['gaps'].values()),min(b['gaps'].values()))-(b['rise']-a['rise'])/2
                 for a,b in zip(travel,travel[1:]))
    require(bound_mm>2.5,'lift')
    expected={('P08',k) for k in names}
    require(set(map(tuple,r['contact_candidates']))==expected,'seated candidates')
    extra={(k,'Seat'+s) for s in 'LR' for k in ('PCB','Fork'+s)}
    require(set(map(tuple,r['lift_44_candidates']))==expected|extra,'lift candidates')
    # Fork has no solid below the seat footprint. Its drop starts at x49,
    # seat ends at x47. The PCB clears each seat and stays above it.
    for k,s in extra:
        pair=pairs.get((k,s)) or pairs[(s,k)]
        require(not pair['interfering'],(k,s))
    r['tray_travel_lower_bound_mm']=round(bound_mm,3)
    require(r==get('geometry.json'),'geometry results')
    for term in ('Found 0 DRC violations','Found 0 unconnected pads'):
        require(term in (HERE/'mechanical.rpt').read_text(encoding='utf8'),term)
    print('PASS: 37 hub bodies, 77 M2 reference boxes, 41 native pairs, 36 tray checks, 5 views captured.')
    print('P08 lower bound over 44 mm rise for six candidates:',round(bound_mm,3),'mm')
    print('Floor footprint',r['floor_mm'],'mm. Unverified optics, brackets, service and wiring.')


if __name__=='__main__':
    verify()
