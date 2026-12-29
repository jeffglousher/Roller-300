"""Check native containment in the guide sweep and test the alignment extremes."""
from parts4 import *
def guide_report(dest):
    assert __debug__ and not dest.exists()
    r=receipt(__file__)|dict(groups=[],files={'pilot':load(D/'pilot/build.json')['parts']['pilot']['step']},
                               inputs=[ref(D/'fit4.json'),ref(OUT/'final_check.py')])
    try:
        with NativeCadClient(timeout_seconds=150)as c:
            g=Group(c,r,'Manufactured guide envelope','pilot')
            a=g.a
            v=g.positive('guide sweep',a.ring('Guide OD 34.8 ID 13.2',34.8,13.2,89,225))
            g.check('pilot contained','pilot',v,op='cut')
            g.check('reject eccentric',g.transform('pilot',x=.25),v,False,op='cut',ctrl=True)
            g.check('reject early',g.transform('pilot',y=-.5),v,False,op='cut',ctrl=True)
        finish(r)
        read(r['files']['pilot'])
        r['unexpected']=[x['label']for x in g.d['native_boolean_ledger']if x['empty_native_topology']!=g.d['expect_empty'][x['label']]]
        r['status']='findings' if r['unexpected'] else 'screen passed'
    finally:save(dest,r)
    print(r['status'])
if __name__=='__main__':guide_report(D/'pilot-fit.json')
