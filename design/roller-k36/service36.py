"""Added wheel material, vertical travel, rotation, axial service and release sweeps."""
from wheel36 import *
from coupon34 import Proof
from wheel26 import old,read,ref,load,save,NativeCadClient,runtime_receipt
from housing30 import STATIONS

def verify(c,r):
    g=Proof(c,r,'Added rim and moving envelopes','bare wheel-center frame cap key nut receiver liner_contact')
    a=g.a
    crop=a.ring('Original center gauge',50,0,122,143)
    g.positive('center gauge',crop)
    g.check('original center contained','wheel-center','bare',op='cut')
    extra=g.check('added material','bare','wheel-center',False,op='cut',ctrl=True)
    g.check('added outside socket',extra,crop)
    added=a.ring('Full rim spin and outward pull',246.2,0,129.95,210)
    g.positive('rim stroke',added)
    g.check('added within full pull bound',extra,added,op='cut')
    travel=a.ring('Socket spin',50,0,124,210)
    a.combine(travel,added)
    g.positive('combined stroke',travel)
    for k in ['bare','liner_contact']:g.check(k+' contained',k,travel,op='cut')
    def both(t,name):
        other=g.transform(t,flip=True)
        g.check(name+' near frame',t,'frame')
        g.check(name+' far frame',other,'frame')
        g.check(name+' near cap',t,'cap')
        g.check(name+' far cap',other,g.transform('cap',flip=True))
    both(travel,'roll and remove')
    g.check('overtravel collision',g.transform(travel,y=-3),'cap',False,ctrl=True)
    # The first envelope also encloses withdrawal. Extend the upper half for lift.
    a.combine(travel,a.box('Head lift',[-25,124,123],[50,86,160]))
    a.combine(travel,a.box('Disc lift',[-123.1,129.95,123],[246.2,80.05,180]))
    g.positive('full rise',travel)
    both(travel,'vertical lift')
    access=a.box('Whole pin and fork stroke',[-62.2,141.3,113.8],[141.1,5.4,18.4])
    g.positive('tool',access)
    g.check('tool to bare',access,'bare')
    g.check('tool to opposite',g.transform(access,flip=True),g.transform('bare',flip=True))
    g.check('early removal rejected',g.transform('bare',y=.8),'nut',False,ctrl=True)
    g.check('no nut intrusion','nut','bare')
    g.check('no key intrusion','key','bare')
    g.check('no post intrusion','receiver','bare')
    g.check('no liner intrusion','liner_contact','bare')
    for i,(x,y,z,seat)in enumerate(STATIONS):
        # K35 outer screws at y=119.65. Check actual tools
        # against the bare wheel rather than projecting them through the socket.
        bit=old.cylinder_z(a,'Screw shank '+str(i),4,z-19.2,210,x,y)
        a.combine(bit,old.cylinder_z(a,'Driver '+str(i),9,z,220,x,y))
        g.positive('driver '+str(i),bit)
        g.check('driver on installed wheel '+str(i),bit,'bare')
        g.check('opposite driver '+str(i),g.transform(bit,flip=True),g.transform('bare',flip=True))
    g.preserved()
if __name__=='__main__':
    path=D/'service.json'
    assert __debug__ and not path.exists()
    v=V
    parts=last.stock()
    w=wheel()
    assert v['runtime']==runtime_receipt()
    r=dict(runtime=v['runtime'],housing_source=v['model'],script=ref(Path(__file__)),groups=[],
           files={**{i:old.K['files'][i] for i in ('wheel-center','key','nut','receiver','liner_contact')},
                  'bare':w['step'],'frame':parts['frame']['step'],'cap':parts['lid']['step']},status='started')
    try:
        with NativeCadClient(timeout_seconds=240)as c:verify(c,r)
        read(r['housing_source'])
        for g in r['groups']:
            assert g['source_metrics_preserved']
            for item in g['imports']:read(item['file'])
        r['findings']=[x['label']for g in r['groups']for x in g['native_boolean_ledger']
                        if x['empty_native_topology']!=g['expect_empty'][x['label']]]
        r['status']='findings'if r['findings']else'completed'
        assert r['findings']==['vertical lift near cap','vertical lift far cap']
        print(r['status'],len(g['native_boolean_ledger']),r['findings'])
    except BaseException as e:
        r.update(status='failed',error=repr(e)[:300])
        raise
    finally:save(path,r)
