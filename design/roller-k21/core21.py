"""K21 production frame study. World mm, Z up. Preserve K20 motor and bearing datums."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'roller-k20'))
from assembly20 import *
K20=D
D=Path(__file__).resolve().parent
BASE=load(K20/'final/views.json')
POINTS=[(x,y) for y in (-49,49) for x in (-11,11)]
POSE='assembly Z down'
# Tightened stack. M4x20 under-head to tip, 0.8 washer, 4.0 nut land.
SEAT=71
NUT=86
def cylinder_z(a,name,diameter,low,high,x,y):
    a.call('sketch_begin',dict(name=name,plane=dict(type='origin_plane',plane='xy')))
    a.call('sketch_set_grid_snap',dict(enabled=False))
    a.call('sketch_add_circle_locked',dict(mode='center_diameter',anchor=dict(x=x,y=y),
           edge_hint=dict(x=x+diameter/2,y=y),diameter_mm=diameter))
    a.call('sketch_finish',{})
    s=json.loads(a.call('cad_project_model',{})['value'])['sketches'][-1]
    e=s['snapshot']['entities'][0][1]
    assert s['name']==name and e['center']==dict(x=x,y=y) and abs(e['radius']-diameter/2)<1e-6,(name,e)
    a.call('solid_extrude',dict(sketch_name=name,profile_indices=[0],operation='new_body',
           extent=dict(type='symmetric',distance=high-low),taper_angle_deg=0,flip=False,target_body_ids=[]))
    b=a.added()
    a.move(b,[0,0,(low+high)/2])
    return b
def zhole(a,b,name,d,x,y,lo,hi):
    a.combine(b,cylinder_z(a,name,d,lo,hi,x,y),'cut')
def make(a,export,r):
    r['inputs']+=[ref(K20/'final/views.json'),ref(K20/'joint20.py')]
    b=source(a,r,BASE['files']['frame'],'Matched K20 frame')
    a.combine(b,a.box('Flat bed',[-55,-135,40],[110,270,42]),'cut')
    # Close the bottom of the original upward lead exit against the sliding pack.
    a.combine(b,a.box('Cable shelf',[-13,-6,82],[26,12,4]))
    for x,y in POINTS:
        k='Tie '+str((x,y))
        zhole(a,b,k+' bore',4.5,x,y,81,90.6)
        pocket=nut(a,k+' stop',x,y,NUT+3.8,7.4,3.8)
        a.combine(pocket,a.box(k+' load',[x if x>0 else x-12,y-3.7,NUT],[12,7.4,3.8]))
        a.combine(b,pocket,'cut')
    export('frame',b,POSE)
    half=shifted(a.c,a,b,[0,0,0])
    a.combine(half,a.box('Center plane',[-55,0,45],[110,140,130]),'intersect')
    export('frame-coupon',half,POSE)
if __name__=='__main__':
    assert __debug__ and runtime_receipt()==BASE['runtime']
    author(D/'core',make)
