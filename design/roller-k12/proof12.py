"""Native K12 stroke, contact, access and fit inspection. One fresh scratch per Boolean."""
from k12 import *
from paths_retry import surrounding
import time

def external(c,r):
    g=Group(c,r,'Two identical cap stops and uninterrupted lower seat',
            'frame frame-coupon keeper-in keeper-out bearing1 bearing2')
    a=g.a
    other=g.transform('keeper-in')
    flip_cap(c,other,False)
    g.check('same cap forward',other,'keeper-out',op='cut')
    g.check('same cap reverse','keeper-out',other,op='cut')
    # A complete cylinder, larger than either bearing, through all of the base.
    # A narrower annulus checks every axial pocket position against both caps.
    tunnel=g.positive('through cradle',a.ring('Through',55.18,0,83,136))
    zone=g.positive('all axial positions',a.ring('Pocket',55,35,93,124.30))
    for k in ['frame','frame-coupon']:
        g.check('no lower ledge '+k,tunnel,k)
        g.check('with pocket float '+k,zone,k)
    g.check('no lower ledge right',g.transform(tunnel,flip=True),'frame')
    g.check('reject tight seat',a.ring('Wrong race',55.4,35,94,103),'frame',False,ctrl=True)
    for key,cap,t in [('bearing1','keeper-in',-.10),('bearing2','keeper-out',.40)]:
        g.check('covers '+key,key,zone,op='cut')
        g.check('running span '+cap,zone,cap)
        pushed=g.transform(key,y=t)
        g.check('free with cap off '+key,pushed,'frame')
        hit=g.check('positive end stop '+key,pushed,cap,False,ctrl=True)
        # Overtravel must be wholly on the outer race side of the reference mask.
        g.check('away from seal '+key,hit,a.ring('Outer land',56,50.39,92,125),op='cut')
        g.check('overlap reaches face '+key,hit,a.ring('Lip limit',56,51,92,125),False,op='cut',ctrl=True)
        g.check('opposite '+key,g.transform(pushed,flip=True),g.transform(cap,flip=True),False,ctrl=True)
        g.check('reject radial oversize '+key,a.ring('Wrong OD',55.4,35,93,124),cap,False,ctrl=True)
    g.check('reject 6007',a.ring('6007',62,35,93,107),'frame-coupon',False,ctrl=True)

def internal(c,r):
    g=Group(c,r,'Axial journals, inner lands and accepted mask',
            'receiver inner bearing1 bearing2 wheel-center liner_contact')
    a=g.a
    path=g.positive('slide',a.ring('Nose travel',34.9,0,93,210))
    tip=g.check('isolate nose','receiver',a.ring('Nose',46,0,93,150),False,ctrl=True)
    g.check('nose inside',tip,path,op='cut')
    for k in ('bearing1','inner','bearing2'):
        g.check('entire assembly stroke '+k,path,k)
        g.check('oversize '+k,a.ring('Reject shaft',35.5,0,93,125),k,False,ctrl=True)
    for key,bearing,amount in [('receiver','bearing1',.1),('inner','bearing1',-.1),
                               ('inner','bearing2',.1),('wheel-center','bearing2',-.1)]:
        label=key+' '+bearing
        g.check('seated '+label,key,bearing)
        hit=g.check('inner contact '+label,g.transform(key,y=amount),bearing,False,ctrl=True)
        g.check('inner land only '+label,hit,a.ring('Inner limit',39.61,34,92,125),op='cut')
        g.check('contact exceeds 39 '+label,hit,a.ring('Low limit',39,34,92,125),False,op='cut',ctrl=True)
    g.check('liner off B','liner_contact','bearing2')
    g.check('reject liner against bearing',g.transform('liner_contact',y=-.5),'bearing2',False,ctrl=True)
    g.check('reject radial shift',g.transform(path,x=.08),'bearing1',False,ctrl=True)
    g.check('nominal play',g.transform(path,x=.04),'bearing1')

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
    lift=rise('Rear',41,57.5,93)
    a.combine(lift,rise('Outer',55,92.5,148))
    around('vertical envelope',lift,'receiver inner bearing1 bearing2 wheel-center')
    # Full rotational and withdrawal bound for center, liner, pin, nut and hub nose.
    radius=a.ring('Outboard stroke',50,0,124,214)
    around('center stroke',radius,'wheel-center')
    for k in ('keeper-in','keeper-out'):g.check('wheel slide '+k,radius,k)
    cover=a.ring('Service envelope',41,0,56.9,93)
    a.combine(cover,a.ring('Journal envelope',34.9,0,92,148))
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
    for k,zone in [('frame',a.box('Servo zone',[-50,-84,45],[100,168,120])),
                   ('receiver',a.ring('Input',44,0,55,88)),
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
    files=selected()|{'old-'+k:k11.selected()[k]for k in ('frame','receiver','wheel-center')}
    r=dict(runtime=runtime_receipt(),files=files,methods=methods,groups=[],script=ref(Path(__file__)),base=ref(D/'k12.py'),status='incomplete')
    assert r['runtime']==BASE11['runtime']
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
