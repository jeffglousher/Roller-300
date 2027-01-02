"""Explicit assembly order check against K35 and width/driver guards at full size."""
from wheel36 import *
from coupon34 import Proof
import order30


def limits(c,r):
    g=Proof(c,r,'Rotating envelope and straight driver extension','bare frame cap')
    a=g.a
    span=g.positive('Rim volume',a.ring('Rotating shell',246.1,49.98,129.99,140.31))
    shell=g.positive('Full shell',a.ring('Full envelope',246.1,0,129.99,140.31))
    bore=g.positive('Center',a.ring('Boss',50,0,123.99,141))
    remainder=g.check('Beyond socket','bare',bore,False,op='cut',ctrl=True)
    g.check('All noncenter within gauge',remainder,span,op='cut')
    g.check('Inward 1.0 frame',g.transform(shell,y=-1),'frame')
    g.check('Inward 1.0 lid',g.transform(shell,y=-1),'cap')
    g.check('Inward 1.0 frame reverse',g.transform(shell,flip=True,y=1),'frame')
    # From its washer up beyond the top of the wheel, a straight 9 mm driver
    # at the most outboard station must be clear for arbitrary wheel phase.
    for j,(x,y,z,seat) in enumerate(h.STATIONS):
        bit=k.old.cylinder_z(a,'Long driver '+str(j),9,z,300,x,y)
        g.positive('Tool '+str(j),bit)
        g.check('At spoke '+str(j),bit,shell)
        g.check('At boss '+str(j),bit,bore)
    g.preserved()


if __name__=='__main__':
    path=D/'order.json'
    assert __debug__ and not path.exists()
    s=k.load(D/'service.json')
    assert s['files']['bare']==wheel()['step']
    r=dict(runtime=k.runtime_receipt(),script=k.ref(Path(__file__)),method=k.ref(Path(order30.__file__)),
           files=s['files'],groups=[],status='started')
    try:
        with k.NativeCadClient(timeout_seconds=240)as c:
            order30.order(c,r)
            limits(c,r)
        for ref in r['files'].values():k.read(ref)
        for g in r['groups']:
            assert g['source_metrics_preserved']
            for q in g['native_boolean_ledger']:
                assert q['empty_native_topology']==g['expect_empty'][q['label']],q['label']
        r['status']='completed'
        print(r['status'],[len(g['native_boolean_ledger'])for g in r['groups']])
    except BaseException as e:
        r.update(status='failed',error=repr(e)[:320])
        raise
    finally:k.save(path,r)
