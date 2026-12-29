"""K7 integral receiver and journal. Millimetres in the installed left drive."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'roller-k6'))
from base6 import *
K6=D
D=Path(__file__).resolve().parent
P=3.2
T=dict(standard='custom_trapezoidal',series='rounded',designation='Roller 24 x 3.2 round',
       nominal_diameter=24.,pitch=P,hand='right',representation='modeled',depth=None,
       threads_per_inch=None,rounded_profile=dict(radial_depth=1.15,corner_radius=.32,
       radial_clearance=.30,axial_clearance=.30),**{'class':'custom'})
PHASE=-14.
OD=40.
CROP=50
PINSHIFT=5.
STROKE=50
TAP=140.1+P/6
def spec():
    return dict(thread=T,phase=PHASE,OD=OD,stroke=STROKE,crop=CROP,square=25,
                journal=35,port=[5.6,3.8],male=[130.5,140.1],nut=[130.85,147.9])

def build7(fn):
    assert __debug__
    def run(a,export,r):
        r['inputs']+=[ref(D/'base7.py'),ref(K6/'review/views.json')]
        assert runtime_receipt()==load(K6/'review/views.json')['runtime']
        r['params']=spec()
        fn(a,export,r)
    author(D/sys.argv[1],run)

def cross(a,b,k):
    a.combine(b,a.box(k+' through port',[-23,Y-1.9,123-W/2],[46,3.8,W]),'cut')

def male(a):
    b=a.ring('Full width thread',24,0,130.5,140.1)
    f,=[v for v in faces(a,b) if v['cylinder'] and abs(v['cylinder']['radius']-12)<1e-4]
    a.call('solid_external_thread',dict(body_id=b,face_id=f['id'],thread=T,flip=False))
    a.bodies()
    a.combine(b,a.ring('Post',21,0,139.4,END))
    cross(a,b,'Hub')
    return b

def female(a,clock):
    n=a.ring('Nut barrel',32,0,130.85,TAP)
    a.move(n,[0,0,0],math.radians(-150))
    f,=[v for v in faces(a,n) if v['plane'] and abs(v['plane']['origin'][1]-TAP)<1e-4
        and v['plane']['normal'][1]>.999]
    p=f['plane']
    pos={k:sum((x-o)*y for x,o,y in zip([0,TAP,123],p['origin'],p[t]))for k,t in zip('xy','uv')}
    a.call('solid_hole',dict(body_id=n,face_id=f['id'],diameter=21.7,extent=dict(type='through_all'),
           position=pos,style='simple',flip=False,thread=T))
    a.bodies()
    a.move(n,[0,0,0],math.radians(150+clock))
    a.combine(n,a.ring('Wide hand flange',OD,22.6,140.3,END))
    a.combine(n,turn(a,'Thread runout',[(0,138.85),(10.75,138.85),(12.4,140.5),(12.4,149),(0,149)]),'cut')
    cross(a,n,'Nut')
    return n

def previous(k):
    v=selected6()[k]
    read(v)
    return v

def parts7():
    return {k:v for src in ('core','drive','hub','pin','sample') for k,v in load(D/src/'build.json')['parts'].items()}

def selected7():
    files=selected6()
    files.update({k:v['step'] for k,v in parts7().items() if k not in ('stub','seat')})
    return files
