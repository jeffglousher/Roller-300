"""K3. Keep the inboard lip, tread diameter, axle lands and journal datums."""
from kit import *
from rotor import stop_profile
from square import square
R=111.1
ANGLE=math.radians(7.5)

def radial(a,target,b,mode='cut'):
    a.move(b,[0,0,0],ANGLE)
    a.repeats(target,b,n=4,mode=mode)

def make(a,export,r):
    r['inputs']+=[ref(K/'rim.py'),ref(OUT/'wheel_d.py'),ref(OUT/'square.py'),ref(HERE/'rotor.py'),ref(C/'register.json')]
    # Outer lip remains at 148.30. End the spoke and rim print face at 140.30.
    rim=a.ring('Tire seat',241.6,232,109.4,140.3)
    stop=stop_profile(a)
    a.move(stop,[0,-1.6,0])
    a.bore(stop,'Rim inner',232,108.3,115.1)
    a.combine(rim,stop)
    a.repeats(rim,a.box('Tread guide',[119.9,109.6,119.8],[2.4,32,6.4],math.pi/6))
    core=turn(a,'Wheel section',[(10.2,140.3),(51,140.3),(51,133),(31,133),
        (28,130),(20.5,130),(20.5,124),(17.5,124),(17.5,89),(4,89),
        (4,138),(6.3,138),(9.3,139.55)])
    tenon=square(a,'Wheel square',8,1,78,89.3)
    a.bore(tenon,'Tie clearance',8,77.8,89.4)
    a.combine(core,tenon)
    name='Forks'
    a.call('sketch_begin',dict(name=name,plane=dict(type='origin_plane',plane='xz')))
    a.call('sketch_set_grid_snap',dict(enabled=False))
    a.call('sketch_add_spline',dict(points=[dict(x=x,y=123+z)for x,z in OUTLINE]))
    a.call('sketch_finish',{})
    a.call('solid_extrude',dict(sketch_name=name,profile_indices=[0],operation='new_body',
           extent=dict(type='symmetric',distance=11.6),taper_angle_deg=0,flip=False,target_body_ids=[]))
    spoke=a.added()
    a.move(spoke,[0,134.5,0])
    a.bore(spoke,'Fork roots',92,124,146)
    a.combine(spoke,a.ring('Trim',270,238,124,146),'cut')
    a.repeats(core,spoke,mode='join')
    a.combine(core,rim)
    radial(a,core,a.ring('Boss',14,0,123,140.3,(R,123)),'join')
    radial(a,core,a.ring('Screw bore',4.5,0,122,141,(R,123)))
    radial(a,core,a.nut('Back loaded AF7',7.4,R,123,122,132.9))
    export('wheel',core)
    cropped=shifted(a.c,a,core,[0,0,0])
    a.combine(cropped,a.ring('Wheel center',41,0,77,145),'intersect')
    export('wheel-center',cropped)
    ring=a.ring('Thick outside ring',244,210,140.3,148.3)
    radial(a,ring,a.ring('Screw',4.5,0,140,149,(R,123)))
    radial(a,ring,a.ring('Recess',7.7,0,144,149,(R,123)))
    export('rim-ring',ring,'inboard down')
    b=a.ring('M4x20',4,0,124,144.1,(R,123))
    a.combine(b,a.ring('Cap',7,0,144,148,(R,123)))
    a.combine(b,a.nut('AF7',7,R,123,129.7,132.9))
    a.move(b,[0,0,0],ANGLE)
    export('trim',b,None)
    for k,w in [('tread',6.6),('tread_contact',6.4)]:
        t=a.ring(k+' tire',246,242,110.05,140.15)
        a.repeats(t,a.box(k+' keys',[120.2,110.05,123-w/2],[1.1,30.1,w],math.pi/6),mode='join')
        export(k,t,'inboard down' if k=='tread' else None)
if __name__=='__main__':author(K/sys.argv[1],make)
