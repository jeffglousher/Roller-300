"""K20 low locating pads on the Roller frame. Coordinates and lengths in mm."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'roller-k19'))
from lid19 import *
K19=D
D=Path(__file__).resolve().parent
BASE=load(K19/'final/views.json')
H=3.2
BEVEL=1.0
ROOF_GAP=.4
CLEAR=.15
Y=104.
def source(a,r,item,name):
    read(item)
    r['inputs'].append(item)
    return a.import_ref(name,ROOT/item['path'])

def make(a,export,r):
    r['inputs'] += [ref(K19/'final/views.json'),ref(K19/'lid19.py'),ref(K17/'lid17.py'),
                    ref(K17/'web17.py'),ref(K16/'flat16.py'),ref(K17/'final/views.json')]
    frame=source(a,r,load(K17/'final/views.json')['files']['frame'],'Unkeyed production frame')
    b=symmetric(a,'Continuous bearing roof',[(38,80.6),(41.5,84.1),(41.5,124),(38,127.5)],123,TOP)
    a.bore(b,'Retain outer rings',50.4,79,129)
    a.bore(b,'Both 6907 seats',55.2,83,124.3)
    a.combine(b,a.box('Tie between bearings',[-21,95,144],[42,17,TOP-144]))
    stem=symmetric(a,'Coupling shield',[(21,25),(13,33),(13,68.6),(26,81.6)],144,TOP)
    a.combine(b,stem)
    pad=symmetric(a,'Servo clamp',[(20,12),(23,15),(23,23),(20,26)],133.5,TOP)
    a.combine(b,pad)
    holes(a,b)
    for side in (-1,1):
        x=side*34.5
        tab=a.box('Low datum '+str(side),[x-3.5,Y-6,123],[7,12,H])
        ids=edges(a,tab,lambda x,y,z:abs(z-H)<1e-4)
        assert len(ids)==4
        a.call('solid_chamfer',dict(body_id=tab,edge_ids=ids,distance=BEVEL,tangent_chain=False))
        a.combine(frame,rotate(a.c,a,tab))
        a.combine(frame,tab)
        gx=CLEAR if side==1 else .50
        tool=a.box('Seat '+str(side),[x-3.5-gx,Y-6-CLEAR,122],[7+2*gx,12+2*CLEAR,H+ROOF_GAP+1])
        a.combine(b,tool,'cut')
    export('lid',b,'assembly Z up')
    export('frame',frame,'assembly Z down')
    half=shifted(a.c,a,frame,[0,0,0])
    a.combine(half,a.box('Trial center cut',[-55,0,45],[110,140,130]),'intersect')
    export('frame-coupon',half,'assembly Z down')

def trial(a,export,r):
    # One complete datum and screw station with actual side entry, floor and washer recess.
    for name,k,z,h,pose in [('test-base','frame-coupon',109,20,'assembly Z down'),
                            ('test-lid','cap',122,32,'assembly Z up')]:
        b=source(a,r,selected()[k],name)
        a.combine(b,a.box('Local clip '+name,[28.2,80,z],[14,33,h]),'intersect')
        export(name,b,pose)
    b=source(a,r,selected()['receiver'],'Actual hub at bearing A')
    a.combine(b,a.box('Journal cut',[-21,83,102],[42,10,42]),'intersect')
    export('journal',b,'inboard down')

def stock():return load(D/'joint/build.json')['parts']
def selected():
    return BASE['files']|{('cap' if k=='lid' else k):v['step'] for k,v in stock().items()}
if __name__=='__main__':
    assert __debug__ and runtime_receipt()==BASE['runtime']
    for key in sys.argv[1:]:
        sys.argv[1]=key
        author(D/key,{'joint':make,'trial':trial}[key])
