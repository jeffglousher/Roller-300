"""Check a faceted compressed illustration against the fork and seated ports."""
from base10 import *
from common import find_base64
def run():
    dest=D/'push-proof.json'
    assert __debug__ and not dest.exists()
    viewrow=load(D/'bench/views.json')
    read(viewrow['model'])
    r=receipt(__file__)|dict(groups=[],files={k:refs10()[k] for k in ('tool','nut','coupon','key')},
                            inputs=[viewrow['model'],ref(D/'bench/views.json'),ref(D/'base10.py')])
    try:
        with NativeCadClient(timeout_seconds=240)as c:
            replay(c,ROOT/viewrow['model']['path'])
            _,raw=find_base64(c.call('solid_export_step',dict(body_ids=[viewrow['ids']['closed']])))
            path=D/'bench/squeeze-proxy.step'
            with path.open('xb')as o:o.write(raw)
            r['files']['closed']=ref(path)
            g=Group(c,r,'Fork handoff proxy','closed tool nut coupon key')
            g.clear('closed/nut closed/coupon')
            g.check('covers tool','closed','tool')
            g.check('tool catches open','key','tool',False,ctrl=True)
            for t in (PUSH,11,23,34,45,STROKE):
                a=g.transform('closed',x=t)
                for k in ('nut','coupon'):g.check(k+str(t),a,k)
            g.check('thumb clearance',g.transform('closed',x=PUSH),g.transform('tool',x=PUSH))
            # Both directions along the wheel axis. Slightly misaligned copies should obstruct.
            for sign in (-1,1):
                g.check('axial '+str(sign),g.transform('closed',y=sign*.4),'nut',False,ctrl=True)
        finish(r)
        for v in [*r['files'].values(),*r['inputs']]:read(v)
        r['unexpected']=[i['label']for g in r['groups']for i in g['native_boolean_ledger']if i['empty_native_topology']!=g['expect_empty'][i['label']]]
        r['status']='findings'if r['unexpected']else 'screen passed'
        print(r['status'],r['unexpected'])
        if r['unexpected']:raise SystemExit(1)
    except Exception as e:
        r.update(status='incomplete',error=repr(e)[:500])
        raise
    finally:save(dest,r)
if __name__=='__main__':run()
