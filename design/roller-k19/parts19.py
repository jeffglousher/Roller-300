"""Verify the reimported frame and two-lid compound against each installed source."""
from assembly19 import *
def run():
    path=D/'interface/compare.json'
    assert __debug__ and not path.exists() and runtime_receipt()==BASE['runtime']
    src=load(D/'interface/interface.json')
    r=dict(source=ref(Path(__file__)),runtime=BASE['runtime'],model=src['model'],groups=[],
           files=dict(frame=selected()['frame'],cap=selected()['cap'],compound=src['step']))
    with NativeCadClient(timeout_seconds=190) as c:
        g=Proof(c,r,'Reimport seated surfaces','frame cap compound')
        other=g.transform('cap',flip=True)
        g.positive('other',other)
        g.check('contains frame','frame','compound',op='cut')
        g.check('contains left','cap','compound',op='cut')
        g.check('contains right',other,'compound',op='cut')
        rest=g.check('remove frame','compound','frame',False,op='cut',ctrl=True)
        rem=g.check('remove left',rest,'cap',False,op='cut',ctrl=True)
        g.check('no excess',rem,other,op='cut')
        g.preserved()
    for v in [*r['files'].values(),r['model']]:read(v)
    r['findings']=[x['label'] for g in r['groups'] for x in g['native_boolean_ledger'] if x['empty_native_topology']!=g['expect_empty'][x['label']]]
    save(path,r)
    assert not r['findings']
if __name__=='__main__':run()
