"""K14. Fresh native intersections and bounded removal proofs, in mm."""
from k14 import *
import proof13, access13, retention13, gauges13, time

class Verified(Group):
    def preserved(self):
        actual=self.sync()
        assert all(actual[b]==self.d['poses'][k] for k,b in self.ids.items())
        self.d['source_metrics_preserved']=True

def flex(c,r):
    for k,peg,socket in [('cushion','donor','receiver'),('liner','receiver','wheel-center')]:
        seated=k+'_contact'
        g=Verified(c,r,k+' squeeze and engagement',' '.join((k,seated,peg,socket)))
        for mate in [peg,socket]:
            g.check('seated '+mate,seated,mate)
            g.check('free interference '+mate,k,mate,False,ctrl=True)
            for sign in [-1,1]:
                g.check('engage '+mate+' '+str(sign),g.transform(seated,angle=.5*sign),mate,False,ctrl=True)
        if k=='cushion':
            g.check('service pad travel',g.transform(seated,y=.6),socket)
            g.check('beyond travel',g.transform(seated,y=1.65),socket,False,ctrl=True)
            g.check('adapter travel',g.transform(peg,y=.6),socket)
            g.check('outboard allowance',g.transform(seated,y=.3),peg)
            g.check('reject prior socket',seated,g.q.import_step('old-receiver',read(r['files']['old-receiver']),r['files']['old-receiver']),False,ctrl=True)
        else:
            cover=g.a.ring('Wheel withdrawal envelope',41,0,124,228)
            g.positive('wheel withdrawal',cover)
            g.check('liner in stroke',seated,cover,op='cut')
        g.preserved()

def fit(c,r):
    g=Verified(c,r,'Matched halves and bounded cuts','frame frame-coupon old-frame receiver old-receiver')
    a=g.a
    half=g.transform('frame-coupon')
    rev=g.transform(half,flip=True)
    g.check('no overlap',half,rev)
    a.combine(half,rev)
    g.positive('rejoined',half)
    g.check('excess',half,'frame',op='cut')
    g.check('missing','frame',half,op='cut')
    for k in ['frame','receiver']:
        prior='old-'+k
        g.check(k+' no addition',k,prior,op='cut')
        diff=g.check(k+' removal',prior,k,False,'cut',True)
        if k=='frame':
            mask=a.box('Foot zone',[-42,79.79,53],[84,48,36.20])
            a.combine(mask,g.transform(mask,flip=True))
        else:mask=a.ring('Socket zone',26.1,0,57.49,69.96)
        g.positive(k+' mask',mask)
        g.check(k+' outside mask',diff,mask,op='cut')
    g.preserved()

def files():
    return selected()|{'old-'+k:k13.selected()[k]for k in ('frame','receiver')}|{k:parts()[k]['step']for k in ('cushion','liner')}

def run(name,methods):
    assert __debug__ and methods
    dest=D/(name+'.json')
    assert not dest.exists()
    r=dict(runtime=runtime_receipt(),files=files(),methods=methods,groups=[],script=ref(Path(__file__)),
           base=ref(D/'k14.py'),helpers=[ref(Path(m.__file__))for m in (proof13,access13,retention13,gauges13)],status='incomplete')
    assert r['runtime']==BASE['runtime']
    try:
        started=time.monotonic()
        with NativeCadClient(timeout_seconds=200) as c:
            for method in methods:
                fn=dict(flex=flex,fit=fit,unit=proof13.unit,access=access13.access,rim=access13.rim,
                        external=retention13.external,internal=retention13.internal,gauges=gauges13.gauges)[method]
                fn(c,r)
                print('Finished',method,round(time.monotonic()-started,1),flush=True)
                save(dest,r)
        for v in r['files'].values():read(v)
        r['unexpected']=[o['label']for g in r['groups']for o in g['native_boolean_ledger']
                       if o['empty_native_topology']!=g['expect_empty'][o['label']]]
        r['status']='findings' if r['unexpected'] else 'completed'
        print(r['status'],r['unexpected'],flush=True)
        assert not r['unexpected']
    except BaseException as e:
        r['error']=repr(e)[:380]
        raise
    finally:save(dest,r)
if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
