"""Test all four kit screw axes, vertical and horizontal paths and actual wheel clipping."""
from verify_kit import *
from rim import R,ANGLE

def trim(c,r):
    g=Group(c,r,'Trim loading with wheel off vehicle','wheel rim-ring trim tread_contact tread')
    a=g.a
    g.clear('wheel/tread_contact wheel/rim-ring rim-ring/tread_contact rim-ring/tread')
    g.check('keys squeeze','wheel','tread',False,ctrl=True)
    for angle in (-.1,.1):g.check('reversal '+str(angle),g.transform('wheel',angle),'tread_contact',False,ctrl=True)
    sweep=a.ring('Travel',246,242,110.05,181)
    a.repeats(sweep,a.box('Keys',[120.2,110.05,119.8],[1.1,70.95,6.4],math.pi/6),mode='join')
    g.positive('travel',sweep)
    g.check('contains tire','tread_contact',sweep,op='cut')
    g.check('slide',sweep,'wheel')
    n=a.nut('Access AF7',7,R,123,85,132.9)
    a.move(n,[0,0,0],ANGLE)
    g.positive('nut entry',n)
    driver=a.ring('Body',4,0,124,210,(R,123))
    a.combine(driver,a.ring('Head path',7,0,144,211,(R,123)))
    a.move(driver,[0,0,0],ANGLE)
    g.positive('screw entry',driver)
    g.check('reject head through floor',g.transform(driver,y=-.1),'rim-ring',False,ctrl=True)
    g.check('reject nut through shoulder',g.transform(n,y=.1),'wheel',False,ctrl=True)
    for i in range(4):
        for k,v in [('nut',n),('top',driver),('trim','trim')]:
            b=g.transform(v,90*i)
            for p in ('wheel','rim-ring','tread_contact'):g.check(str(i)+' '+k+' '+p,b,p)
    # Entire inboard service side must be free, including any spoke protrusion.
    g.check('nut depth available',g.transform('trim',y=-.05),'wheel')

def core(c,r):
    g=Group(c,r,'Unchanged power interfaces and service','wheel wheel-center axle receiver liner_contact bearing1 bearing2 inner outer')
    a=g.a
    crop=g.check('center section','wheel',a.ring('Cut',41,0,77,145),False,ctrl=True)
    g.check('exact center','wheel-center',crop,op='cut')
    g.check('complete center',crop,'wheel-center',op='cut')
    g.clear('wheel/axle wheel/receiver wheel/liner_contact wheel/bearing1 wheel/bearing2 wheel/inner wheel/outer')
    for k in ('wheel','wheel-center'):
        for label,d,y in [('driver',18,139.6),('washer',12,138),('tie',6,73)]:
            tool=g.positive(k+label,a.ring(k+label,d,0,y,225))
            g.check(k+' entry '+label,tool,k)
        g.check('seat '+k,a.ring('Contact '+k,11.95,8.3,137.4,137.99),k,op='cut')
    for sign in (-.1,.1):g.check('output reversal '+str(sign),g.transform('wheel-center',sign),'liner_contact',False,ctrl=True)
    g.check('no bottom at .30',g.transform('receiver',y=.3),'wheel-center')
    g.check('bottom if 1.10',g.transform('receiver',y=1.1),'wheel-center',False,ctrl=True)
    p=a.ring('Center motion',41,0,78,140.30)
    a.combine(p,a.box('Vertical',[-20.5,78,123],[41,62.30,151]))
    g.positive('complete vertical motion',p)
    g.check('drop bound','wheel-center',p,op='cut')
    for k in ['frame','frame-coupon']:
        v=r['files'][k]
        g.ids[k]=g.q.import_step(k,read(v),v)
        g.positive(k,k)
        g.check('drop '+k,p,k)
    g.check('drop mirror',g.transform(p,flip=True),'frame')

def service(c,r):
    g=Group(c,r,'Axial pull and rotation both hands','wheel wheel-center trim rim-ring tread_contact frame frame-coupon keeper-in keeper-out strap saddle servo-keeper bearing1 bearing2 inner outer')
    a=g.a
    cover=a.ring('Journal',35,0,78,228)
    for name,d,di,y in [('neck',41,0,124),('hub',104,0,130),('spokes',239,92,128.7),('outer',246,208,108.4)]:
        a.combine(cover,a.ring(name,d,di,y,228))
    g.positive('all axial positions',cover)
    for k in ('wheel','wheel-center','trim','rim-ring','tread_contact'):
        g.check('encloses '+k,k,cover,op='cut')
    for k in ('frame','frame-coupon','keeper-in','keeper-out','servo-keeper','bearing1','bearing2','inner','outer'):
        g.check('travel '+k,cover,k)
    for k,(x,y,*_)in stations.items():
        for i,(xi,yi) in enumerate(locations(k)):
            g.check(k+str(i),cover,g.transform(k,x=xi-x,y=yi-y))
    g.check('mirror',g.transform(cover,flip=True),'frame')
    g.check('overrun',g.transform(cover,y=-.10),'bearing2',False,ctrl=True)

if __name__=='__main__':probe(K/sys.argv[1],[globals()[k]for k in sys.argv[2:]],('relief','rim'))
