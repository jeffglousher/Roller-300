"""Native K13 stroke, contact, access and fit inspection. One fresh scratch per Boolean."""
from k13 import *
from paths_retry import surrounding
import time

def unit(c,r):
    g=Group(c,r,'Drop, lift and axial service with wheel center removed',
            'frame frame-coupon keeper-in keeper-out receiver bearing1 bearing2 inner wheel-center')
    a=g.a
    def rise(name,d,lo,hi):
        p=a.ring(name,d,0,lo,hi)
        a.combine(p,a.box(name+' to top',[-d/2,lo,123],[d,hi-lo,160]))
        return p
    def around(label,body,includes):
        g.positive(label,body)
        for k in includes.split():g.check(label+' contains '+k,k,body,op='cut')
        for k in ('frame','frame-coupon'):g.check(label+' '+k,body,k)
        g.check(label+' mirrored',g.transform(body,flip=True),'frame')
    lift=rise('Rear',41,57.5,83)
    a.combine(lift,rise('Outer',55,82.5,148))
    around('vertical envelope',lift,'receiver inner bearing1 bearing2 wheel-center')
    # Full rotational and withdrawal bound for center, liner, pin, nut and hub nose.
    radius=a.ring('Outboard stroke',50,0,124,214)
    around('center stroke',radius,'wheel-center')
    for k in ('keeper-in','keeper-out'):g.check('wheel slide '+k,radius,k)
    cover=a.ring('Service envelope',41,0,56.9,83)
    a.combine(cover,a.ring('Journal envelope',34.9,0,82,148))
    around('stationary stop',cover,'receiver')
    g.check('inmost covered',g.transform('receiver',y=-.60),cover,op='cut')
    for k in ('keeper-in','keeper-out','bearing1','bearing2','inner'):
        g.check('service span '+k,cover,k)
    for t in (.59,.61):
        hub=g.transform('receiver',y=-t)
        g.check('pads '+str(t),hub,'frame-coupon',t<.60)
        g.check('pads right '+str(t),g.transform(hub,flip=True),'frame',t<.60)
    g.check('overrun with center',g.transform('wheel-center',y=-.1),'bearing2',False,ctrl=True)

def fit(c,r):
    g=Group(c,r,'Identical halves and bounded interface changes',
            'frame frame-coupon old-frame receiver old-receiver wheel-center old-wheel-center')
    a=g.a
    half=g.transform('frame-coupon')
    rev=g.transform(half,flip=True)
    g.check('no overlap',half,rev)
    a.combine(half,rev)
    g.positive('two halves',half)
    g.check('no excess',half,'frame',op='cut')
    g.check('no missing','frame',half,op='cut')
    for k,zone in [('frame',a.box('Servo zone',[-50,-79,45],[100,158,120])),
                   ('receiver',a.ring('Input',44,0,55,80.6)),
                   ('receiver',a.ring('Output',44,0,93,150)),
                   ('wheel-center',a.ring('Output center',52,0,126.5,149))]:
        n=k+' '+str(zone)
        now=g.check('part '+n,k,zone,False,ctrl=True)
        old=g.check('old '+n,'old-'+k,zone,False,ctrl=True)
        g.check('no extra '+n,now,old,op='cut')
        g.check('no missing '+n,old,now,op='cut')
    for k,raw in surrounding():
        v=import_part(g.q,k,raw)
        r.setdefault('surroundings',{})[k]=sha(raw)
        g.positive(k,v)
        g.check('frame vs '+k,'frame',v)

def run(name,methods):
    assert __debug__
    dest=D/(name+'.json')
    assert not dest.exists()
    files=selected()|{'old-'+k:k12.selected()[k]for k in ('frame','receiver','wheel-center')}
    r=dict(runtime=runtime_receipt(),files=files,methods=methods,groups=[],script=ref(Path(__file__)),base=ref(D/'k13.py'),status='incomplete')
    assert r['runtime']==BASE['runtime']
    try:
        started=time.monotonic()
        with NativeCadClient(timeout_seconds=200) as c:
            for method in methods:
                globals()[method](c,r)
                print('Finished',method,round(time.monotonic()-started,1),flush=True)
                save(dest,r)
        for v in files.values():read(v)
        r['unexpected']=[o['label']for g in r['groups'] for o in g['native_boolean_ledger']
                       if o['empty_native_topology']!=g['expect_empty'][o['label']]]
        r['status']='findings' if r['unexpected'] else 'completed'
        print(r['status'],r['unexpected'],flush=True)
        assert not r['unexpected']
    except BaseException as e:
        r['error']=repr(e)[:380]
        raise
    finally:save(dest,r)
if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
