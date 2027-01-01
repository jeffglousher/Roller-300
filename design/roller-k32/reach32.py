"""Compare the selected move to a longer one. Preserve genuine strikes on the other cable gauges."""
from fit32 import lead,prior,k,stock,D,Path,FRONT,REAR,V


def run():
    path=D/'reach.json'
    assert __debug__ and not path.exists()
    r=dict(files=stock(),script=k.ref(Path(__file__)),runtime=k.runtime_receipt(),groups=[],status='started')
    try:
        with k.NativeCadClient(timeout_seconds=150) as c:
            original=c.call
            def exact(n,args):
                result=original(n,args)
                if n=='sketch_begin':
                    original('sketch_set_grid_snap',dict(enabled=False))
                return result
            c.call=exact
            g=prior.Proof(c,r,'Compare two forward offsets against fixed leads','Pack Carrier PD9')
            fc=lead(g,'FC',4)
            pwm=lead(g,'PWM1',3)
            plug=g.positive('unplug gauge',g.a.box('Release',[FRONT,-21,41],[56,42,34]))
            g.check('12 pack vs FC 4','Pack',fc)
            g.check('24 pack hits FC 4',g.transform('Pack',x=12),fc,False,ctrl=True)
            g.check('12 release vs PWM',plug,pwm)
            g.check('24 release hits PWM',g.transform(plug,x=12),pwm,False,ctrl=True)
            end=g.positive('J2 envelope',g.a.box('J2',[81,-56.5,93.1],[12,22,8]))
            g.check('lead at socket','PD9',end)
            g.check('lead overtravel',g.transform('PD9',y=.2),end,False,ctrl=True)
            # Same S05 installed arm hardware envelopes at the four fixed stations.
            from carrier32 import cylinder_z
            for x in (-11,11):
                for y in (-34,34):
                    tag=str((x,y))
                    a=g.a
                    fast=cylinder_z(a,'Arm bolt '+tag,4,29.2,45.2,x,y)
                    for n,d,z0,z1 in [('Head',7,25.2,29.2),('Washer',9,29.2,30),('Nut',7,40,43.2)]:
                        a.combine(fast,cylinder_z(a,n+tag,d,z0,z1,x,y))
                    g.positive('hardware '+tag,fast)
                    g.check('installed '+tag,fast,'Carrier')
                    g.check('off bore '+tag,g.transform(fast,x=.4),'Carrier',False,ctrl=True)
            g.preserved()
        for ref in [*r['files'].values(),r['script']]:
            k.read(ref)
        g,=r['groups']
        r['findings']=[z['label']for z in g['native_boolean_ledger']
                       if z['empty_native_topology']!=g['expect_empty'][z['label']]]
        r['status']='findings' if r['findings'] else 'completed'
        print(len(g['native_boolean_ledger']),r['status'],r['findings'],flush=True)
    except BaseException as e:
        r.update(status='failed',error=repr(e)[:360])
        raise
    finally:
        k.save(path,r)


if __name__=='__main__':
    run()
