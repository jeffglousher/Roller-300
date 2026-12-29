"""K7 stationary clearances and assembly. Contain all changed moving parts in the K5 travel envelope."""
from base7 import *
def lift(c,r):
    g=Group(c,r,'Full height trial drop both hands','wheel-center key nut liner_contact frame frame-coupon wheel')
    a=g.a
    crop=g.check('crop','wheel',a.ring('Cut',CROP,0,77,145),False,ctrl=True)
    g.check('exact center','wheel-center',crop,op='cut')
    g.check('complete center',crop,'wheel-center',op='cut')
    p=a.ring('Shaft',41,0,78,130)
    a.combine(p,a.box('Shoulder path',[-20.5,78,123],[41,52,151]))
    a.combine(p,a.ring('Trial OD',100,0,129,148))
    a.combine(p,a.box('Wide path',[-50,129,123],[100,19,151]))
    g.positive('center path',p)
    for k in ('wheel-center','key','nut','liner_contact'):g.check('drop bound '+k,k,p,op='cut')
    for k in ('frame','frame-coupon'):g.check('drop '+k,p,k)
    g.check('mirror',g.transform(p,flip=True),'frame')
    g.check('reject oversized shoulder',a.ring('Obstruction',56,0,124,130),'frame',False,ctrl=True)

def service(c,r):
    g=Group(c,r,'Axial pull and rotation both hands','wheel wheel-center trim key nut liner_contact rim-ring tread_contact frame frame-coupon keeper-in keeper-out strap saddle servo-keeper bearing1 bearing2 inner outer')
    a=g.a
    cover=a.ring('Journal',35,0,78,228)
    for name,d,di,y in [('neck',41,0,124),('hub',104,0,129),('spokes',239,92,128.7),('outer',246,208,108.4)]:
        a.combine(cover,a.ring(name,d,di,y,228))
    g.positive('all axial positions',cover)
    for k in ('wheel','wheel-center','trim','key','nut','liner_contact','rim-ring','tread_contact'):
        g.check('encloses '+k,k,cover,op='cut')
    for k in ('frame','frame-coupon','keeper-in','keeper-out','servo-keeper','bearing1','bearing2','inner','outer'):
        g.check('travel '+k,cover,k)
    for k,(x,y,*_)in stations.items():
        for i,(xi,yi) in enumerate(locations(k)):
            g.check(k+str(i),cover,g.transform(k,x=xi-x,y=yi-y))
    g.check('mirror',g.transform(cover,flip=True),'frame')
    g.check('overrun',g.transform(cover,y=-.10),'bearing2',False,ctrl=True)




def sample(c,r):
    g=Group(c,r,'Short trial and production end','stub wheel-center liner_contact receiver nut')
    g.clear('stub/wheel-center stub/nut stub/liner_contact')
    for k in ('stub','receiver'):
        b=g.a.ring(k+' cut',43,0,124,149)
        g.ids[k+' tip']=g.check(k+' crop',k,b,False,ctrl=True)
    for u,v in [('stub','receiver'),('receiver','stub')]:
        g.check(u+' identical',u+' tip',v+' tip',op='cut')
    g.check('seated',g.transform('wheel-center',y=-.1),'stub',False,ctrl=True)

def sources7():
    return selected7()|{'stub':parts7()['stub']['step']}

def run(file,names):
    assert __debug__
    dest=D/(file+'.json')
    assert not dest.exists()
    r=receipt(__file__)|dict(groups=[],files=sources7(),inputs=[ref(D/'base7.py'),ref(OUT/'final_check.py')])
    try:
        with NativeCadClient(timeout_seconds=240)as c:
            for name in names:
                globals()[name](c,r)
                save(dest,r)
        finish(r)
        assert r['files']==sources7()
        for v in [*r['files'].values(),*r['inputs']]:read(v)
        r['unexpected']=[i['label']for g in r['groups']for i in g['native_boolean_ledger']if i['empty_native_topology']!=g['expect_empty'][i['label']]]
        r['status']='findings'if r['unexpected']else 'screen passed'
        print(r['status'],r['unexpected'],flush=True)
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:550])
        raise
    finally:save(dest,r)

if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
