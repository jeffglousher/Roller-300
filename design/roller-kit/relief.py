"""K2. Preserve M5 motor width below the new M4 nut bosses."""
from kit import *

def revise(a,export,r):
    v=load(K/'mounts/build.json')['parts']['frame']['step']
    read(v)
    r['inputs']+=[ref(K/'mounts/build.json'),ref(K/'fit.json'),v]
    b=a.import_ref('K1 frame',ROOT/v['path'])
    for x in (1,-1):
        # Cut outboard of x=19.7 to Z105. Top of the half-space climbs
        # 1:1 away from the case until it reaches x=23 at Z108.3.
        t=a.box('Side relief '+str(x),[19.7 if x>0 else -33,-43,53],[13.3,86,65])
        edge=a.box('Slope tool '+str(x),[-80,-44,-5],[160,88,110])
        a.c.call('solid_move_copy',dict(body_ids=[edge],copy=False,translation=dict(x=0,y=0,z=0),
                   rotation=[0,-x*math.sin(math.pi/8),0,math.cos(math.pi/8)],pivot=dict(x=x*19.7,y=0,z=105)))
        a.combine(t,edge,'intersect')
        a.combine(b,t,'cut')
    export('frame',b,'assembly Z down')
    one=shifted(a.c,a,b,[0,0,0])
    a.combine(one,a.box('Motor end',[-50,0,45],[100,140,130]),'intersect')
    export('frame-coupon',one,'assembly Z down')

if __name__=='__main__':author(K/sys.argv[1],revise)
