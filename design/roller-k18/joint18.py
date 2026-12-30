"""Sliding start in an open rebate. Vertical register with the existing lips intact."""
from scout import *

Y=104.0
H=16
TRAVEL=4
RISE=12
GAP=.15
DEPTH=.40
def keys(a,export,r):
    def part(k):
        v=BASE['files'][k]
        read(v)
        r['inputs'].append(v)
        return a.import_ref('Parent '+k,ROOT/v['path'])
    frame=part('frame')
    lid=part('cap')
    r['inputs'] += [ref(K17/'final/views.json'),ref(D/'scout.py')]
    for side in (-1,1):
        x=side*34.5
        # The 1 mm lead breaks the two long outside edges of the integral rib.
        section=[(x-3.5,0),(x+3.5,0),(x+3.5,H-1),(x+2.5,H),(x-2.5,H),(x-3.5,H-1)]
        rib=prism(a,'Slide rail '+str(side),section,Y-6,Y+6)
        a.combine(frame,rotate(a.c,a,rib))
        a.combine(frame,rib)
        # Both Y ends set yaw. Only the datum rail locates X.
        gx=GAP if side==1 else .50
        origin=x-3.5-gx
        w=7+2*gx
        # Start from the wheel side. Reach the deep pocket before dropping.
        tool=a.box('Final socket '+str(side),[origin,Y-6-GAP,122],[w,12+2*GAP,H+DEPTH+1])
        a.combine(tool,a.box('Entry channel '+str(side),[origin,Y-6-GAP-TRAVEL-.5,122],
                                   [w,TRAVEL+1.5,H+DEPTH-RISE+1]))
        a.combine(lid,tool,'cut')
    export('lid',lid,'assembly Z up')
    export('frame',frame,'assembly Z down')
    half=shifted(a.c,a,frame,[0,0,0])
    a.combine(half,a.box('Trial center cut',[-55,0,45],[110,140,130]),'intersect')
    export('frame-coupon',half,'assembly Z down')

def stock():return load(D/'joint/build.json')['parts']
def selected():
    return BASE['files']|{('cap' if k=='lid' else k):v['step'] for k,v in stock().items()}
if __name__=='__main__':
    assert __debug__ and runtime_receipt()==BASE['runtime'] and sys.argv[1:]==['joint']
    author(D/'joint',keys)
