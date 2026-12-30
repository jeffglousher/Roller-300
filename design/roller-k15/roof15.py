"""K15 single bearing cover, upright on two full length flanges."""
from k15 import *
START=80.6

def prism(a,name,profile,y0,y1):
    a.call('sketch_begin',dict(name=name,plane=dict(type='origin_plane',plane='xy')))
    a.call('sketch_set_grid_snap',dict(enabled=False))
    for i,p in enumerate(profile):
        a.call('sketch_add_line_locked',{'from':dict(zip('xy',p)),'to_hint':dict(zip('xy',profile[(i+1)%len(profile)]))})
    a.call('sketch_finish',{})
    sk=json.loads(a.call('cad_project_model',{})['value'])['sketches'][-1]
    pts=[(e['position']['x'],e['position']['y']) for _,e in sk['snapshot']['entities']if e['type']=='point']
    assert pts==profile or pts==profile+profile[:1],pts
    a.call('solid_extrude',dict(sketch_name=name,profile_indices=[0],operation='new_body',
          extent=dict(type='symmetric',distance=y1-y0),taper_angle_deg=0,flip=False,target_body_ids=[]))
    b=a.added()
    limits=next(v for v in a.bodies()if v['id']==b)
    assert abs(limits['bbox_max'][2]-limits['bbox_min'][2]-(y1-y0))<.0001,limits
    a.call('solid_move_copy',dict(body_ids=[b],copy=False,translation=dict(x=0,y=(y0+y1)/2,z=123),
            rotation=[math.sqrt(.5),0,0,math.sqrt(.5)],pivot=dict(x=0,y=0,z=0)))
    return b

def cap(a,export,r):
    r['inputs'].append(ref(D/'k15.py'))
    p=[(41.5,0),(41.5,9.8),(29.6,9.8),(29.6,17.4),(3.5,43.5)]
    b=prism(a,'Bearing cover',p+[(-x,t)for x,t in reversed(p)],START,HIGH)
    for name,d,lo,hi in [('Lips',50.4,79,129),('Rings',55.2,83,124.30)]:
        # The triangle is tangent at 45 degrees. Stop at a 4 mm closing span.
        t=d/math.sqrt(2)
        tool=prism(a,name,[(-t/2,t/2),(-2,t-2),(2,t-2),(t/2,t/2)],lo,hi)
        a.combine(tool,a.ring(name+' round',d,0,lo,hi))
        a.combine(b,tool,'cut')
    for x,y in BOLTS:a.zhole(b,'M4 '+str((x,y)),4.5,x,y,122,134)
    export('cap',b,'assembly Z down')

if __name__=='__main__':
    assert runtime_receipt()==BASE['runtime'] and sys.argv[1]=='roof'
    author(D/'roof',cap)
