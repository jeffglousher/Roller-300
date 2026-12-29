"""Check that the actual coarse thread came out with its intended phase."""
from base7 import *
def study(dest):
    r=receipt(__file__)|dict(groups=[],files={k:v['step']for k,v in load(D/'core/build.json')['parts'].items()},
        inputs=[ref(D/'base7.py'),ref(OUT/'final_check.py')])
    assert __debug__ and not dest.exists()
    try:
        with NativeCadClient(timeout_seconds=240)as c:
            g=Group(c,r,'K7 phase check','thread nut')
            for i in [0,14,-14,30]:
                g.check('phase '+str(i),g.transform('nut',angle=i),'thread',i in (0,14))
                print(i,flush=True)
        finish(r)
        r['unexpected']=[i['label']for g in r['groups']for i in g['native_boolean_ledger']if i['empty_native_topology']!=g['expect_empty'][i['label']]]
        r['status']='findings'if r['unexpected']else 'screen passed'
        print(r['status'],r['unexpected'])
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:550])
        raise
    finally:save(dest,r)
if __name__=='__main__':study(D/sys.argv[1])
