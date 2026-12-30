"""Bottom-open 45 degree arch. Preserve the two mounting rails and the bearing saddle."""
from k14 import *

def arch(a):
    name='Cradle web window'
    points=[(123-z,y) for y,z in [(85.8,51),(121.5,51),(121.5,71.3),(MID,89.15),(85.8,71.3)]]
    a.call('sketch_begin',dict(name=name,plane=dict(type='origin_plane',plane='xy')))
    a.call('sketch_set_grid_snap',dict(enabled=False))
    for i,pt in enumerate(points):
        a.call('sketch_add_line_locked',{'from':dict(zip('xy',pt)),'to_hint':dict(zip('xy',points[(i+1)%len(points)]))})
    a.call('sketch_finish',{})
    sk=json.loads(a.call('cad_project_model',{})['value'])['sketches'][-1]
    assert [(e['position']['x'],e['position']['y']) for _,e in sk['snapshot']['entities'] if e['type']=='point'] in (points,points+points[:1])
    a.call('solid_extrude',dict(sketch_name=name,profile_indices=[0],operation='new_body',
          extent=dict(type='symmetric',distance=100),taper_angle_deg=0,flip=False,target_body_ids=[]))
    t=a.placed(a.added(),[0,0,123])
    a.move(t,[0,0,0],math.pi/2)
    return t

def mount(a,export,r):
    t=arch(a)
    frame=old(a,r,'frame')
    a.combine(frame,rotate(a.c,a,t),'cut')
    a.combine(frame,t,'cut')
    # Lower outside corners. Face rises 1:1 from X=21.5 at bed to X=41.5 at Z=74.
    for s in [-1,1]:
        f=a.box('Foot bevel '+str(s),[0 if s>0 else -50,79.65,-50],[50,48,50])
        a.move(f,[0,0,123])
        a.move(f,[s*21.5,0,-69],-s*math.pi/4)
        a.combine(frame,rotate(a.c,a,f),'cut')
        a.combine(frame,f,'cut')
    export('frame',frame,'assembly Z down')
    half=shifted(a.c,a,frame,[0,0,0])
    a.combine(half,a.box('Chassis center cut',[-55,0,45],[110,140,130]),'intersect')
    export('frame-coupon',half,'assembly Z down')

if __name__=='__main__':build('mount',mount)
