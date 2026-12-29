"""Fresh native checks of K7 screw phase, trial equivalence and moving interfaces."""
from base7 import *

def threads(c,r):
    g=Group(c,r,'Thread clock and right hand service','receiver nut wheel-center')
    g.clear('receiver/nut wheel-center/nut')
    for i in (-14,14,30,48):
        g.check('clock '+str(i),g.transform('nut',angle=i),'receiver',i in (14,30),ctrl=i in (-14,48))
    for t in (.125,.5,1,2.25,3.125,5.5):
        b=g.transform('nut',angle=-PHASE+t*360,y=t*P)
        g.check('lead '+str(t),b,'receiver')
        g.check('sleeve '+str(t),b,'wheel-center')
    g.check('wrong hand',g.transform('nut',angle=-90,y=.8),'receiver',False,ctrl=True)
    g.check('flange hit',g.transform('nut',y=-.2),'wheel-center',False,ctrl=True)
    g.check('straight pull',g.transform('nut',y=1),'receiver',False,ctrl=True)

def drive(c,r):
    g=Group(c,r,'Journal, bearing stack and torque path','receiver donor cushion_contact liner_contact wheel-center inner outer bearing1 bearing2 nut')
    a=g.a
    g.clear('donor/receiver cushion_contact/receiver receiver/bearing1 receiver/bearing2 receiver/inner receiver/outer receiver/liner_contact receiver/wheel-center wheel-center/liner_contact wheel-center/bearing2 nut/liner_contact')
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
    g=Group(c,r,'Full length bearing installation and frame','receiver frame-coupon frame keeper-in keeper-out bearing1 inner outer bearing2')
    a=g.a
    b=g.positive('journal',a.ring('Entire forward stroke',35,0,89,210))
    for k in ('frame','frame-coupon','keeper-in','keeper-out','bearing1','inner','outer','bearing2'):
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

def run(file,names):
    assert __debug__
    dest=D/(file+'.json')
    assert not dest.exists()
    r=receipt(__file__)|dict(groups=[],files=selected7(),inputs=[ref(D/'base7.py'),ref(OUT/'final_check.py')])
    try:
        with NativeCadClient(timeout_seconds=240)as c:
            for name in names:
                globals()[name](c,r)
                save(dest,r)
        finish(r)
        assert r['files']==selected7()
        for v in [*r['files'].values(),*r['inputs']]:read(v)
        r['unexpected']=[i['label']for g in r['groups']for i in g['native_boolean_ledger']if i['empty_native_topology']!=g['expect_empty'][i['label']]]
        r['status']='findings'if r['unexpected']else 'screen passed'
        print(r['status'],r['unexpected'],flush=True)
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:550])
        raise
    finally:save(dest,r)

if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
