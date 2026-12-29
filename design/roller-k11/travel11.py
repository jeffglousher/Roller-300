"""Wheel center, nut and key off. Straight service travel from the inboard bearing datum."""
from k11 import *

def run():
    path=D/'travel.json'
    assert __debug__ and not path.exists()
    r=dict(runtime=runtime_receipt(),files=selected(),groups=[],script=ref(Path(__file__)),status='incomplete')
    assert r['runtime']==load(D/'release/review/views.json')['runtime']
    try:
        with NativeCadClient(timeout_seconds=160) as c:
            g=Group(c,r,'Capped service stroke','receiver frame frame-coupon bearing1 bearing2 inner keeper-in keeper-out saddle servo-keeper')
            a=g.a
            # Y89 is the inboard face of A at nominal. For inward motion the
            # shoulder retreats. Extending the cover from Y57.5 to Y56.9 and
            # keeping the full nose diameter to the tip bounds every axial slice.
            def cover(name,lo):
                body=a.ring(name,41,0,lo,89)
                a.combine(body,a.ring('Nose '+name,34.9,0,88,148))
                return g.positive(name,body)
            e=cover('Cap and seat envelope',56.90)
            for t in (0,.60):
                g.check('contained '+str(t),g.transform('receiver',y=-t),e,op='cut')
            for k in ('bearing1','bearing2','inner','keeper-in','keeper-out','servo-keeper'):
                g.check('entire stroke '+k,e,k)
            for i,(x,y) in enumerate(locations('saddle')):
                g.check('entire stroke fastener '+str(i),e,g.transform('saddle',x=x-38,y=y-95))
            # The tangent at 56.90 is defined by the datums, not by an empty result.
            for y in (56.90,56.89):
                probe=e if y==56.90 else cover('Overrun',y)
                for k in ('frame','frame-coupon'):
                    g.check(k+' '+str(y),probe,k,y==56.90)
                g.check('right '+str(y),g.transform(probe,flip=True),'frame',y==56.90)
            g.check('shoulder pushed outward',g.transform(e,y=.05),'bearing1',False,ctrl=True)
            g.check('side shift',g.transform(e,x=.10),'bearing2',False,ctrl=True)
            g.check('cap shoulder offset',g.transform(e,x=15),'keeper-in',False,ctrl=True)
            g.check('cap shoulder opposite',g.transform(e,x=-15),'keeper-out',False,ctrl=True)
        for v in r['files'].values():read(v)
        r['unexpected']=[o['label']for o in g.d['native_boolean_ledger']
                         if o['empty_native_topology']!=g.d['expect_empty'][o['label']]]
        r['status']='findings' if r['unexpected'] else 'completed'
        print(r['status'],len(g.d['expect_empty']),r['unexpected'])
        assert not r['unexpected']
    except BaseException as exc:
        r['error']=repr(exc)[:320]
        raise
    finally:
        save(path,r)

if __name__=='__main__':run()
