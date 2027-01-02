"""Full coupled drive insertion before lid. Rigid envelopes with both hands installed."""
from service38 import *


def installation(c,rec):
    g=Proof(c,rec,'Servo, hub, spacer and bearings together',
            'frame servo opposite donor receiver cushion_contact inner bearing1 bearing2')
    a=g.a
    motor=a.box('Case',[-10.02,6.29,93],[20.04,41.52,183])
    a.combine(motor,a.box('Ear',[-10.02,31,85.24],[20.04,2.71,193]))
    peg=a.ring('Coupler',28.8,0,44.19,67.11)
    a.combine(peg,a.box('Coupler rise',[-14.4,44.19,123],[28.8,22.92,160]))
    g.check('Opposite inside',g.transform('opposite',flip=True),motor,op='cut')
    for name,t,keys in [('Case',motor,['servo']),('Input',peg,['donor','cushion_contact'])]:
        g.positive(name,t)
        for key in keys:
            g.check('Contains '+key,key,t,op='cut')
        g.check(name+' left',t,'frame')
        g.check(name+' right',g.transform(t,flip=True),'frame')
    g.check('Offset .15 hits',g.transform(motor,x=.15),'frame',False,ctrl=True)
    for dy in (-.59,-.61):
        t=g.transform('receiver',y=dy)
        for side,tool in [('left',t),('right',g.transform(t,flip=True))]:
            g.check(side+' park '+str(dy),tool,'frame',dy>-.60,ctrl=dy<-.6)
    def rise(label,d,lo,hi):
        t=a.ring(label,d,0,lo,hi)
        a.combine(t,a.box(label+' rise',[-d/2,lo,123],[d,hi-lo,130]))
        return t
    axle=rise('Printed hub',41,57.5,83.3)
    for label,d,lo,hi in [('First OD',55,83,93.3),('Spacer',40,93,114.3),
                          ('Second OD',55,114,124.3),('Flange',50,124,140.7),('End',60,130.8,148.25)]:
        a.combine(axle,rise(label,d,lo,hi))
    g.positive('vertical axle',axle)
    for n in ('receiver','inner','bearing1','bearing2'):
        g.check('inside '+n,n,axle,op='cut')
    for s in (False,True):
        t=g.transform(axle,flip=s)
        g.check('entry '+str(s),t,'frame')
        g.check('inward '+str(s),g.transform(t,y=.10 if s else -.10),'frame',False,ctrl=True)
        g.check('outward '+str(s),g.transform(t,y=-.40 if s else .40),'frame',False,ctrl=True)
    g.preserved()


def run_drive():
    path=F/'drive.json'
    assert not path.exists()
    files=stock()
    data=k.load(D/'assembly.json')
    rec=dict(script=k.ref(Path(__file__)),files=files,runtime=k.runtime_receipt(),model=data['model'],groups=[],status='started')
    try:
        with k.NativeCadClient(timeout_seconds=240)as c:
            raw=c.call
            def exact(name,args):
                result=raw(name,args)
                if name=='sketch_begin':
                    raw('sketch_set_grid_snap',dict(enabled=False))
                return result
            c.call=exact
            installation(c,rec)
        assert files==stock() and rec['runtime']==V['runtime']
        k.read(rec['model'])
        g,=rec['groups']
        assert g['source_metrics_preserved']
        rec['findings']=[t['label']for t in g['native_boolean_ledger']
                         if t['empty_native_topology']!=g['expect_empty'][t['label']]]
        rec['status']='findings' if rec['findings'] else 'completed'
        print(len(g['native_boolean_ledger']),rec['findings'],flush=True)
    except BaseException as e:
        rec.update(status='failed',error=repr(e)[:350])
        raise
    finally:
        k.save(path,rec)


if __name__=='__main__':
    run_drive()
