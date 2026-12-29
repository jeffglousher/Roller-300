"""K4 independent STEP imports, Common with per-source controls and non-nominal rejects."""
from base4 import *
def parts():
    return {k:v for src in ['hub','drive-b','lock'] for k,v in load(D/src/'build.json')['parts'].items()}
def selected4():
    files=load(K/'K3/views.json')['files']
    del files['axle']
    files.update({k:v['step'] for k,v in parts().items() if not k.endswith('sample')})
    return files

def threads(c,r):
    g=Group(c,r,'Helix and full screw travel','receiver nut')
    for t in [0,0.25,.5,.75,1,3.125,5.5,5.95,6.25]:
        u=g.transform('nut',angle=360*t,y=P*t) if t else 'nut'
        g.check('helical '+str(t),u,'receiver')
        print(t,flush=True)
    g.check('straight pull blocked',g.transform('nut',y=1.2),'receiver',False,ctrl=True)
    g.check('wrong phase',g.transform('nut',angle=100),'receiver',False,ctrl=True)

def locking(c,r):
    g=Group(c,r,'Index and retention','key nut wheel-center wheel')
    g.clear('key/nut key/wheel-center key/wheel nut/wheel-center nut/wheel')
    a=g.a
    for sign in [-1,1]:
        g.check('key stops '+str(sign),g.transform('key',angle=sign*2),'nut',False,ctrl=True)
        g.check('wheel stops '+str(sign),g.transform('key',angle=sign*2),'wheel-center',False,ctrl=True)
    g.check('pull caught',g.transform('key',y=1.1),'wheel-center',False,ctrl=True)
    g.check('head seated',g.transform('key',y=-.15),'nut',False,ctrl=True)
    g.check('flange seated',g.transform('nut',y=-.15),'wheel-center',False,ctrl=True)
    # All hook sections after inward squeeze must stay within this envelope.
    travel=g.positive('pin path',a.box('Pressed legs',[R-4.4,129.25,120],[8.8,55,6]))
    for target in ['wheel-center','wheel','nut']:
        g.check('pin entry '+target,travel,target)
    # Swept pull-tab and hand-nut covers.
    tab=g.positive('tab path',a.box('Tab lift',[R-8,H,120],[19.8,45,6]))
    for k in ['wheel','nut']:g.check('tab '+k,tab,k)
    cap=a.ring('All grip disc positions',91,0,140.3,211)
    a.combine(cap,a.ring('All skirt positions',20,0,130.3,142))
    g.positive('nut sweep',cap)
    g.check('fits cover','nut',cap,op='cut')
    for k in ('wheel','wheel-center'):g.check('nut movement '+k,cap,k)

def run(file,names):
    assert __debug__
    dest=D/(file+'.json')
    assert not dest.exists()
    r=receipt(__file__)|dict(groups=[],files=selected4(),inputs=[ref(D/'base4.py'),ref(OUT/'final_check.py')])
    try:
        with NativeCadClient(timeout_seconds=240)as c:
            for name in names:
                globals()[name](c,r)
                save(dest,r)
        finish(r)
        assert r['files']==selected4()
        for v in [*r['files'].values(),*r['inputs']]:read(v)
        r['unexpected']=[i['label']for g in r['groups']for i in g['native_boolean_ledger']if i['empty_native_topology']!=g['expect_empty'][i['label']]]
        r['status']='findings'if r['unexpected']else 'screen passed'
        print(r['status'],r['unexpected'],flush=True)
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:550])
        raise
    finally:save(dest,r)

if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
