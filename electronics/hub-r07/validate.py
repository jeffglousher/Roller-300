"""Offline R07 design checks. Use -B. --write refreshes only the report and label."""
from pathlib import Path
import csv
import json
import math
import struct
import sys
from itertools import combinations
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / 'hub-r06'))
from verify import boxes, identity, overlap, rays, require

def load(name):
    return json.loads((HERE / name).read_bytes())

def rows(name):
    with (HERE/name).open(encoding='utf-8-sig',newline='') as f:
        data=list(csv.DictReader(f))
    require(data and all(None not in r and all(r.values()) for r in data),name)
    return data

def label():
    # Quarter sector, six cycles. Inward at both cut edges. White base is required.
    def at(r,deg):
        return ' '.join(f'{9+r*f(math.radians(deg)):.4f}' for f in (math.cos,math.sin))
    def sector(a,b,col):
        inner,outer=116.7,121.5
        d=f'M{at(inner,a)} L{at(outer,a)} A{outer} {outer} 0 0 1 {at(outer,b)} L{at(inner,b)} A{inner} {inner} 0 0 0 {at(inner,a)}Z'
        return f'<path fill="{col}" d="{d}"/>'
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="140mm" height="140mm" viewBox="0 0 140 140">',
           '<title>R07 wheel test label, quarter section at actual size</title>',
           '<rect width="140" height="140" fill="white"/>',sector(0,90,'white')]
    parts += [sector(15*i,15*i+7.5,'black') for i in range(6)]
    parts += [sector(0,90,'none').replace('fill="none"','fill="none" stroke="#888" stroke-width=".09"'),
              '<path d="M6 9h6M9 6v6 M12 62h50 M12 60v4 M62 60v4" stroke="black" stroke-width=".2"/>',
              '<g font-family="sans-serif" font-size="3.5" fill="black">',
              '<text x="12" y="26" font-size="5">ROLLER 300  /  R07</text>',
              '<text x="12" y="34">Wheel reader test  ·  1 of 4 identical arcs</text>',
              '<text x="12" y="41">Matte white stock  ·  100% scale</text>',
              '<text x="12" y="48">Keep the white gaps. Cut on the fine lines.</text>',
              '<text x="12" y="56">R116.7–121.5 mm  ·  6 pairs per arc</text>',
              '<text x="12" y="69">Check 50 mm between ticks</text></g></svg>']
    return '\n'.join(parts)+'\n'

def measure_band(path,plane):
    raw=path.read_bytes()
    require(len(raw)==84+50*struct.unpack_from('<I',raw,80)[0],'STL count')
    area=0
    radii=set()
    shortest=999
    for t in struct.iter_unpack('<12x9f2x',raw[84:]):
        if max(abs(y-plane) for y in t[1::3])>.001:
            continue
        pts=[(x,z-123) for x,z in zip(t[::3],t[2::3])]
        (x,z),(u,v),(a,b)=pts
        area+=abs((u-x)*(b-z)-(a-x)*(v-z))/2
        radii.update(round(math.hypot(i,j),2) for i,j in pts)
        for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1]):
            if min(math.hypot(x,z), math.hypot(u,v)) > 122:
                shortest=min(shortest, math.hypot((x+u)/2,(z+v)/2))
    require(radii=={116,122.2} and abs(area-math.pi*(122.2**2-116**2))<1,'ring')
    require(shortest>121.5,'outer facets')
    require(10<=plane-95<=20,'reader distance')
    return dict(source=identity(path),area_mm2=round(area,2),radii_mm=sorted(radii),
                radial_margin_mm=[.7,round(shortest-121.5,3)],plane_y_mm=plane,
                stand_off_mm=round(plane-95,2))

def wheel(machine):
    band=measure_band(ROOT/'design/modular-drive/wheel-f/wheel.stl',110)
    # Target only. Bounds reserve a reader and local clip, not its reach from the chassis.
    x,z=80,123+math.sqrt(119.1**2-80**2)
    for side,idx in [(1,'155'),(-1,'156')]:
        lo,hi=machine[idx]
        require(abs((lo[1] if side==1 else hi[1])*side-110)<.001 and abs(hi[0]-122.2)<.001,'wheel plane')
        y=sorted([74*side,95*side])
        gauge=[[x-15,y[0],z-15],[x+15,y[1],z+15]]
        require(not any(overlap(gauge,b) for b in machine.values()),'reader')
    return dict(**band,target_xyz_mm=[x,'±110',round(z,2)],
                face_y_mm='±95',pairs=24,mm_per_rising_edge=round(math.pi*246/24,2),
                Hz_at_61_rpm=24*61/60,Hz_at_10_rpm=4)

