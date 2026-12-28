"""Modular wheel with flat build faces. Coordinate Y increases toward the left wheel."""
from common import *


def rotor(a,export,r):
    # Axial keyways go right through the flange. No suspended pilot or pocket roofs.
    hub=a.ring('Rotor flat disk',86,8,130,138)
    a.combine(hub,a.ring('Inner race shoulder',41,8,124,130.2))
    a.combine(hub,a.ring('6007 journal',35,8,89,124.1))
    tenon=a.hexagonal('Torque tenon',25.5,78,89.2)
    a.bore(tenon,'Tie clearance',8,77.8,89.4)
    a.combine(hub,tenon)
    a.repeats(hub,a.box('Axial drive mortise',[22.3,129.9,116.8],[10.4,8.2,12.4],math.pi/6))
    a.repeats(hub,a.ring('Wheel screw',4.5,0,129.9,138.1,(37,123)))
    a.repeats(hub,a.nut('Wheel nut',7.35,37,123,129.9,136.2))
    export('hub',hub)
    # Give the locknut a real annular bearing face in PETG.
    # Check the small unsupported annulus at the pocket roof.
    receiver=a.ring('Receiver',41,0,56.3,89)
    a.combine(receiver,a.rounded_square('Socket',1.2,56.1,67.5),'cut')
    ramp=a.cone('Socket ramp',67.48,72.65,20.62,10.28)
    a.combine(ramp,a.rounded_square('Flank limit',1.2,67.4,72.8),'intersect')
    a.combine(receiver,ramp,'cut')
    a.combine(receiver,a.hexagonal('M6 AF10 retention',10.35,67.8,74.6),'cut')
    a.bore(receiver,'Tie clearance receiver',6.7,74.5,77.3)
    a.combine(receiver,a.hexagonal('Rotor tenon pocket',25.8,76.95,87.1),'cut')
    a.bore(receiver,'Journal entry',35.4,87,89.1)
    export('receiver',receiver,'inboard down')

def stop_profile(a):
    name='Tread ramp'
    points=[(114,110),(122.2,110),(117.2,115),(114,115)]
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

def wheel(a,export,r):
    # Full-height through hub and key bores share a single first layer with the web.
    rim=a.ring('Wheel tire seat',241.6,232,111,145.3)
    stop=stop_profile(a)
    a.bore(stop,'Rim inner',232,109.9,115.1)
    a.combine(rim,stop)
    a.repeats(rim,a.box('Axial tread guide',[119.9,111.2,119.8],[2.4,34.4,6.4],math.pi/6))
    core=a.ring('Flat center',102,26,138,145.3)
    a.repeats(core,a.ring('Axial screw',4.5,0,137.8,145.5,(37,123)))
    a.repeats(core,a.box('Drive lug',[22.5,132.5,117],[10,5.7,12],math.pi/6),mode='join')
    # NIW4 bifurcated ribs start at full depth outside the flange.
    name='Six forked spokes'
    a.call('sketch_begin',dict(name=name,plane=dict(type='origin_plane',plane='xz')))
    a.call('sketch_set_grid_snap',dict(enabled=False))
    a.call('sketch_add_spline',dict(points=[dict(x=x,y=123+z)for x,z in OUTLINE]))
    a.call('sketch_finish',{})
    a.call('solid_extrude',dict(sketch_name=name,profile_indices=[0],operation='new_body',
           extent=dict(type='symmetric',distance=15),taper_angle_deg=0,flip=False,target_body_ids=[]))
    spoke=a.added()
    a.move(spoke,[0,137.8,0])
    a.bore(spoke,'Keep clear of rotating flange',92,124,146)
    a.combine(spoke,a.ring('Clear tread',270,238,124,146),'cut')
    a.repeats(core,spoke,mode='join')
    a.combine(core,rim)
    a.repeats(core,a.ring('Rim boss',12,0,139,145.3,(111,123)),mode='join')
    a.repeats(core,a.ring('Ring screw',3.6,0,138.9,146,(111,123)))
    a.repeats(core,a.nut('M3 AF5.5',5.85,111,123,138.9,143.5))
    export('wheel',core)
    tread=a.ring('Replaceable indoor TPU',246,242,111.65,145.15)
    a.repeats(tread,a.box('Full length skin rib',[120.2,111.65,120],[1.1,33.5,6],math.pi/6),mode='join')
    export('tread',tread,'inboard down')
    ring=a.ring('Replaceable outer lip',244,212,145.3,148.3)
    a.repeats(ring,a.ring('M3 mounting',3.6,0,145.2,148.4,(111,123)))
    a.repeats(ring,a.ring('Recess M3 button',6.4,0,146.5,148.5,(111,123)))
    export('rim-ring',ring,'inboard down')

if __name__=='__main__':
    author(HERE/sys.argv[1],wheel if sys.argv[1].startswith('wheel') else rotor)
