"""Native K13 stroke, contact, access and fit inspection. One fresh scratch per Boolean."""
from k13 import *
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
    tunnel=g.positive('through cradle',a.ring('Through',55.18,0,73,136))
    zone=g.positive('all axial positions',a.ring('Pocket',55,35,83,124.30))
    for k in ['frame','frame-coupon']:
        g.check('no lower ledge '+k,tunnel,k)
        g.check('with pocket float '+k,zone,k)
    g.check('no lower ledge right',g.transform(tunnel,flip=True),'frame')
    g.check('reject tight seat',a.ring('Wrong race',55.4,35,84,93),'frame',False,ctrl=True)
    for key,cap,t in [('bearing1','keeper-in',-.10),('bearing2','keeper-out',.40)]:
        g.check('covers '+key,key,zone,op='cut')
        g.check('running span '+cap,zone,cap)
        pushed=g.transform(key,y=t)
        g.check('free with cap off '+key,pushed,'frame')
        hit=g.check('positive end stop '+key,pushed,cap,False,ctrl=True)
        # Overtravel must be wholly on the outer race side of the reference mask.
        g.check('away from seal '+key,hit,a.ring('Outer land'+str(len(g.d['native_boolean_ledger'])),56,50.39,82,125),op='cut')
        g.check('overlap reaches face '+key,hit,a.ring('Lip limit'+str(len(g.d['native_boolean_ledger'])),56,51,82,125),False,op='cut',ctrl=True)
        g.check('opposite '+key,g.transform(pushed,flip=True),g.transform(cap,flip=True),False,ctrl=True)
        g.check('reject radial oversize '+key,a.ring('Wrong OD'+str(len(g.d['native_boolean_ledger'])),55.4,35,83,124),cap,False,ctrl=True)
    g.check('reject 6007',a.ring('6007',62,35,83,107),'frame-coupon',False,ctrl=True)

def internal(c,r):
    g=Group(c,r,'Axial journals, inner lands and accepted mask',
            'receiver inner bearing1 bearing2 wheel-center liner_contact')
    a=g.a
    path=g.positive('slide',a.ring('Nose travel',34.9,0,83,210))
    tip=g.check('isolate nose','receiver',a.ring('Nose',46,0,83,150),False,ctrl=True)
    g.check('nose inside',tip,path,op='cut')
    for k in ('bearing1','inner','bearing2'):
        g.check('entire assembly stroke '+k,path,k)
        g.check('oversize '+k,a.ring('Reject shaft'+str(len(g.d['native_boolean_ledger'])),35.5,0,83,125),k,False,ctrl=True)
    for key,bearing,amount in [('receiver','bearing1',.1),('inner','bearing1',-.1),
                               ('inner','bearing2',.1),('wheel-center','bearing2',-.1)]:
        label=key+' '+bearing
        g.check('seated '+label,key,bearing)
        hit=g.check('inner contact '+label,g.transform(key,y=amount),bearing,False,ctrl=True)
        g.check('inner land only '+label,hit,a.ring('Inner limit'+str(len(g.d['native_boolean_ledger'])),39.61,34,82,125),op='cut')
        g.check('contact exceeds 39 '+label,hit,a.ring('Low limit'+str(len(g.d['native_boolean_ledger'])),39,34,82,125),False,op='cut',ctrl=True)
    g.check('liner off B','liner_contact','bearing2')
    g.check('reject liner against bearing',g.transform('liner_contact',y=-.5),'bearing2',False,ctrl=True)
    g.check('reject radial shift',g.transform(path,x=.08),'bearing1',False,ctrl=True)
    g.check('nominal play',g.transform(path,x=.04),'bearing1')

def run(name,methods):
    assert __debug__
    dest=D/(name+'.json')
    assert not dest.exists()
    files=selected()|{'old-'+k:k12.selected()[k]for k in ('frame','receiver','wheel-center')}
    r=dict(runtime=runtime_receipt(),files=files,methods=methods,groups=[],script=ref(Path(__file__)),base=ref(D/'k13.py'),status='incomplete')
    assert r['runtime']==BASE['runtime']
    if name=='access':r['driver']=ref(D/'access13.py')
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