def assembly():
    s=load('compact/assembly.json')
    c=load('compact/contacts.json')
    require(s['release'] is False and c['model']==s['model'],'study identity')
    for row in [s['model'],*s['inputs']]:
        require(row==identity(ROOT/row['path']),row['path'])
    with ZipFile(HERE/'compact/R07.limo') as f:
        project=json.loads(f.read('model.json'))
        require(len(project['document']['history']['features'])==s['features']==400 and
                len(project['views'])==8,'Limo replay')
    images={}
    for name in ('captures','inspect'):
        capture=load('compact/'+name+'.json')
        require(capture['errors']==0 and capture['model']==s['model'],'views')
        for k,row in capture['images'].items():
            require(row==identity(ROOT/row['path']),k)
            images[k]=row
    require(len(images)==7,'native images')
    hub=boxes(dict(ids=s['parts'],poses=s['poses']))
    expected=set()
    for a,b in combinations(hub,2):
        if {a,b}=={'Original','Pro'}:
            continue
        if max(max(l-h,bottom-top) for l,top,bottom,h in zip(*hub[a],*hub[b]))<=.51:
            expected.add((a,b))
    require(expected=={(a,b) for a,b,_,_ in c['pairs']} and len(expected)==len(c['pairs']),'coverage')
    conflicts=[[a,b] for a,b,_,hit in c['pairs'] if hit]
    require(conflicts==[['GH cable','PCB'],['QT cable','PCB']],'unexpected interference')
    for key,n in [('Front LED',2),('Down LED',4),('Rod ',4),('IO ',2)]:
        require(sum(k.startswith(key) for k in hub)==n,key)
    def extent(which,op):
        return [round(op(p[which][i] for p in hub.values()),3) for i in range(3)]
    bounds=[extent(0,min),extent(1,max)]
    require(bounds==[[-7,-47,147.8],[95.35,47,226]],bounds)
    size=[round(b-a,2)for a,b in zip(*bounds)]
    gap=round(hub['Thermal adapter'][0][2]-hub['Camera ribbon'][1][2],2)
    require(gap==1.95 and round(hub['Rod 61 22'][0][0]-hub['Power boot'][1][0],2)==1.8,'plug margins')
    m=load('../../design/modular-fit/M3/views.json')
    machine=boxes(dict(ids={k:k for k in m['poses']},poses=m['poses']))
    require(len(machine)==77 and not any(overlap(bounds,b) for b in machine.values()),'M3 bounds')
    optics=[]
    for name,axis,origin,angles in [('Thermal lens',(0,1,(1,2)),[95.3,0,201],[56,42]),
           ('Depth',(0,1,(1,2)),[95.35,0,160.8],[60,60]),
           ('Floor lens',(2,-1,(1,0)),[70,0,147.8],[66,41])]:
        hits=rays(name,axis,origin,angles,{**hub,**machine})
        require(not hits,(name,hits))
        optics.append(dict(name=name,origin=origin,angles=angles,bounds_hits=hits))
    field=[round(2*147.8*math.tan(math.radians(a/2)),2)for a in (66,41)]
    # A static gap above the drive does not guarantee that the wheel protects the case.
    nose=hub['Face'][1][0]
    rise=hub['Face'][1][2]-123
    inset=nose-math.sqrt(123**2-rise**2)
    floor_limit=70-machine['157'][1][0]-(147.8-machine['157'][0][2])*math.tan(math.radians(20.5))
    hits=rays('Floor lens',(2,-1,(1,0)),[70-inset,0,147.8],[66,41],machine)
    require(inset>floor_limit>0 and '157' in hits,'profile test')
    profile=dict(wheel_radius_mm=123,front_top_radius_mm=round(math.hypot(nose,rise),2),
                 rear_shift_to_cover_face_mm=round(inset,2),
                 rear_shift_until_possible_spine_shadow_mm=round(floor_limit,2),
                 possible_shadows_if_shifted=hits)
    # Keep a reusable module model. Apply one translation at the vehicle dock only.
    dx=-33
    def mounted(p):
        return [round(p[0]+dx,3),*p[1:]]
    installed=[mounted(p) for p in bounds]
    radius=math.hypot(max(abs(p[0]) for p in installed),max(abs(p[2]-123) for p in installed))
    require(radius<121 and not any(overlap(installed,b) for b in machine.values()),'Roller mounting')
    all_bodies={**machine,**{k:[mounted(p) for p in pair] for k,pair in hub.items()}}
    for test in optics[:2]:
        require(not rays(test['name'],(0,1,(1,2)),mounted(test['origin']),test['angles'],all_bodies),
                'front view after docking')
    lens=mounted(optics[-1]['origin'])
    candidates=rays('Floor lens',(2,-1,(1,0)),lens,[66,41],all_bodies)
    require(candidates and all(all_bodies[k][1][0]<lens[0] for k in candidates),'forward half')
    clear=min(lens[0]-all_bodies[k][1][0] for k in candidates)
    require(clear>=5,'spine margin')
    pitch=math.radians(10)
    x=lens[0]*math.cos(pitch)+24.8*math.sin(pitch)
    z=123-lens[0]*math.sin(pitch)+24.8*math.cos(pitch)
    dock=dict(reference='M3 vehicle frame',module_to_vehicle_mm=[dx,0,0],rotation_deg=[0,0,0],
              bounds=installed,underside_holes_mm=[[x+dx,y,148] for x in (4,54) for y in (-38,38)],
              box_radius_mm=round(radius,2),nominal_wheel_margin_mm=round(123-radius,2),
              static_bounds_hits=[],front_optics_hits=[],floor_lens=lens,
              rear_field_candidates=candidates,minimum_forward_half_clearance_x_mm=clear,
              tracking_region='Forward half after calibration and undistortion',
              usable_level_mm=[field[0],round(field[1]/2,2)],
              optical_axis_x_at_10_deg_nose_down_mm=round(x-z*math.tan(pitch),2))
    return dict(release=False,features=s['features'],bodies=len(hub),checked_near_pairs=len(expected),
                connector_overlaps=conflicts,thermal_to_csi_mm=gap,bounds=bounds,size_mm=size,
                box_reduction_pct=round(100*(1-math.prod(size)/(116.5*115*98)),1),
                M3_body_count=len(machine),Roller_installation=dock,
                rejected_unshifted=dict(profile=profile,optics=optics,full_floor_mm=field),
                wheel=wheel(machine))

