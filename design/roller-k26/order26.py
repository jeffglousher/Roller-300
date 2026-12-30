"""Verify an allowed installation order plus actual blocked motion controls."""
from wheel26 import *
def order(c,r):
    g=old.Proof(c,r,'Lid straight down after stack, centered only','bare cap frame wheel-center')
    a=g.a
    lifted=g.transform('bare')
    a.move(lifted,[0,0,14])
    for name,p in [('left','bare'),('right',g.transform('bare',flip=True))]:
        top='cap'if name=='left'else g.transform('cap',flip=True)
        test=lifted if name=='left'else g.transform(lifted,flip=True)
        g.check(name+' actual wheel up 14 hits seated lid',test,top,False,ctrl=True)
        g.check(name+' wheel seated',p,top)
    # At fixed Y, any height of the lid from above stays inside this
    # slab. Its original socket clearance is established in K24/closure.
    extra=g.check('new wheel volume','bare','wheel-center',False,op='cut',ctrl=True)
    cap=a.box('Lid all heights',[-42,11.9,122.9],[84,115.7,255])
    g.positive('lid bound',cap)
    g.check('lid contained','cap',cap,op='cut')
    g.check('lid avoids new volume',extra,cap)
    g.check('opposite lid avoids new volume',g.transform(extra,flip=True),g.transform(cap,flip=True))
    wrong=g.transform(cap,y=4)
    g.check('offset invalidates slab separation',wrong,extra,False,ctrl=True)
    g.preserved()
if __name__=='__main__':
    path=D/'order.json'
    assert __debug__ and not path.exists()
    v=load(F/'views.json')
    assert v['runtime']==runtime_receipt()
    r=dict(runtime=v['runtime'],model=v['model'],script=ref(Path(__file__)),groups=[],
           files=old.K['files']|dict(bare=v['part']),parent=ref(old.D/'closure.json'),status='started')
    try:
        with NativeCadClient(timeout_seconds=240)as c:order(c,r)
        read(r['model'])
        g,=r['groups']
        assert g['source_metrics_preserved']
        r['findings']=[x['label']for x in g['native_boolean_ledger']if x['empty_native_topology']!=g['expect_empty'][x['label']]]
        r['status']='findings'if r['findings']else'completed'
        print(r['status'],r['findings'])
    except BaseException as e:
        r.update(status='failed',error=repr(e)[:320])
        raise
    finally:save(path,r)
