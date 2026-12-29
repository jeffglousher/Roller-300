"""K7 service bounds and K9 housing checks, omitting both outer spacers."""
from base10 import *
def drive(c,r):
    g=Group(c,r,'Journal, bearing stack and torque path','receiver donor cushion_contact liner_contact wheel-center inner bearing1 bearing2 nut')
    a=g.a
    g.clear('donor/receiver cushion_contact/receiver receiver/bearing1 receiver/bearing2 receiver/inner receiver/liner_contact receiver/wheel-center wheel-center/liner_contact wheel-center/bearing2 nut/liner_contact')
    for i in (-1,1):
        g.check('drive '+str(i),g.transform('receiver',angle=i*.25),'liner_contact',False,ctrl=True)
        g.check('socket '+str(i),g.transform('wheel-center',angle=i*.25),'liner_contact',False,ctrl=True)
    g.check('inner land',g.transform('receiver',y=.15),'bearing1',False,ctrl=True)
    g.check('outer land',g.transform('wheel-center',y=-.15),'bearing2',False,ctrl=True)
    shaft=g.positive('thread pilot path',a.ring('Thread space',24.2,0,130.2,193))
    for k in ('liner_contact','wheel-center'):
        g.check('pilot space '+k,a.ring('Pilot '+k,24.2,0,124,190),k)
    g.check('contains threaded end','receiver',a.ring('Full hub zone',41,0,55,130.2),False,op='cut',ctrl=True)
    tip=g.check('isolate nose','receiver',a.ring('Nose cut',42,0,130.2,149),False,ctrl=True)
    g.check('tip inside',tip,shaft,op='cut')
    form=square(a,'Long aligned drive',6.5,6,124,174)
    g.positive('driver gauge',form)
    g.check('aligned socket',form,'wheel-center')
    g.check('aligned sleeve',form,'liner_contact')
    step=g.check('drive crop','receiver',a.ring('Raised portion',40,0,124,148),False,ctrl=True)
    g.check('drive contained',step,form,op='cut')
    g.check('liner blocked by bearing',g.transform('liner_contact',y=-1),'bearing2',False,ctrl=True)

def mount(c,r):
    g=Group(c,r,'Full length bearing installation and frame','receiver frame-coupon frame keeper-in keeper-out bearing1 inner bearing2')
    a=g.a
    b=g.positive('journal',a.ring('Entire forward stroke',35,0,89,210))
    for k in ('frame','frame-coupon','keeper-in','keeper-out','bearing1','inner','bearing2'):
        g.check('bearing stroke '+k,b,k)
    forward=g.check('forward section','receiver',a.ring('Forward cut',50,0,89,150),False,ctrl=True)
    g.check('journal bound',forward,b,op='cut')
    g.check('reject oversize',a.ring('Oversize',35.4,0,90,130),'bearing1',False,ctrl=True)
    g.clear('receiver/frame receiver/frame-coupon receiver/keeper-in receiver/keeper-out')
    g.check('mirror hub',g.transform('receiver',flip=True),'frame')
    # Conservative drop, Ø41 up to the first inner face, then Ø35.
    p=a.ring('Rear',41,0,56.3,89)
    a.combine(p,a.box('Rear path',[-20.5,56.3,123],[41,32.7,152]))
    a.combine(p,a.ring('Front',35,0,88,148))
    a.combine(p,a.box('Front path',[-17.5,88,123],[35,60,152]))
    g.positive('drop',p)
    g.check('drop contains','receiver',p,op='cut')
    for k in ('frame','frame-coupon'):g.check('drop '+k,p,k)
    g.check('drop opposite',g.transform(p,flip=True),'frame')

def service(c,r):
    g=Group(c,r,'Axial pull and rotation both hands','wheel wheel-center trim key nut liner_contact rim-ring tread_contact frame frame-coupon keeper-in keeper-out strap saddle servo-keeper bearing1 bearing2 inner')
    a=g.a
    cover=a.ring('Journal',35,0,78,228)
    for name,d,di,y in [('neck',41,0,124),('hub',104,0,129),('spokes',239,92,128.7),('rim',246,208,108.4)]:
        a.combine(cover,a.ring(name,d,di,y,228))
    g.positive('all axial positions',cover)
    for k in ('wheel','wheel-center','trim','key','nut','liner_contact','rim-ring','tread_contact'):
        g.check('encloses '+k,k,cover,op='cut')
    for k in ('frame','frame-coupon','keeper-in','keeper-out','servo-keeper','bearing1','bearing2','inner'):
        g.check('travel '+k,cover,k)
    for k,(x,y,*_)in stations.items():
        for i,(xi,yi) in enumerate(locations(k)):
            g.check(k+str(i),cover,g.transform(k,x=xi-x,y=yi-y))
    g.check('mirror',g.transform(cover,flip=True),'frame')
    g.check('overrun',g.transform(cover,y=-.10),'bearing2',False,ctrl=True)




def pocket(c,r):
    g=Group(c,r,'Both lips and full pocket travel','bearing1 bearing2 keeper-in keeper-out frame frame-coupon')
    a=g.a
    sweep=g.positive('outer stroke',a.ring('Bearing pocket',62,35,89,124.3))
    for k in ('keeper-in','keeper-out','frame','frame-coupon'):
        g.check('full float '+k,sweep,k)
    g.check('opposite full float',g.transform(sweep,flip=True),'frame')
    for k,d,cap in [('bearing1',-.1,'keeper-in'),('bearing2',.40,'keeper-out')]:
        far=g.transform(k,y=d)
        for block in ('frame','frame-coupon',cap):
            g.check(k+' obstructed '+block,far,block,False,ctrl=True)
        g.check('opposite stop '+k,g.transform(far,flip=True),'frame',False,ctrl=True)
    big=a.ring('Over diameter',62.4,35,90,123)
    for k in ('keeper-in','keeper-out','frame'):
        g.check('oversize '+k,big,k,False,ctrl=True)

