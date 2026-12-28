"""M5. Unconditional Common on scratch copies, positive and intrusion controls."""
from m5 import *
from paths_retry import surrounding

keeper_keys='servo-keeper keeper-in keeper-out'

def identity(c,r):
    g=Group(c,r,'Exact cut and symmetric reconstruction','frame frame-coupon wheel-center wheel')
    for part,leaf,clip in [('frame','frame-coupon',g.a.box('Half space',[-50,0,45],[100,140,130])),
                           ('wheel','wheel-center',g.a.ring('Wheel core',41,0,77,145))]:
        g.positive('cutter '+part,clip)
        piece=g.check('derive '+leaf,part,clip,False,ctrl=True)
        g.check('extra '+leaf,leaf,piece,op='cut')
        g.check('missing '+leaf,piece,leaf,op='cut')
    rev=g.transform('frame-coupon',flip=True)
    g.check('disjoint at center','frame-coupon',rev)
    both=g.transform('frame-coupon')
    g.a.combine(both,rev)
    g.positive('rejoined',both)
    g.check('extra after join',both,'frame',op='cut')
    g.check('missing after join','frame',both,op='cut')

def couch(c,r):
    keys='servo opposite donor receiver bearing1 bearing2 inner outer axle cushion_contact liner_contact'
    g=Group(c,r,'Open saddle and installed controls','frame frame-coupon '+keeper_keys+' '+keys)
    g.clear('frame/servo frame/opposite servo/servo-keeper servo-keeper/donor keeper-in/keeper-out')
    for k in (*keeper_keys.split(),*keys.split()):
        if k=='opposite':continue
        g.check('actual coupon '+k,k,'frame-coupon')
        if k.startswith('keeper-'):
            for u in ('bearing1','bearing2','outer','inner','receiver'):
                g.check('fit '+u+' '+k,u,k)
    for k in keeper_keys.split():
        g.check('actual full '+k,k,'frame')
        g.check('other full '+k,g.transform(k,flip=True),'frame')
    # Complete vertical translation to open air. Drop before wheel and remove after wheel.
    a=g.a
    bed=a.box('Motor cover',[-10.02,6.29,93],[20.04,41.52,177])
    a.combine(bed,a.box('Ear cover',[-10.02,31,85.24],[20.04,2.71,185]))
    g.positive('case travel',bed)
    g.check('case contained','servo',bed,op='cut')
    g.check('opposite contained','opposite',g.transform(bed,flip=True),op='cut')
    for key,d,y0,y1,members in [
        ('case',0,0,0,''),('driver',28.8,44.2,67.11,'donor'),('receiver unit',41,56.3,89,'receiver cushion_contact liner_contact'),
        ('bearing unit',62,89,124,'bearing1 bearing2 inner outer'),('tie',12,68.59,147.61,'axle')]:
        cover=bed
        if d:
            cover=a.ring(key,d,0,y0,y1)
            a.combine(cover,a.box(key+' sweep',[-d/2,y0,123],[d,y1-y0,146]))
            g.positive(key+' sweep',cover)
            for k in members.split():g.check('vertical includes '+k,k,cover,op='cut')
        g.check('lower '+key,cover,'frame-coupon')
        g.check('positive Y '+key,cover,'frame')
        g.check('negative Y '+key,g.transform(cover,flip=True),'frame')
    for k in ('servo','bearing1','servo-keeper'):
        b=g.transform(k)
        a.move(b,[0,0,-.20])
        g.check('reject too low '+k,b,'frame' if k!='servo-keeper' else 'servo',False,ctrl=True)
    for k,y in [('bearing1',-.1),('bearing2',.4)]:
        g.check('reject beyond shoulder '+k,g.transform(k,y=y),'frame',False,ctrl=True)
    g.check('allowed outer float',g.transform('bearing2',y=.30),'frame')
    g.check('upper float',g.transform('bearing2',y=.30),'keeper-out')

def probe(path,fn):
    assert __debug__ and not path.exists()
    r=receipt(__file__)|dict(groups=[],files=selected(),library=ref(OUT/'final_check.py'),selection=ref(C/'m5.py'))
    try:
        with NativeCadClient(timeout_seconds=240) as c:
            for test in fn:
                test(c,r)
                save(path,r)
        finish(r)
        assert r['files']==selected()
        for v in r['files'].values():read(v)
        r['unexpected']=[i['label']for g in r['groups']for i in g['native_boolean_ledger'] if i['empty_native_topology']!=g['expect_empty'][i['label']]]
        r['status']='findings' if r['unexpected'] else 'screen passed'
        print(r['status'],r['unexpected'],flush=True)
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:520])
        raise
    finally:save(path,r)
if __name__=='__main__':probe(C/sys.argv[1],[identity,couch])
