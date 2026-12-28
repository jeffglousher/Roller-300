"""M5 interference checks. Test with top covers off for service."""
from inspect_m5 import *

def wheel(c,r):
    g=Group(c,r,'Continuous axial pull and rotation','frame frame-coupon wheel-center wheel tread_contact rim-ring trim keeper-in keeper-out M5 bearing1 bearing2 inner outer receiver liner_contact axle')
    a=g.a
    # Union of coaxial swept bounds. Extend 72 mm for withdrawal, and beyond
    # to clear the free tip of the M6. Tread included. Conservative inboard rim.
    cover=a.ring('Journal envelope',35,0,78,228)
    for name,od,di,y in [('neck',41,0,124),('disk',104,0,130),('spokes',239,92,128.7),('rim',246,208,108.4)]:
        a.combine(cover,a.ring(name,od,di,y,228))
    g.positive('full swept cover',cover)
    for k in 'wheel wheel-center tread_contact rim-ring trim'.split():g.check('encloses '+k,k,cover,op='cut')
    for k in 'frame frame-coupon keeper-in keeper-out M5 bearing1 bearing2 inner outer'.split():
        g.check('axial travel '+k,cover,k)
    g.check('axial travel far bolt',cover,g.transform('M5',y=22))
    g.check('axial other side',g.transform(cover,flip=True),'frame')
    g.check('shoulder intrusion',g.transform(cover,y=-.1),'bearing2',False,ctrl=True)
    for k in ('receiver','liner_contact','axle'):g.check('center seated '+k,'wheel-center',k)
    for sign in (-.1,.1):g.check('square contact '+str(sign),g.transform('wheel-center',sign),'liner_contact',False,ctrl=True)
    # Removable assembly pilot. Its nominal through bore surrounds only the long bolt shank.
    pilot=g.positive('pilot',a.ring('Axial guide',34.8,6.6,89,225))
    for k in 'frame keeper-in keeper-out axle bearing1 bearing2 inner outer'.split():g.check('guide pass '+k,pilot,k)
    for label,d,y in [('axial driver',18,139.6),('washer entry',12,138),('tie passage',6,73)]:
        p=g.positive(label,a.ring(label,d,0,y,225))
        for k in ('wheel-center','wheel'):g.check(label+' '+k,p,k)
    # Check clocked translation through both mating squares and along M6.
    # Take the actual plug cross section and extrude it over the insert depth.
    plug=square(a,'End plug',8,1,78,89.1)
    g.positive('plug through liner',plug)
    g.check('plug cover vs liner',plug,'liner_contact')
    g.check('plug cover vs receiver',plug,'receiver')
    g.check('reject off-clock',g.transform(plug,angle=4),'liner_contact',False,ctrl=True)

def bolts(c,r):
    for k,x,y,t,d,od,sock,keeper in [('M4',14.95,19,143,4,9,10,'servo-keeper'),('M5',36.5,95,134,5,10,11,'keeper-in keeper-out')]:
        g=Group(c,r,'Through bolt access '+k,'frame frame-coupon '+k+' '+keeper+' '+('servo' if k=='M4' else 'bearing1 bearing2'))
        a=g.a
        # Union covers the entire descent until the lower washer and nut are put on.
        upper=cylinder_z(a,k+' entry',d,54,265,x,y)
        a.combine(upper,cylinder_z(a,k+' head and tool',od,t,266,x,y))
        g.positive('entry',upper)
        bottom=g.positive('socket',cylinder_z(a,k+' lower tool',sock,-10,54,x,y))
        for i,(dx,dy,_) in enumerate(positions(k)):
            use=k if not i else g.transform(k,x=dx,y=dy)
            ins=upper if not i else g.transform(upper,x=dx,y=dy)
            tool=bottom if not i else g.transform(bottom,x=dx,y=dy)
            for n,b in [('nominal',use),('insert',ins),('socket',tool)]:
                label=n+' '+str(i)+' '
                g.check(label+'full',b,'frame')
                g.check(label+'opposite',g.transform(b,flip=True),'frame')
                if n=='nominal':g.check(label+'coupon',b,'frame-coupon')
                for u in keeper.split():g.check(label+u,b,u)
                if n=='insert':
                    for u in (['servo'] if k=='M4' else ['bearing1' if i<2 else 'bearing2']):g.check(label+u,b,u)
        g.check('reject displaced entry',g.transform(upper,x=.4),'frame',False,ctrl=True)

def surroundings(c,r):
    g=Group(c,r,'Reference clearance only','frame servo-keeper keeper-in keeper-out M5 M4')
    r['references']={}
    for k,raw in surrounding():
        g.ids[k]=import_part(g.q,k,raw)
        r['references'][k]=dict(sha256=sha(raw))
        g.positive(k,k)
    for k in r['references']:g.check('frame vs '+k,'frame',k)
    for k in ('servo-keeper','keeper-in','keeper-out','M4','M5'):
        for i,(x,y,z)in enumerate(positions(k)if k in ('M4','M5')else [(0,0,0)]):
            b=k if not i else g.transform(k,x=x,y=y)
            for side,v in [('L',b),('R',g.transform(b,flip=True))]:
                for j in r['references']:g.check(side+k+str(i)+' vs '+j,v,j)

if __name__=='__main__':probe(C/sys.argv[1],[globals()[k]for k in sys.argv[2:]])
