"""Rigid bounds, revised assembly tool, seated TPU and contact controls."""
from parts4 import *

def pilot4(c,r):
    g=Group(c,r,'Stud guide and carrier','receiver frame-coupon keeper-in keeper-out bearing1 inner outer bearing2')
    a=g.a
    guide=g.positive('guide',a.ring('Guide OD 34.8 ID 13.2',34.8,13.2,89,225))
    for k in ('frame-coupon','keeper-in','keeper-out','receiver','bearing1','inner','outer','bearing2'):
        g.check('pilot vs '+k,guide,k)
    g.check('oversize rejected',a.ring('Oversize',35.4,13.2,89,225),'bearing2',False,ctrl=True)
    g.check('old pilot rejected',a.ring('Old M6',34.8,6.6,89,225),'receiver',False,ctrl=True)
    g.check('inward overtravel rejected',g.transform(guide,y=-2.1),'receiver',False,ctrl=True)
    g.clear('receiver/frame-coupon receiver/keeper-in receiver/keeper-out receiver/bearing1')

def dock(c,r):
    g=Group(c,r,'Drive squares, stem, nominal seating','receiver donor cushion_contact liner_contact wheel-center')
    a=g.a
    g.clear('donor/receiver cushion_contact/receiver liner_contact/receiver wheel-center/liner_contact wheel-center/receiver')
    g.check('squeeze reversed',g.transform('wheel-center',angle=-.1),'liner_contact',False,ctrl=True)
    g.check('squeeze forward',g.transform('wheel-center',angle=.1),'liner_contact',False,ctrl=True)
    g.check('overrun .30',g.transform('receiver',y=.30),'wheel-center')
    g.check('reject overrun 1.1',g.transform('receiver',y=1.1),'wheel-center',False,ctrl=True)
    # Along extraction the stem traverses this minimum bore. The square extends to Y89.
    m=square(a,'Aligned pull',9,1,78,168)
    a.bore(m,'Passage',12.6,77,170)
    g.positive('plug travel',m)
    g.check('square pass',m,'receiver')
    g.check('liner pass',m,'liner_contact')
    g.check('bore open',a.ring('Min bore',12.6,0,78,170),'wheel-center')
    g.check('stem below bore',a.ring('Outward space',41,12.6,89,180),'receiver')
    g.check('whole plug contained',g.check('plug cut','wheel-center',a.ring('Entering plug',60,0,77,89),False,ctrl=True),m,op='cut')

def lift(c,r):
    g=Group(c,r,'Full height trial drop both hands','wheel-center key nut frame frame-coupon wheel')
    a=g.a
    crop=g.check('crop','wheel',a.ring('Cut',92,0,77,145),False,ctrl=True)
    g.check('exact center','wheel-center',crop,op='cut')
    g.check('complete center',crop,'wheel-center',op='cut')
    p=a.ring('Shaft',41,0,78,130)
    a.combine(p,a.box('Shoulder path',[-20.5,78,123],[41,52,151]))
    a.combine(p,a.ring('Trial OD',100,0,129,148))
    a.combine(p,a.box('Wide path',[-50,129,123],[100,19,151]))
    g.positive('center path',p)
    for k in ('wheel-center','key','nut'):g.check('drop bound '+k,k,p,op='cut')
    for k in ('frame','frame-coupon'):g.check('drop '+k,p,k)
    g.check('mirror',g.transform(p,flip=True),'frame')
    g.check('reject oversized shoulder',a.ring('Obstruction',56,0,124,130),'frame',False,ctrl=True)

def service(c,r):
    g=Group(c,r,'Axial pull and rotation both hands','wheel wheel-center trim key nut rim-ring tread_contact frame frame-coupon keeper-in keeper-out strap saddle servo-keeper bearing1 bearing2 inner outer')
    a=g.a
    cover=a.ring('Journal',35,0,78,228)
    for name,d,di,y in [('neck',41,0,124),('hub',104,0,129),('spokes',239,92,128.7),('outer',246,208,108.4)]:
        a.combine(cover,a.ring(name,d,di,y,228))
    g.positive('all axial positions',cover)
    for k in ('wheel','wheel-center','trim','key','nut','rim-ring','tread_contact'):
        g.check('encloses '+k,k,cover,op='cut')
    for k in ('frame','frame-coupon','keeper-in','keeper-out','servo-keeper','bearing1','bearing2','inner','outer'):
        g.check('travel '+k,cover,k)
    for k,(x,y,*_)in stations.items():
        for i,(xi,yi) in enumerate(locations(k)):
            g.check(k+str(i),cover,g.transform(k,x=xi-x,y=yi-y))
    g.check('mirror',g.transform(cover,flip=True),'frame')
    g.check('overrun',g.transform(cover,y=-.10),'bearing2',False,ctrl=True)



def run(file,names):
    assert __debug__
    dest=D/(file+'.json')
    assert not dest.exists()
    r=receipt(__file__)|dict(groups=[],files=selected4(),inputs=[ref(D/'base4.py'),ref(OUT/'final_check.py')])
    try:
        with NativeCadClient(timeout_seconds=240)as c:
            for name in names:
                globals()[name](c,r)
                save(dest,r)
        finish(r)
        assert r['files']==selected4()
        for v in [*r['files'].values(),*r['inputs']]:read(v)
        r['unexpected']=[i['label']for g in r['groups']for i in g['native_boolean_ledger']if i['empty_native_topology']!=g['expect_empty'][i['label']]]
        r['status']='findings'if r['unexpected']else 'screen passed'
        print(r['status'],r['unexpected'],flush=True)
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:550])
        raise
    finally:save(dest,r)

if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
