"""Sloping faces close the four-sided pocket above the input cushion."""
from square import *

def make(a,export,r):
    r['inputs']+=[ref(OUT/'base.py'),ref(OUT/'square.py')]
    body=a.ring('M4 receiver',41,0,56.3,89)
    well=a.rounded_square('Insert well',3.5,56.1,64.85)
    # Each XY trapezoid is symmetric across X and extruded in Z, then rotated about Y.
    name='Input slopes'
    points=[(-9.63,64.7),(9.63,64.7),(7.45,66.55),(7.45,67.5),(-7.45,67.5),(-7.45,66.55)]
    a.call('sketch_begin',dict(name=name,plane=dict(type='origin_plane',plane='xy')))
    a.call('sketch_set_grid_snap',dict(enabled=False))
    for i,point in enumerate(points):
        other=points[(i+1)%len(points)]
        a.call('sketch_add_line_locked',{'from':dict(zip('xy',point)),'to_hint':dict(zip('xy',other))})
    a.call('sketch_finish',{})
    sk=json.loads(a.call('cad_project_model',{})['value'])['sketches'][-1]
    assert [(e['position']['x'],e['position']['y'])for _,e in sk['snapshot']['entities']if e['type']=='point']in (points,points+points[:1])
    a.call('solid_extrude',dict(sketch_name=name,profile_indices=[0],operation='new_body',
           extent=dict(type='symmetric',distance=32),taper_angle_deg=0,flip=False,target_body_ids=[]))
    ramp=a.placed(a.added(),[0,0,123])
    a.move(ramp,[0,0,0],math.pi/4)
    a.combine(ramp,a.pattern(ramp,math.pi/2),'intersect')
    a.combine(ramp,a.rounded_square('Corners',3.5,64.6,67.6),'intersect')
    a.combine(ramp,turn(a,'Blend',[(0,64.61),(12.6,64.61),(9.98,67.4),(9.82,67.56),(0,67.56)]),'intersect')
    a.combine(well,ramp)
    roof=turn(a,'Taper',[(0,67.4),(9.98,67.4),(5.1,70.2),(0,70.2)])
    a.combine(roof,a.box('Roof corners',[-7.45,67.3,115.55],[14.9,3,14.9],math.pi/4),'intersect')
    a.combine(well,roof)
    a.combine(body,well,'cut')
    a.combine(body,a.hexagonal('Bolt socket',10.35,67.4,72.6),'cut')
    a.bore(body,'Bolt bore',6.7,72.5,77.3)
    a.combine(body,square(a,'Wheel interface',8,3.5,76.95,87.1),'cut')
    a.bore(body,'Journal',35.4,87,89.1)
    export('receiver',body,'inboard down')
if __name__=='__main__':author(OUT/sys.argv[1],make)
