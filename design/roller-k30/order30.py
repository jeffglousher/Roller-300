"""Verify an allowed installation order plus actual blocked motion controls."""
from fit15 import Proof


def order(c,r):
    g=Proof(c,r,'Lid straight down after stack, centered only','bare cap frame wheel-center')
    a=g.a
    lifted=g.transform('bare')
    a.move(lifted,[0,0,14])
    for name,p in [('left','bare'),('right',g.transform('bare',flip=True))]:
        top='cap'if name=='left'else g.transform('cap',flip=True)
        test=lifted if name=='left'else g.transform(lifted,flip=True)
        g.check(name+' actual wheel up 14 hits seated lid',test,top,False,ctrl=True)
        g.check(name+' wheel seated',p,top)
    # At fixed Y, any height of the lid from above stays inside this
    # slab. Its original socket clearance is established in the K30 closure test.
    extra=g.check('new wheel volume','bare','wheel-center',False,op='cut',ctrl=True)
    cap=a.box('Lid all heights',[-42,0.3,119.7],[84,127.3,255])
    g.positive('lid bound',cap)
    g.check('lid contained','cap',cap,op='cut')
    g.check('lid avoids new volume',extra,cap)
    g.check('opposite lid avoids new volume',g.transform(extra,flip=True),g.transform(cap,flip=True))
    wrong=g.transform(cap,y=4)
    g.check('offset invalidates slab separation',wrong,extra,False,ctrl=True)
    g.preserved()
