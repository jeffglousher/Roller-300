"""Exercise the actual full-width frame with the current drive, both orientations."""
from review24 import *
import proof20, release20, inspect

def outer(c,r):
    g=Proof(c,r,'Carried liner and outboard lock during vertical lift and centered rotation',
            'frame cap wheel-center liner_contact key nut bearing2 receiver')
    a=g.a
    # A 50 mm center bound alone misses the ends of the transverse pin.
    for tag,diam,lo,hi,parts in [('socket',50,124,140.7,['wheel-center','liner_contact']),
                                ('lock',60,130.8,148.25,['key','nut'])]:
        q=a.ring(tag,diam,0,lo,hi)
        g.positive(tag,q)
        for part in parts:g.check(tag+' contains '+part,part,q,op='cut')
        for v in ['frame','cap']:g.check(tag+' spin '+v,q,v)
        g.check(tag+' spin right',g.transform(q,flip=True),'frame')
        a.combine(q,a.box(tag+' rise',[-diam/2,lo,123],[diam,hi-lo,160]))
        g.positive(tag+' lift',q)
        g.check(tag+' rise frame',q,'frame')
        g.check(tag+' rise right',g.transform(q,flip=True),'frame')
    g.check('pin projects beyond center', 'key',a.ring('Too small',50,0,130,149),False,op='cut',ctrl=True)
    g.check('early withdrawal blocked',g.transform('wheel-center',y=.8),'nut',False,ctrl=True)
    g.preserved()

tests=dict(outboard=outer,entry=proof20.unit,closure=proof20.path,fasteners=proof20.access,locks=release20.release,seat=proof20.seat)
def run(name):
    fn=tests[name]
    f=D/(name+'.json')
    assert not f.exists() and runtime_receipt()==K['runtime']
    r=dict(model=ref(dest),source=ref(Path(__file__)),method=ref(Path(inspect.getfile(fn))),
           helpers=[ref(Path(inspect.getfile(Proof)))],runtime=K['runtime'],groups=[],status='started',
           files=K['files']|{'tool':PRE['bench_tool']['tool']['free_step']})
    try:
        with NativeCadClient(timeout_seconds=240)as c:fn(c,r)
        read(r['model'])
        for g in r['groups']:
            assert g['source_metrics_preserved']
            for item in g['imports']:read(item['file'])
        r['findings']=[x['label']for g in r['groups']for x in g['native_boolean_ledger']
                       if x['empty_native_topology']!=g['expect_empty'][x['label']]]
        r['status']='findings'if r['findings']else'completed'
        print(name,r['status'],r['findings'],flush=True)
    except BaseException as e:
        r['error']=repr(e)[:500]
        raise
    finally:save(f,r)
if __name__=='__main__':
    assert __debug__
    for k in sys.argv[1:] or tests:run(k)
