"""Flat one-piece R clip. A broad solid blade takes rotation, the outside limb retains the blade."""
from base5 import *

def outline():
    # X,Z relative to the wheel axis. Polygonal bends at 10-degree intervals.
    # The inside follows the nut over centre. A flared lip cams over the crown.
    def arc(radius,angles):
        return [(round(radius*math.cos(math.radians(t)),5),
                 round(radius*math.sin(math.radians(t)),5)) for t in angles]
    return ([(-17,-1.4),(-16,-2.4),(15.4,-2.4),(16.8,-3.8),(20,-3.8),
             (21,-2.8),(21,3.6),(17.1,6.23)]
            +arc(18.2,range(25,116,10))
            +[(-9.8,18.2),(-11.4,15.8),(-7.6,13.7),(-6.2,14.2)]
            +arc(15.4,range(105,14,-10))
            +[(15.13,3.4),(15.16,2.95),(15.1,2.4),(-16,2.4),(-17,1.4)])

def make(a,export,r):
    name='Cross pin and cam'
    pts=outline()
    r['outline_xz']=pts
    a.call('sketch_begin',dict(name=name,plane=dict(type='origin_plane',plane='xz')))
    a.call('sketch_set_grid_snap',dict(enabled=False))
    for p,v in zip(pts,pts[1:]+pts[:1]):
        a.call('sketch_add_line_locked',{'from':dict(zip('xy',p)),'to_hint':dict(zip('xy',v))})
    a.call('sketch_finish',{})
    sk=json.loads(a.call('cad_project_model',{})['value'])['sketches'][-1]
    actual=[(e['position']['x'],e['position']['y'])for _,e in sk['snapshot']['entities']if e['type']=='point']
    assert actual in (pts,pts+pts[:1])
    a.call('solid_extrude',dict(sketch_name=name,profile_indices=[0],operation='new_body',
           extent=dict(type='symmetric',distance=TH),taper_angle_deg=0,flip=False,target_body_ids=[]))
    b=a.placed(a.added(),[0,Y,123])
    export('key',b)
if __name__=='__main__':build(make)
