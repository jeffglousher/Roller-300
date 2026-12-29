"""K13 supplemental controls for the received alternative and the longer PETG journal."""
from k13 import *
from retention13 import run
import retention13

def gauges(c,r):
    g=Group(c,r,'Alternate size and journal checks','frame frame-coupon keeper-in keeper-out receiver inner bearing1 bearing2')
    a=g.a
    # Actual nominal thickness of a 6007. The earlier radial OD challenge uses a longer tool.
    for label,lo,hi,cap in [('A',83,97,'keeper-in'),('B',110,124,'keeper-out')]:
        wrong=g.positive('6007 '+label,a.ring('Alternative '+label,62,35,lo,hi))
        for k in ('frame','frame-coupon',cap):g.check('wrong bearing '+label+' '+k,wrong,k,False,ctrl=True)
        g.check('right wrong bearing '+label,g.transform(wrong,flip=True),'frame',False,ctrl=True)
    # A solid reference cylinder across the old and new journal transition.
    core=g.positive('solid hub',a.ring('Through diameter',34.89,0,73,123.19))
    g.check('no internal void in journal',core,'receiver',op='cut')
    wide=g.positive('full wall',a.ring('Unbroken hub',40.99,0,72.901,80.599))
    g.check('full section after socket',wide,'receiver',op='cut')
    g.check('reject socket intrusion',g.transform(wide,y=-.3),'receiver',False,op='cut',ctrl=True)
    g.check('reject shoulder intrusion',g.transform(wide,y=.3),'receiver',False,op='cut',ctrl=True)
    old=g.positive('old spacer',a.ring('K12 spacer',39.6,35.3,103,114))
    g.check('K12 short by ten','inner',old,False,op='cut',ctrl=True)
    g.check('space at A',g.transform(old,y=-.1),'bearing1')
    g.check('K13 touches A after push',g.transform('inner',y=-.1),'bearing1',False,ctrl=True)

if __name__=='__main__':
    retention13.gauges=gauges
    assert ref(Path(__file__))==ref(D/'gauges13.py')
    run('gauges',['gauges'])
