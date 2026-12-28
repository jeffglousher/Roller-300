"""M4 wheel. One keyed journal, drive web and rim. Bed at Y143.7."""
from base import *

def make(a,export,r):
    r['inputs']+=[ref(OUT/'base.py'),ref(HERE/'rotor.py')]
    rim=a.ring('Tire seat',241.6,232,109.4,143.7)
    stop=stop_profile(a)
    a.move(stop,[0,-1.6,0])
    a.bore(stop,'Rim inner',232,108.3,115.1)
    a.combine(rim,stop)
    a.repeats(rim,a.box('Axial tread guide',[119.9,109.6,119.8],[2.4,34.4,6.4],math.pi/6))
    # Outer face starts as a through tool passage, then slopes down to the washer land.
    core=turn(a,'Monolithic wheel section',[(10.8,143.7),(51,143.7),(51,135),(33,135),
        (28,130),(20.5,130),(20.5,124),(17.5,124),(17.5,89),(4,89),
        (4,138),(6.4,138),(9.4,139.5),(10.8,141.5)])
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
    a.move(spoke,[0,136.2,0])
    a.bore(spoke,'Fork roots',92,124,146)
    a.combine(spoke,a.ring('Clear tread',270,238,124,146),'cut')
    a.repeats(core,spoke,mode='join')
    a.combine(core,rim)
    # Deepen the boss inward. Leave 3.2 mm behind the trim nuts.
    a.repeats(core,a.ring('Rim boss',13,0,135.4,143.7,(111,123)),mode='join')
    a.repeats(core,a.ring('Ring screw',3.6,0,135.3,146,(111,123)))
    a.repeats(core,a.nut('M3 AF5.5',5.85,111,123,135.3,140.5))
    export('wheel',core)
    tread=a.import_ref('Skin',ROOT/prior()['tread']['path'])
    r['inputs'].append(prior()['tread'])
    a.move(tread,[0,-1.6,0])
    export('tread',tread,'inboard down')

if __name__=='__main__':author(OUT/sys.argv[1],make)
