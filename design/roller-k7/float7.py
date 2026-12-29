"""Bracket axial take-up with the pin held at nominal clock. No inference from kernel distance."""
from base7 import *
def float_checks(c,r):
    g=Group(c,r,'Unloaded nut lift at pin clock','receiver nut key')
    # Survey without assumptions about the first rejected increment.
    for n in (0,5,10,15,20,25,35):
        pose=g.transform('nut',y=n/100)
        g.check('lift '+str(n),pose,'receiver',n<=5)
        if n in (20,35):g.check('pin '+str(n),pose,'key',n<=20)
def run(file,names):
    assert __debug__
    dest=D/(file+'.json')
    assert not dest.exists()
    r=receipt(__file__)|dict(groups=[],files=selected7(),inputs=[ref(D/'base7.py'),ref(OUT/'final_check.py')])
    try:
        with NativeCadClient(timeout_seconds=240)as c:
            for name in names:
                globals()[name](c,r)
                save(dest,r)
        finish(r)
        assert r['files']==selected7()
        for v in [*r['files'].values(),*r['inputs']]:read(v)
        r['unexpected']=[i['label']for g in r['groups']for i in g['native_boolean_ledger']if i['empty_native_topology']!=g['expect_empty'][i['label']]]
        r['status']='findings'if r['unexpected']else 'screen passed'
        print(r['status'],r['unexpected'],flush=True)
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:550])
        raise
    finally:save(dest,r)

if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
