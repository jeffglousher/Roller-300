"""K4, axial retainer, using the installed native kernel and K3 datums."""
import sys
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'roller-kit'))
from verify_kit import *
from square import square
from common import find_base64
P=2.4
T=dict(standard='custom_trapezoidal',series='rounded',designation='Roller 12 x 2.4 round',
       nominal_diameter=12.,pitch=P,hand='right',representation='modeled',depth=None,
       threads_per_inch=None,rounded_profile=dict(radial_depth=.85,corner_radius=.24,
       radial_clearance=.25,axial_clearance=.25),**{'class':'custom'})

def faces(a,b):
    body,=[v for v in a.call('solid_scene',{})['bodies'] if v['id']==b]
    return body['faces']

def thread(a,b,female=False,top=145.1):
    if female:
        f,=[v for v in faces(a,b) if v['plane'] and abs(v['plane']['origin'][1]-top)<1e-4
            and v['plane']['normal'][1]>.999]
        p=f['plane']
        pos={k:sum((x-o)*y for x,o,y in zip([0,top,123],p['origin'],p[t]))for k,t in zip('xy','uv')}
        a.call('solid_hole',dict(body_id=b,face_id=f['id'],diameter=10.3,extent=dict(type='through_all'),
               position=pos,style='simple',flip=False,thread=T))
    else:
        f,=[v for v in faces(a,b) if v['cylinder'] and abs(v['cylinder']['radius']-6)<1e-4]
        a.call('solid_external_thread',dict(body_id=b,face_id=f['id'],thread=T,flip=False))
    a.bodies()
    return b


# Through the flat web outside the conical boss. All coordinates in installed mm.
R=37
H=145.1
def socket(a,name,y0,y1):
    return a.box(name,[R-4.7,y0,119.7],[9.4,y1-y0,6.6])
def lockholes(a,b,count,y0,y1):
    a.repeats(b,socket(a,'Index '+str(count),y0,y1),count)
def pin(a,compressed=False):
    # Extrude flat. Insertion gauge conservatively keeps full-width stems
    # but retracts both hooks to the tangent of the stems.
    q=4.4 if compressed else 5.4
    half=[(0,147.9),(11.8,147.9),(11.8,H),(4.4,H),
          (4.4,132.65),(q,131.9),(q,131.45),(3.2,129.25),
          (1.3,129.25),(1.3,143.2),(0,143.2)]
    pts=half+[(-x,y)for x,y in reversed(half[1:-1])]
    if compressed:
        pts=[(x,y)for x,y in pts if y not in (132.65,131.9)]
    # Shorten the inboard end of the pull tab on the side toward the axis.
    pts=[(R+max(-8,x),y)for x,y in pts]
    name='Key pressed' if compressed else 'Removable key'
    a.call('sketch_begin',dict(name=name,plane=dict(type='origin_plane',plane='xy')))
    a.call('sketch_set_grid_snap',dict(enabled=False))
    for p,v in zip(pts,pts[1:]+pts[:1]):
        a.call('sketch_add_line_locked',{'from':dict(zip('xy',p)),'to_hint':dict(zip('xy',v))})
    a.call('sketch_finish',{})
    a.call('solid_extrude',dict(sketch_name=name,profile_indices=[0],operation='new_body',
           extent=dict(type='symmetric',distance=6),taper_angle_deg=0,flip=False,target_body_ids=[]))
    return a.placed(a.added(),[0,0,123])

def build(fn):
    assert __debug__
    def run(a,export,r):
        r['inputs'].append(ref(D/'base4.py'))
        r['params']=T
        fn(a,export,r)
    author(D/sys.argv[1],run)