def main():
    if sys.argv[1:]==['--wheel-trials']:
        data={k:measure_band(ROOT/f'design/modular-preload/{k}/wheel.stl',y)
              for k,y in [('wheel-a',110),('wheel-b',108.4)]}
        print(json.dumps(data,indent=2))
        return
    report=assembly()
    inventory={r['id'] for r in rows('../inventory.csv')}
    bom=rows('components.csv')
    for r in bom:
        require(int(r['original'])+int(r['pro'])==int(r['total']),r)
        require(r['inventory'] in inventory|{'-'},r)
    require(sum(int(r['total'])for r in bom if 'LED AA' in r['item'])==12,'two units')
    pins={(r['reference'],r['pin']):r['net'] for r in rows('core-pin-map.csv')}
    require(all(pins['J1',str(i)]=='NC' for i in (12,29,31,33)),'update reserved contacts')
    require(len(rows('interfaces.csv'))==14,'connections')
    outputs={'screen.json':json.dumps(report,indent=2,ensure_ascii=False)+'\n','wheel-quarter.svg':label()}
    for name,data in outputs.items():
        p=HERE/name
        if sys.argv[1:]==['--write']:
            p.write_bytes(data.encode())
        require(p.read_text('utf8')==data,name)
    print('PASS R07',len(bom),'parts groups, 7 views,',report['checked_near_pairs'],'pairs, 2 mating overlaps, 3 sightlines, M3 and wheel. Fit study only.')

if __name__=='__main__':
    main()
