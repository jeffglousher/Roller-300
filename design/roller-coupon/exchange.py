"""The pilot is exchanged with the hub while the M6 washer and nut are OFF."""
from inspect_m5 import *

def pilot(c,r):
    g=Group(c,r,'Temporary guide, before final hardware','axle receiver frame-coupon keeper-in keeper-out bearing1 inner outer bearing2')
    a=g.a
    # M6 captive head stays in the receiver. Separate the outboard washer
    # and nut envelope by an annulus at the recorded washer seat.
    ring=g.positive('retention region',a.ring('Washers and lock',14,6,138,146))
    shaft=g.check('bolt alone','axle',ring,False,op='cut',ctrl=True)
    hardware=g.check('washer and nut','axle',ring,False,ctrl=True)
    shank=g.positive('long shank',a.ring('Thread envelope',6,0,89,147.6))
    g.check('continuous thread inside bolt',shank,shaft,op='cut')
    guide=g.positive('removable guide',a.ring('Guide OD 34.8 ID 6.6',34.8,6.6,89,225))
    for k in ('frame-coupon','keeper-in','keeper-out','receiver','bearing1','inner','outer','bearing2'):
        g.check('pilot vs '+k,guide,k)
    g.check('pilot vs bare tie',guide,shaft)
    g.check('locked rejects',guide,'axle',False,ctrl=True)
    g.check('loose hardware blocks',guide,hardware,False,ctrl=True)
    g.check('oversize pilot rejected',a.ring('Oversize',35.4,6.6,89,225),'bearing2',False,ctrl=True)
    # The receiver has a 35.4 counterbore from Y87, so Y89 is not a stop.
    g.check('counterbore at 0.10',g.transform(guide,y=-.1),'receiver')
    g.check('counterbore at 1.90',g.transform(guide,y=-1.9),'receiver')
    g.check('inward overtravel rejected',g.transform(guide,y=-2.1),'receiver',False,ctrl=True)
    g.check('centered guide under-size bore rejected',a.ring('Tight',34.8,5.9,89,225),shaft,False,ctrl=True)

def drop(c,r):
    g=Group(c,r,'Whole wheel-free drop','frame frame-coupon wheel-center')
    a=g.a
    p=a.ring('Maximum center OD',41,0,78,143.7)
    a.combine(p,a.box('Complete center sweep',[-20.5,78,123],[41,65.7,151]))
    g.positive('center path',p)
    g.check('center contained','wheel-center',p,op='cut')
    for k in ('frame','frame-coupon'):g.check('center lowered '+k,p,k)
    g.check('opposite center lowered',g.transform(p,flip=True),'frame')
    g.check('reject oversized shoulder',a.ring('Test obstruction',56,0,124,130),'frame',False,ctrl=True)

if __name__=='__main__':probe(C/sys.argv[1],[pilot,drop])
