"""Check supported axial service and the boundary of uncontrolled inward movement."""
from base9 import *
def supported(c,r):
    g=Group(c,r,'Bearing float and release with the servo present','receiver donor cushion_contact servo')
    for t in (-.36,-.34,-.30,-.15,0,.45):
        hub=g.transform('receiver',y=t)
        g.check('fixed insert '+str(t),hub,'cushion_contact',t>-.36,ctrl=t==-.36)
        g.check('adapter '+str(t),hub,'donor')
        g.check('servo '+str(t),hub,'servo')
        g.check('insert moving '+str(t),g.transform('cushion_contact',y=t),'donor')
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
