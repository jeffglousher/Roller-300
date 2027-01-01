"""Confirm the subtraction boundary and wheel-floor bracket on the delivered exports."""
from parts35 import *
from coupon34 import Proof


def check(c,data,role):
    prior='old_'+role
    g=Proof(c,data,role,role+' '+prior)
    def box(tag,x0,x1,y0,y1):
        return g.positive(tag,g.a.box(tag,[x0,y0,78],[x1-x0,y1-y0,82]))
    g.check('Subset',role,prior,op='cut')
    lost=g.check('Removed',prior,role,False,op='cut',ctrl=True)
    # Restrict the axle housing itself. Arch reliefs lie outside both side rails.
    core=g.check('In housing',lost,box('Housing',-43,43,-130,130),False,ctrl=True)
    zones=[(30.99 if role=='lid' else 59.99,75.01),(97.99,109.01)]
    if role=='frame':
        zones+=[(-b,-a) for a,b in zones]
    for i,(y0,y1) in enumerate(zones):
        rect=box('Zone '+str(i),-21.01,21.01,y0,y1)
        g.check('Opening '+str(i),core,rect,False,ctrl=True)
        last=i==len(zones)-1
        core=g.check('Outside '+str(i),core,rect,last,op='cut',ctrl=not last)
    if role=='frame':
        plane=g.positive('Floor',g.a.box('Floor',[-160,-160,-40],[320,320,99]))
        for ang in (0,-16.5,16.5,-17.5,17.5):
            g.check('Pitch '+str(ang),g.transform(role,angle=ang),plane,abs(ang)<17,ctrl=abs(ang)>17)
    g.preserved()


def run():
    parts=stock()
    files={p:v['step'] for p,v in parts.items()}|{'old_'+p:v['step'] for p,v in STOCK.items()}
    data=dict(script=k.ref(Path(__file__)),runtime=k.runtime_receipt(),files=files,groups=[],status='started')
    path=F/'fit.json'
    assert not path.exists()
    try:
        with k.NativeCadClient(timeout_seconds=200) as c:
            for role in parts:
                check(c,data,role)
        for ref in files.values():
            k.read(ref)
        for group in data['groups']:
            assert group['source_metrics_preserved']
            for row in group['native_boolean_ledger']:
                m=row['result_metrics']
                assert (m['triangle_count']==0)==(m['vertex_count']==0)==row['empty_native_topology']==group['expect_empty'][row['label']],row['label']
            print(group['name'],len(group['native_boolean_ledger']),flush=True)
        data['status']='verified'
    except BaseException as e:
        data.update(status='failed',error=repr(e)[:400])
        raise
    finally:
        k.save(path,data)


if __name__=='__main__':
    run()
