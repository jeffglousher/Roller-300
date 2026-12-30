"""K17. Inverted single holder with one race slot and six counterbores."""
from clear17 import *
from check14 import native
TOP=148.
def plate(a,name,poly,z0,z1):
    a.call('sketch_begin',dict(name=name,plane=dict(type='origin_plane',plane='xy')))
    a.call('sketch_set_grid_snap',dict(enabled=False))
    for i,p in enumerate(poly):
        a.call('sketch_add_line_locked',{'from':dict(zip('xy',p)),'to_hint':dict(zip('xy',poly[(i+1)%len(poly)]))})
    a.call('sketch_finish',{})
    sk=json.loads(a.call('cad_project_model',{})['value'])['sketches'][-1]
    pts=[(e['position']['x'],e['position']['y'])for _,e in sk['snapshot']['entities']if e['type']=='point']
    assert pts==poly or pts==poly+poly[:1],pts
    a.call('solid_extrude',dict(sketch_name=name,profile_indices=[0],operation='new_body',
        extent=dict(type='symmetric',distance=z1-z0),taper_angle_deg=0,flip=False,target_body_ids=[]))
    return a.placed(a.added(),[0,0,(z1+z0)/2])

def symmetric(a,name,p,lo,hi):
    return plate(a,name,p+[(-x,y)for x,y in reversed(p)],lo,hi)

def holes(a,b,stations=STATIONS):
    for i,(x,y,z,_) in enumerate(stations):
        # Match K16's two 0.2 mm bridge layers to a circular counterbore.
        bore=cylinder_z(a,'Washer '+str(i),10.4,z,155,x,y)
        slot=a.box('First opening '+str(i),[x-2.3,y-5.2,z-.20],[4.6,10.4,1])
        a.combine(slot,cylinder_z(a,'Limit '+str(i),10.4,z-.5,z+1,x,y),'intersect')
        a.combine(slot,a.box('Second opening '+str(i),[x-2.3,y-2.3,z-.40],[4.6,4.6,1]))
        a.combine(bore,slot)
        a.combine(bore,cylinder_z(a,'Shank '+str(i),4.5,121,z+.5,x,y))
        a.combine(b,bore,'cut')

def lid(a,export,r):
    r['inputs']+=[ref(K16/'flat16.py'),ref(K16/'review/views.json'),ref(D/'clear17.py')]
    # M4 access retained. No cut through the side walls.
    b=symmetric(a,'Bearing shell',[(38.5,80.6),(41.5,83.6),(41.5,124.5),(38.5,127.5)],123,TOP)
    a.bore(b,'Outer ring lips',50.4,79,129)
    a.bore(b,'Clearance on both rings',55.2,83,124.3)
    # Thin ear, input and hub cover. Continuous lower face clears the full hub sweep.
    stem=symmetric(a,'Central web',[(22.5,23),(22.5,26),(13,35.5),(13,67.1),(26.5,80.6)],144.4,TOP)
    a.combine(b,stem)
    pad=symmetric(a,'Servo contact',[(20,12),(23,15),(23,23),(20,26)],133.5,TOP)
    a.combine(b,pad)
    holes(a,b)
    export('lid',b,'assembly Z up')
def selected():
    return BASE['files']|{'cap':load(D/'lid/build.json')['parts']['lid']['step']}
if __name__=='__main__':
    assert __debug__ and sys.argv[1:]==['lid'] and runtime_receipt()==BASE['runtime']
    author(D/'lid',lid)
