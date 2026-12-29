"""Check only the changed part and its installation. K5 screw and chassis proofs remain separate."""
from base6 import *

def refs():
    files=selected6()
    return {k:files[k] for k in ('key','nut','receiver','wheel-center','wheel','trim',
                                  'rim-ring','tread_contact','frame','frame-coupon')}|{
            'stub':load(K5/'bench/build.json')['parts']['thread-stud']['step']}

def retention(c,r):
    g=Group(c,r,'Straight pin at seat and through-bore envelope','key nut receiver wheel-center stub')
    a=g.a
    g.clear('key/receiver key/nut key/wheel-center key/stub')
    for sign in (-1,1):
        g.check('nut stop '+str(sign),g.transform('nut',angle=sign*3),'key',False,ctrl=True)
        g.check('post stop '+str(sign),g.transform('receiver',angle=sign*8),'key',False,ctrl=True)
    g.check('head stop',g.transform('key',x=-1),'nut',False,ctrl=True)
    g.check('rigid pull',g.transform('key',x=1),'nut',False,ctrl=True)
    for sign in (-1,1):
        p=a.box('Hook half '+str(sign),[-21,142,123 if sign>0 else 119],[6,4,4])
        hook=g.check('crop '+str(sign),'key',p,False,ctrl=True)
        g.check('catch '+str(sign),g.transform(hook,x=.95),'nut',False,ctrl=True)
    # Half-width 2.71 incl. the prescribed squeeze. The grip never enters the channel.
    b=g.positive('swept tongue',a.box('Blade stroke',[-20.5,142.4,120.29],[76,TH,5.42]))
    for k in ('nut','receiver','stub','wheel-center'):
        g.check('blade stroke '+k,b,k)
    g.check('too high',g.transform(b,y=.45),'nut',False,ctrl=True)
    g.check('too low',g.transform(b,y=-.45),'receiver',False,ctrl=True)
    for k in ('nut','receiver'):
        g.check('fully out '+k,g.transform('key',x=STROKE),k)
        g.check('uncompressed entry '+k,g.transform('key',x=20 if k=='receiver' else 30),k,False,ctrl=True)
    # Squeeze from above and below on the exposed flats. The jaws push the nose
    # inward for 1.5 mm before releasing. Include the full approach in Z.
    for i,z in enumerate([125.6,109.4]):
        jaw=g.positive('jaw '+str(i),a.box('Jaw stroke '+str(i),[-18.15,142.6,z],[2.85,2.8,11]))
        g.check('jaw reach '+str(i),jaw,'nut')
        g.check('jaw purchase '+str(i),jaw,'key',False,ctrl=True)
        g.check('jaw web '+str(i),jaw,'wheel-center')
        g.check('overlong jaw '+str(i),g.transform(jaw,x=2), 'nut',False,ctrl=True)

def service(c,r):
    g=Group(c,r,'Wheel side service, trial and opposite hand','key wheel trim rim-ring tread_contact frame frame-coupon')
    a=g.a
    # Union bound through the whole stroke, including jaw approach and a head pull.
    b=g.positive('reach',a.box('Full travel',[-21,142.2,109],[85,3.6,28]))
    g.check('contains pin','key',b,op='cut')
    g.check('contains withdrawn',g.transform('key',x=STROKE),b,op='cut')
    for k in ('wheel','rim-ring','tread_contact','frame','frame-coupon'):
        g.check('access '+k,b,k)
    for i in range(4):
        g.check('trim '+str(i),b,g.transform('trim',angle=90*i))
    g.check('other side',g.transform(b,flip=True),'frame')
    g.check('web control',g.transform(b,y=-2.2),'wheel',False,ctrl=True)
    # Same bound as K5 pull envelope hub and trial drop, with a new pin.
    cover=g.positive('spin',a.ring('Installed bound',44,0,142.2,145.8))
    g.check('spin contained','key',cover,op='cut')
    g.check('spin frame',cover,'frame')
    g.check('spin opposite',g.transform(cover,flip=True),'frame')
    g.check('spin wheel',cover,'wheel')
    g.check('too small','key',a.ring('Short bound',38,0,142.2,145.8),False,op='cut',ctrl=True)

def run(dest):
    assert __debug__ and not dest.exists()
    r=receipt(__file__)|dict(groups=[],files=refs(),inputs=[ref(D/'base6.py'),ref(OUT/'final_check.py')])
    try:
        with NativeCadClient(timeout_seconds=240)as c:
            for method in (retention,service):
                method(c,r)
                save(dest,r)
        finish(r)
        assert r['files']==refs()
        for v in [*r['files'].values(),*r['inputs']]:read(v)
        r['unexpected']=[i['label']for g in r['groups']for i in g['native_boolean_ledger']if i['empty_native_topology']!=g['expect_empty'][i['label']]]
        r['status']='findings'if r['unexpected']else 'screen passed'
        print(r['status'],r['unexpected'],flush=True)
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:550])
        raise
    finally:save(dest,r)

if __name__=='__main__':run(D/sys.argv[1])
