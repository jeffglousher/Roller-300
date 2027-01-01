"""Check both servo and peg drop envelopes against the K34 lower."""
from fit34 import *


def run():
    dest=F/'motor.json'
    assert not dest.exists()
    part=k.load(P/'build.json')
    assert sources()==part['sources']
    prev=k.load(h.D/'drop.json')
    assert prev['status']=='completed'
    files={key:prev['files'][key]for key in ('servo','opposite','donor','receiver','cushion_contact')}
    files['frame']=part['frame']['step']
    data=dict(task='motor',files=files,runtime=k.runtime_receipt(),script=k.ref(Path(__file__)),
              method=k.ref(Path(inspect.getfile(Proof))),groups=[],status='started')
    try:
        with k.NativeCadClient(timeout_seconds=180) as c:
            original=c.call
            def exact(n,args):
                result=original(n,args)
                if n=='sketch_begin':
                    original('sketch_set_grid_snap',dict(enabled=False))
                return result
            c.call=exact
            g=Proof(c,data,'K30 vertical motor and adapter envelopes in cropped K31',' '.join(files))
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
            g.preserved()
        for ref in files.values():
            k.read(ref)
        data['findings']=[row['label']for row in g.d['native_boolean_ledger']
                          if row['empty_native_topology']!=g.d['expect_empty'][row['label']]]
        data['status']='findings'if data['findings']else'completed'
        print(data['status'],data['findings'],flush=True)
    except BaseException as e:
        data.update(status='failed',error=repr(e)[:300])
        raise
    finally:
        k.save(dest,data)


if __name__=='__main__':
    run()
