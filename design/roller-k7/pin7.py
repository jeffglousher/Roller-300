"""Flat symmetric PETG pin with a return radius at the slit and parallel catch lands."""
from base7 import *
GRIP+=PINSHIFT
LATCH+=PINSHIFT
TIP+=PINSHIFT

def half():
    # Local X points to the head. The far end of each land has a lead-in.
    return [(24.,3.9),(23.1,4.8),(GRIP,4.8),(GRIP,HALF),
            (-LATCH,HALF),(-LATCH,3.20),(-LATCH-.35,BARB),(-LATCH-LAND,BARB),
            (-TIP,2.55),(-TIP,1.25),(-LATCH-LAND,1.25),(-LATCH,GAP),
            (-5.,GAP),(-4.65558,.83149),(-4.36360,.63640),(-4.16851,.34442)]

def outline():
    return half()+[(-4.1,0.)]+[(x,-z) for x,z in reversed(half())]

def make(a,export,r):
    name='Split nose push pin'
    pts=outline()
    r['outline_xz']=pts
    a.call('sketch_begin',dict(name=name,plane=dict(type='origin_plane',plane='xz')))
    a.call('sketch_set_grid_snap',dict(enabled=False))
    for p,v in zip(pts,pts[1:]+pts[:1]):
        a.call('sketch_add_line_locked',{'from':dict(zip('xy',p)),'to_hint':dict(zip('xy',v))})
    a.call('sketch_finish',{})
    sk=json.loads(a.call('cad_project_model',{})['value'])['sketches'][-1]
    actual=[(e['position']['x'],e['position']['y'])for _,e in sk['snapshot']['entities']if e['type']=='point']
    assert actual in (pts,pts+pts[:1]),actual
    a.call('solid_extrude',dict(sketch_name=name,profile_indices=[0],operation='new_body',
           extent=dict(type='symmetric',distance=TH),taper_angle_deg=0,flip=False,target_body_ids=[]))
    b=a.placed(a.added(),[0,Y,123])
    export('key',b)
if __name__=='__main__':build7(make)
