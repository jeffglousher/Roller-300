"""Probe what retains the shaft during outside service and how much room the coupling leaves."""
from base9 import *
def withdrawn(c,r):
    g=Group(c,r,'Wheel removed, servo remains docked',
            'receiver donor cushion_contact servo bearing1 bearing2 inner outer frame-coupon keeper-in keeper-out')
    g.clear('receiver/donor receiver/cushion_contact receiver/servo')
    # Deliberately test both senses. Do not infer a rated axial stop from a compliant proxy.
    for y in (-.15,-.4):
        b=g.transform('receiver',y=y)
        for k in ('bearing1','bearing2','inner','outer','frame-coupon','keeper-in','keeper-out','servo','donor','cushion_contact'):
            g.check(str(y)+' '+k,b,k)
    g.check('outward stop',g.transform('receiver',y=.10),'bearing1',False,ctrl=True)
def run(file,names):
    assert __debug__
    dest=D/(file+'.json')
    assert not dest.exists()
    r=receipt(__file__)|dict(groups=[],files=refs9(),inputs=[ref(D/'base9.py'),ref(K7/'base7.py'),ref(OUT/'final_check.py')])
    try:
        with NativeCadClient(timeout_seconds=240)as c:
            for name in names:
                globals()[name](c,r)
                save(dest,r)
        finish(r)
        assert r['files']==refs9()
        for v in [*r['files'].values(),*r['inputs']]:read(v)
        r['unexpected']=[i['label']for g in r['groups']for i in g['native_boolean_ledger']if i['empty_native_topology']!=g['expect_empty'][i['label']]]
        r['status']='findings'if r['unexpected']else 'screen passed'
        print(r['status'],r['unexpected'],flush=True)
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:550])
        raise
    finally:save(dest,r)

if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
