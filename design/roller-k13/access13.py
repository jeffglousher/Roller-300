"""K13 side nuts, tools, and serviced wheel envelopes. Uses the installed CAD helper."""
from k13 import *
from retention13 import run as execute
import retention13
def access(c,r):
    g=Group(c,r,'Cap installation, side nuts and tool access',
            'frame frame-coupon saddle keeper-in keeper-out bearing1 bearing2')
    a=g.a
    x,y=BOLTS[0]
    slot=nut(a,'Nominal hex',x,y,118.4)
    a.combine(slot,a.box('Level side approach',[x,y-3.5,115.2],[60,7,3.2]))
    g.positive('nut stroke',slot)
    g.check('too deep',g.transform(slot,x=-.55),'frame',False,ctrl=True)
    g.check('miss flats',g.transform(slot,y=.45),'frame',False,ctrl=True)
    tool=cylinder_z(a,'Shank sweep',4,113.6,200,x,y)
    a.combine(tool,cylinder_z(a,'Washer head and bit',9,132.8,210,x,y))
    g.positive('driver and shank path',tool)
    g.check('miss cap',g.transform(tool,x=.5),'keeper-in',False,ctrl=True)
    g.check('miss base',g.transform(tool,x=.5),'frame-coupon',False,ctrl=True)
    for i,(xi,yi) in enumerate(BOLTS):
        entry=g.transform(slot,y=yi-y)
        if xi<0:
            c.call('solid_move_copy',dict(body_ids=[entry],copy=False,translation=dict(x=0,y=0,z=0),
                rotation=[0,0,1,0],pivot=dict(x=0,y=yi,z=0)))
        above=g.transform(tool,x=xi-x,y=yi-y)
        cap,race=('keeper-in','bearing1') if i<2 else ('keeper-out','bearing2')
        for key,v in [('top',above),('nut',entry)]:
            label=f'{i} {key} '
            for k in ('frame','frame-coupon',cap,race):g.check(label+k,v,k)
            g.check(label+'opposite',g.transform(v,flip=True),'frame')
    # With the two keepers seated, the closest lip is 25.2 from the axis.
    # The continuous lower half of a self-contained cap is completely open.
    stock=g.positive('outer ring clearance',a.ring('OD through seats',55,0,83,124.30))
    for i,k in enumerate(('keeper-in','keeper-out')):
        g.check('clear seated '+k,stock,k)
        raised=g.transform(k)
        a.move(raised,[0,0,2])
        g.check('lift off '+k,stock,raised)
        lowered=g.transform(k)
        a.move(lowered,[0,0,-.3])
        g.check('reject tight '+k,stock,lowered,False,ctrl=True)

def rim(c,r):
    g=Group(c,r,'Swept wheel and cap removal corridors',
        'wheel wheel-center trim liner_contact nut key rim-ring tread_contact frame frame-coupon keeper-in keeper-out saddle')
    a=g.a
    # Using the original full-wheel cover, with no journal filler below Y124.
    cover=a.ring('Center and lock',41,0,124,228)
    for name,d,di,y in [('hub',104,0,129),('spokes',239,92,128.7),('rim',246,208,108.4)]:
        a.combine(cover,a.ring(name,d,di,y,228))
    g.positive('full pull',cover)
    for k in ('wheel','wheel-center','trim','liner_contact','nut','key','rim-ring','tread_contact'):
        g.check('contains '+k,k,cover,op='cut')
    for k in ('frame','frame-coupon','keeper-in','keeper-out'):
        g.check('withdraw '+k,cover,k)
    g.check('mirrored pull',g.transform(cover,flip=True),'frame')
    for i,(x,y) in enumerate(BOLTS):g.check('bolt '+str(i),cover,g.transform('saddle',x=x-X,y=y-FIRST))
    # Assembly and removal of the caps happens with the small center, not the rim.
    for k,lo,hi in [('keeper-in',LOW,95.5),('keeper-out',111.8,HIGH)]:
        # Filled upper bounding prism, excluding rotating clearance common to the two ends.
        t=a.box('Vertical '+k,[-41.5,lo,123],[83,hi-lo,154])
        a.bore(t,'Free aperture '+k,50.4,lo-1,hi+1)
        a.bore(t,'Bearing bore '+k,55.2,83,124.3)
        g.positive('vertical '+k,t)
        g.check('sweep covers '+k,k,t,op='cut')
        for v in ('frame-coupon','wheel-center'):
            g.check('cap lift '+k+' '+v,t,v)
        g.check('including reverse '+k,g.transform(t,flip=True),'frame')
        for radius,start,end in [(55,83,124.3),(41,57.5,83),(50,124.3,140.3)]:
            g.check('corridor '+k+str(radius),t,a.ring(k+str(radius),radius,0,start,end))
    g.check('reject rim past seat',g.transform(cover,y=-2.0),'keeper-out',False,ctrl=True)

if __name__=='__main__':
    retention13.access=access
    retention13.rim=rim
    execute('access',['access','rim'])
