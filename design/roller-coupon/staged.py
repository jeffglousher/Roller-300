"""Wheel withdrawal after removal of outer hardware. No pilot during this move."""
from inspect_m5 import *

def withdraw(c,r):
    # M4 wheel containment and sleeve engagement are checked separately on the same source.
    g=Group(c,r,'Axial exchange after releasing nut and washer',
        'frame frame-coupon keeper-in keeper-out M5 bearing1 bearing2 inner outer wheel-center axle receiver liner_contact')
    a=g.a
    # Head and shank stay behind. The thread is present for the entire 72 mm withdrawal.
    shank=g.positive('thread',a.ring('Long thread',6,0,78,147.6))
    g.check('thread contained',shank,'axle',op='cut')
    g.check('open center',shank,'wheel-center')
    shaft=g.positive('whole bore extent',a.ring('Bore check',6,0,78,221))
    g.check('uninterrupted tie passage',shaft,'wheel-center')
    ring=g.positive('installed hardware',a.ring('Retaining land',12,6.6,138,139.6))
    g.check('washer present',ring,'axle',False,ctrl=True)
    g.check('retained center cannot leave',g.transform('wheel-center',y=1),ring,False,ctrl=True)
    # Shift all non-square wheel material towards +Y. Annuli include all rotation angles.
    p=a.ring('Full path',35,0,78,228)
    for name,od,di,y in [('neck',41,0,124),('disk',104,0,130),('spokes',239,92,128.7),('rim',246,208,108.4)]:
        a.combine(p,a.ring(name,od,di,y,228))
    g.positive('union',p)
    for k in 'frame frame-coupon keeper-in keeper-out M5 bearing1 bearing2 inner outer'.split():
        g.check('axial '+k,p,k)
    g.check('far post',p,g.transform('M5',y=22))
    g.check('negative hand',g.transform(p,flip=True),'frame')
    g.check('backed out center contained',g.transform('wheel-center',y=72),p,op='cut')
    g.check('overtravel rejected',g.transform(p,y=-.1),'bearing2',False,ctrl=True)
    plug=g.positive('clocked plug',square(a,'Square passage',8,1,78,89.1))
    for k in ('receiver','liner_contact'):g.check('clocked '+k,plug,k)
    g.check('clocking error rejected',g.transform(plug,angle=4),'liner_contact',False,ctrl=True)
    # Confirm the actual center inside the narrow part of the travel union.
    b=a.ring('Leading cylinder',35,0,87,124)
    a.combine(b,a.ring('Shoulder',41,0,124,144))
    a.combine(b,plug)
    g.positive('plug to shoulder',b)
    g.check('whole center fits','wheel-center',b,op='cut')

if __name__=='__main__':probe(C/sys.argv[1],[withdraw])
