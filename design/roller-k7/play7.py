"""Check the limits of rigid pin angle and nut lift about the installed axis."""
from base7 import *
def play(c,r):
    g=Group(c,r,'Split pin angle and nut axial play','receiver nut key')
    for angle in (1.55,1.8):
        g.check('post '+str(angle),g.transform('key',angle=angle),'receiver',angle==1.55,ctrl=angle==1.8)
    for angle in (.75,.95):
        g.check('flange '+str(angle),g.transform('nut',angle=angle),'key',angle==.75,ctrl=angle==.95)
    for t in (0,.1,.12,.15,.18,.2):
        p=g.transform('nut',angle=2.3,y=t)
        g.check('pin '+str(t),p,g.transform('key',angle=1.55))
        g.check('thread '+str(t),p,'receiver',t<.15,ctrl=t>=.18)
    # Generous upper angle beyond both pin limits
    g.check('outer stop',g.transform('nut',angle=2.75,y=.18),'receiver',False,ctrl=True)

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
