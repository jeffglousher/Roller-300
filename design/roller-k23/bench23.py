"""Optional drill pattern for a clamped 3 mm bench plate. Fit only, no fixture strength claim."""
from plate23 import *
def pattern(c,r):
    g=Proof(c,r,'Bare holder and 3 mm test plate with M4 x 12 below',
            'frame-coupon frame servo opposite')
    a=g.a
    def pin(k,x,y,d,lo,hi):
        v=cylinder_z(a,k,d,lo,hi,0,0)
        a.move(v,[x,y,0])
        return v
    rig=a.box('Stiff fixture top',[-90,-68,79],[180,136,3])
    for x,y in POINTS:
        a.combine(rig,pin('Fixture bore '+str((x,y)),x,y,4.5,78,83),'cut')
    g.positive('full pattern',rig)
    half=g.check('half plate',rig,a.box('Trim near center',[-100,0,70],[200,76,25]),False,ctrl=True)
    g.positive('first pattern',half)
    for k,p in [('frame',rig),('frame-coupon',half)]:
        g.check('flush '+k,p,k)
        high=g.transform(p)
        a.move(high,[0,0,.1])
        g.check('reject raised '+k,high,k,False,ctrl=True)
    for x,y in POINTS:
        label=str((x,y))
        b=pin('Pass '+label,x,y,4,39,90.2)
        a.combine(b,pin('Head and tool '+label,x,y,9,0,79))
        g.positive('tool '+label,b)
        n=nut(a,'AF7 '+label,x,y,89.2)
        a.combine(n,a.box('Entry '+label,[x if x>0 else x-43,y-3.5,86],[43,7,3.2]))
        g.positive('entry '+label,n)
        for t in ['frame',('servo'if y>0 else'opposite')]+(['frame-coupon']if y>0 else []):
            g.check('screw '+label+t,b,t)
            g.check('side '+label+t,n,t)
        g.check('plate '+label,b,rig)
        if y>0:g.check('cut '+label,b,half)
        g.check('hole control '+label,g.transform(b,x=.3),rig,False,ctrl=True)
        high=g.transform(b)
        a.move(high,[0,0,.5])
        g.check('tip control '+label,high,'frame',False,ctrl=True)
    g.preserved()

def run():
    dest=D/'bench.json'
    assert __debug__ and not dest.exists() and runtime_receipt()==K['runtime']
    r=dict(runtime=K['runtime'],files={k:K['files'][k]for k in ('frame','frame-coupon','servo','opposite')},
           script=ref(Path(__file__)),source=ref(K21/'review/views.json'),model=K['model'],groups=[],status='started')
    try:
        with NativeCadClient(timeout_seconds=240)as c:pattern(c,r)
        for v in [*r['files'].values(),r['source'],r['model'],r['script']]:read(v)
        r['findings']=[x['label']for d in r['groups']for x in d['native_boolean_ledger']if x['empty_native_topology']!=d['expect_empty'][x['label']]]
        r['status']='findings'if r['findings']else'completed'
        print(r['status'],r['findings'],flush=True)
    except BaseException as e:
        r['error']=repr(e)[:480]
        raise
    finally:save(dest,r)
if __name__=='__main__':run()
