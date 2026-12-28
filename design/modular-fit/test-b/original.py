"""M3 fit experiment. Rebuild the receiver and replace only the spine and the M6 set."""
from study import *

def transition(a):
    name='Socket transition'
    points=[(0,67.65),(10.0,67.65),(5.1,70.1),(0,70.1)]
    a.call('sketch_begin',dict(name=name,plane=dict(type='origin_plane',plane='xy')))
    a.call('sketch_set_grid_snap',dict(enabled=False))
    for i,point in enumerate(points):
        other=points[(i+1)%len(points)]
        a.call('sketch_add_line_locked',{'from':dict(zip('xy',point)),'to_hint':dict(zip('xy',other))})
    a.call('sketch_finish',{})
    sk=json.loads(a.call('cad_project_model',{})['value'])['sketches'][-1]
    assert [(e['position']['x'],e['position']['y']) for _,e in sk['snapshot']['entities'] if e['type']=='point'] in (points,points+points[:1]),sk
    a.call('solid_revolve',dict(sketch_name=name,profile_indices=[0],axis_origin=dict(x=0,y=0),
          axis_direction=dict(x=0,y=1),angle_deg=360,flip=False,operation='new_body',target_body_ids=[]))
    return a.placed(a.added(),[0,0,123])

def build(a,export,r):
    # Start at M2. Add 0.15 mm of rail to each side of both pairs of guides.
    # Keep the locating shoulders at Y10 and 70, floor, holes and outer contour.
    files=catalog()
    r['inputs'].append(files['spine'])
    read(files['spine'])
    floor=a.import_ref('M2 spine',ROOT/files['spine']['path'])
    for s in (-1,1):
        a.combine(floor,a.box('Inner rail '+str(s),[21.15 if s>0 else -22,-70,61],[.85,140,8]))
        for j in (-1,1):
            a.combine(floor,a.box('Outer rail '+str((s,j)),[27.15 if s>0 else -28,69 if j>0 else -105,61],[.85,36,8]))
    export('spine',floor,'assembly Z down')
    recv=a.ring('M3 receiver',41,0,56.3,89)
    a.combine(recv,a.rounded_square('Drive mouth',1.40,56.1,67.7),'cut')
    # End taper at a flat AF10.35 cell. Leave 2.5 mm full flats for head capture.
    ramp=transition(a)
    a.combine(ramp,a.rounded_square('Mouth limit',1.4,67.5,72.5),'intersect')
    a.combine(recv,ramp,'cut')
    a.combine(recv,a.hexagonal('Bolt head cell',10.35,67.8,72.6),'cut')
    a.bore(recv,'Tie passage',6.7,72.5,77.3)
    a.combine(recv,a.hexagonal('Drive socket',25.8,76.95,87.1),'cut')
    a.bore(recv,'Journal',35.4,87,89.1)
    export('receiver',recv,'inboard down')
    stud=a.ring('Reversed M6x75',6,0,72.5,147.6)
    a.combine(stud,a.hexagonal('Captured M6 head',10,68.6,72.6))
    a.combine(stud,a.ring('Washer',12,0,138,139.6))
    a.combine(stud,a.hexagonal('External locknut',10,139.6,145.6))
    export('axle',stud,None)

if __name__=='__main__':author(WORK/sys.argv[1],build)
