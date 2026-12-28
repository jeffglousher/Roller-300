"""M4 wheel. One keyed journal, drive web and rim. Bed at Y145.3."""
from base import *

def make(a,export,r):
    r['inputs']+=[ref(OUT/'base.py'),ref(HERE/'rotor.py')]
    rim=a.ring('Tire seat',241.6,232,111,145.3)
    stop=stop_profile(a)
    a.bore(stop,'Rim inner',232,109.9,115.1)
    a.combine(rim,stop)
    a.repeats(rim,a.box('Axial tread guide',[119.9,111.2,119.8],[2.4,34.4,6.4],math.pi/6))
    # Outer face starts as a through tool passage, then slopes down to the washer land.
    core=turn(a,'Monolithic wheel section',[(13,145.3),(51,145.3),(51,136),(33,136),
        (27,130),(20.5,130),(20.5,124),(17.5,124),(17.5,89),(4,89),
        (4,138),(8.4,138),(13,142.6)])
    tenon=a.hexagonal('Torque plug',22,78,89.3)
    a.bore(tenon,'Tie clearance',8,77.8,89.4)
    a.combine(core,tenon)
    name='Six forked spokes'
    a.call('sketch_begin',dict(name=name,plane=dict(type='origin_plane',plane='xz')))
    a.call('sketch_set_grid_snap',dict(enabled=False))
    a.call('sketch_add_spline',dict(points=[dict(x=x,y=123+z)for x,z in OUTLINE]))
    a.call('sketch_finish',{})
    a.call('solid_extrude',dict(sketch_name=name,profile_indices=[0],operation='new_body',
           extent=dict(type='symmetric',distance=15),taper_angle_deg=0,flip=False,target_body_ids=[]))
    spoke=a.added()
    a.move(spoke,[0,137.8,0])
    a.bore(spoke,'Fork roots',92,124,146)
    a.combine(spoke,a.ring('Clear tread',270,238,124,146),'cut')
    a.repeats(core,spoke,mode='join')
    a.combine(core,rim)
    # Deepen the boss inward. Leave 3.2 mm behind the trim nuts.
    a.repeats(core,a.ring('Rim boss',13,0,137,145.3,(111,123)),mode='join')
    a.repeats(core,a.ring('Ring screw',3.6,0,136.9,146,(111,123)))
    a.repeats(core,a.nut('M3 AF5.5',5.85,111,123,136.9,142.1))
    export('wheel',core)

if __name__=='__main__':author(OUT/sys.argv[1],make)
