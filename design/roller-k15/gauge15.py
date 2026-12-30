"""Gauge the loss of crown contact and test both orientations against actual geometry."""
from fit15 import *
from paths_retry import surrounding

def crown(c,r):
    g=Proof(c,r,'Round shoulder to tangent roof','cap frame-coupon bearing1 bearing2')
    a=g.a
    for label,lo,hi in [('A',83.01,93.01),('B',114.01,124.01)]:
        d=a.ring(label,55,35,lo,hi)
        g.positive(label,d)
        for delta in [.13,.16]:
            moved=g.transform(d)
            a.move(moved,[0,0,delta])
            g.check(label+' lift '+str(delta),moved,'cap',delta<.14,ctrl=delta>.14)
            g.check(label+' base '+str(delta),moved,'frame-coupon')
        for x in [.09,.12]:
            g.check(label+' lateral '+str(x),g.transform(d,x=x),'cap',x<.10,ctrl=x>.10)
    tray=next(raw for k,raw in surrounding()if k=='tray')
    t=import_part(g.q,'tray',tray)
    r['surroundings']={'tray':sha(tray)}
    g.positive('tray',t)
    other=g.transform('cap')
    flip_cap(c,other,False)
    g.check('correct cover',t,'cap')
    g.check('reversed at same four holes',t,other)
    # A flat top hit the tray. A pitched top recedes before the tray starts at Z150.
    # Add independent evidence of the X limit and controls in both directions.
    shield=g.positive('tray side',a.box('Tray corner',[-60,79,150],[34,2,22]))
    for label,b in [('correct',g.pick('cap')),('reversed',other)]:
        g.check(label+' corner',shield,b)
        g.check(label+' shifted corner',g.transform(shield,x=7,y=1),b,False,ctrl=True)
        for k in ('bearing1','bearing2'):g.check(label+' '+k,b,k)
    g.check('tray control',t,g.transform(other,x=-7),False,ctrl=True)
    g.check('reversed wrong direction',g.transform(other,y=.4),'bearing1',False,ctrl=True)
    g.preserved()

if __name__=='__main__':run('lift',['crown'],globals(),Path(__file__))
