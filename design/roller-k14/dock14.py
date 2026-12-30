"""Constant-section axial envelopes on the common centerline, in the seated state."""
import proof14 as proof
from k14 import *

def dock(c,r):
    g=proof.Verified(c,r,'Aligned docking and sleeve removal','receiver donor cushion_contact')
    a=g.a
    plug=square(a,'14 peg',6,1,24,68.01)
    a.combine(plug,a.ring('Shoulder envelope',28.02,0,24,56.41))
    sleeve=square(a,'21 pocket',6,4.5,35,66.61)
    g.positive('peg sweep',plug)
    g.positive('insert sweep',sleeve)
    for k,sweep in [('donor',plug),('cushion_contact',sleeve)]:
        for t in (-14,.90):
            g.check(k+' contained '+str(t),g.transform(k,y=t),sweep,op='cut')
        g.check(k+' passage',sweep,'receiver')
    g.check('aligned through insert',plug,'cushion_contact')
    g.check('peg shoulder too far',g.transform(plug,y=2),'receiver',False,ctrl=True)
    g.check('misaligned',g.transform(sleeve,x=.3),'receiver',False,ctrl=True)
    g.preserved()

def wheel(c,r):
    g=proof.Verified(c,r,'Wheel liner insertion and withdrawal','wheel-center liner_contact receiver')
    a=g.a
    jacket=square(a,'30 socket',6.5,8.5,99,129.95)
    g.positive('outer sweep',jacket)
    g.check('liner insertion',jacket,'wheel-center')
    for t in (-24,0):g.check('outer contains '+str(t),g.transform('liner_contact',y=t),jacket,op='cut')
    g.check('reject off axis',g.transform(jacket,x=.3),'wheel-center',False,ctrl=True)
    annulus=square(a,'Outer slide',6.5,8.5,124.34,154)
    a.combine(annulus,square(a,'25 drive',6.5,6,124.25,154.1),'cut')
    g.positive('lined stroke',annulus)
    for t in (0,24):g.check('inner contains '+str(t),g.transform('liner_contact',y=t),annulus,op='cut')
    g.check('over shaft',annulus,'receiver')
    g.check('rotated stroke fails',g.transform(annulus,angle=1),'receiver',False,ctrl=True)
    g.preserved()

if __name__=='__main__':
    dest=D/'dock.json'
    assert __debug__ and not dest.exists()
    r=dict(runtime=runtime_receipt(),files=proof.files(),groups=[],script=ref(Path(__file__)),
           base=ref(D/'k14.py'),driver=ref(D/'proof14.py'),status='incomplete',methods=['dock','wheel'])
    assert r['runtime']==BASE['runtime']
    try:
        with NativeCadClient(timeout_seconds=180)as c:
            dock(c,r)
            save(dest,r)
            wheel(c,r)
        for f in r['files'].values():read(f)
        r['unexpected']=[o['label']for g in r['groups']for o in g['native_boolean_ledger']
                       if o['empty_native_topology']!=g['expect_empty'][o['label']]]
        r['status']='findings' if r['unexpected'] else 'completed'
        print(r['status'],r['unexpected'],flush=True)
        assert not r['unexpected']
    except BaseException as e:
        r['error']=repr(e)[:380]
        raise
    finally:save(dest,r)
