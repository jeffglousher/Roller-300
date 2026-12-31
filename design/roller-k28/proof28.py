"""Native bounds for lid travel, dropped-in stack, rotation and assembly datums."""
from parts28 import D, F, BASE, k, parts, preflight, sys
from pathlib import Path
import inspect
import proof20
from fit15 import Proof


def stops(c,r):
    g=Proof(c,r,'Two lower pockets, axial float and seal exclusion reference',
            'frame frame-coupon cap bearing1 bearing2')
    a=g.a
    for name,lo,hi,bad,inside in [('bearing1',83.,93.3,-.1,.9),('bearing2',114.,124.3,.4,-.6)]:
        envelope=g.positive(name+' float',a.ring(name+' float',55,35,lo,hi))
        g.check(name+' included',name,envelope,op='cut')
        for item in ('frame','frame-coupon','cap'):
            g.check(name+' axial travel vs '+item,envelope,item)
        g.check(name+' mirrored float',g.transform(envelope,flip=True),'frame')
        badseat=g.transform(name,y=bad)
        g.check(name+' lid cannot catch end',badseat,'cap')
        for label,t in [('outer',badseat),('center',g.transform(name,y=inside))]:
            desc=name+' '+label
            hit=g.check(desc+' stop',t,'frame',False,ctrl=True)
            g.check(desc+' mirrored stop',g.transform(t,flip=True),'frame',False,ctrl=True)
            g.check(desc+' stop confined to OD',hit,a.ring(desc+' mask',56,50.99,lo-1,hi+1),op='cut')
        for dx in (.09,.12):
            g.check(name+' lateral '+str(dx),g.transform(name,x=dx),'frame',dx<.10,ctrl=dx>.10)
        for dz in (.18,.22):
            raised=g.transform(name)
            a.move(raised,[0,0,dz])
            g.check(name+' lift '+str(dz),raised,'cap',dz<.20,ctrl=dz>.20)
    half=g.transform('frame-coupon')
    second=g.transform(half,flip=True)
    g.check('separate sides',half,second)
    a.combine(half,second)
    g.positive('both sides',half)
    g.check('full parent',half,'frame',op='cut')
    g.check('full cut','frame',half,op='cut')
    g.preserved()


def lift(c,r):
    g=Proof(c,r,'Centered open vertical drop and removal with full wheel center',
            'frame cap receiver bearing1 bearing2 inner wheel-center liner_contact key nut')
    a=g.a
    def rise(name,d,lo,hi):
        p=a.ring(name,d,0,lo,hi)
        a.combine(p,a.box(name+' rise',[-d/2,lo,123],[d,hi-lo,151]))
        return p
    bound=rise('Coupling',41,57.5,83.3)
    for name,d,lo,hi in [('First OD',55,83,93.3),('Spacer',40,93,114.3),
                         ('Second OD',55,114,124.3),('Wheel center',50,124,140.7),
                         ('Pin and nut',60,130.8,148.25)]:
        a.combine(bound,rise(name,d,lo,hi))
    g.positive('vertical bound',bound)
    for t in 'receiver bearing1 bearing2 inner wheel-center liner_contact key nut'.split():
        g.check('contains '+t,t,bound,op='cut')
    g.check('vertical left',bound,'frame')
    g.check('vertical right',g.transform(bound,flip=True),'frame')
    g.check('lid blocks removal',bound,'cap',False,ctrl=True)
    for s in (-.1,.4):
        g.check('reject axial error '+str(s),g.transform(bound,y=s),'frame',False,ctrl=True)
    rim=a.ring('Rim vertical',128.2,0,129.95,141.)
    a.combine(rim,a.box('Rim extension',[-64.1,129.95,123],[128.2,11.05,160]))
    g.positive('rim rise',rim)
    g.check('rim left',rim,'frame')
    g.check('rim right',g.transform(rim,flip=True),'frame')
    for label,d,lo,hi in [('Wheel pull',50,124,208),('Hub inner',41,56.9,83.3),('Sleeve',40,93,114.3)]:
        b=g.positive(label,a.ring(label,d,0,lo,hi))
        g.check(label+' frame',b,'frame')
        g.check(label+' other frame',g.transform(b,flip=True),'frame')
        g.check(label+' cap',b,'cap')
    g.preserved()


def close(c,r):
    g=Proof(c,r,'Centered vertical lid sweep and bare locator test',
            'frame cap servo opposite donor receiver bearing1 bearing2 inner wheel-center')
    a=g.a
    p=a.box('Roof bounds',[-41.5,80.6,123],[83,46.9,155])
    a.bore(p,'Upper race opening',55.2,79,129)
    a.combine(p,a.box('Center tie',[-21,95,144],[42,17,139]))
    a.combine(p,a.box('Web',[-26,25,144],[52,56.6,139]))
    a.combine(p,a.box('Clamp',[-23,12,133.5],[46,14,150]))
    for s in (-1,1):
        a.combine(p,a.box('Foot '+str(s),[s*16.5-4.5,13,133.2],[9,12,1.8]))
        a.combine(p,a.box('Socket '+str(s),[s*34.5-3.75,97.75,122],[7.5,12.5,4.8]),'cut')
    g.positive('lid sweep',p)
    g.check('lid inside sweep','cap',p,op='cut')
    for t in 'frame servo donor receiver bearing1 bearing2 inner wheel-center'.split():
        g.check('lid clears '+t,p,t)
    rev=g.transform(p,flip=True)
    for t in ('frame','opposite'):
        g.check('lid on other side '+t,rev,t)
    for y in (0,.3):
        for name in ('bearing1','bearing2'):
            g.check('float '+str(y)+' '+name,p,g.transform(name,y=y))
    for axis in ('x','y'):
        for step in (-.26,-.24,.24,.26):
            lid=g.transform('cap',**{axis:step})
            g.check(axis+' bare lid shift '+str(step),lid,'frame',abs(step)<.25,ctrl=abs(step)>.25)
    for key in ('servo','frame'):
        raised=g.transform(key)
        a.move(raised,[0,0,.10])
        g.check('reject high '+key,raised,'cap',False,ctrl=True)
    for x in (-16.5,16.5):
        for sign in (-1,1):
            label=str((x,sign))
            pad=a.box('Joint '+label,[x+sign*3.4-.5,17,133.2],[1,4,.28])
            g.positive('rail '+label,pad)
            g.check('foot material '+label,pad,'cap',op='cut')
            a.move(pad,[0,0,-.28])
            g.check('rail material '+label,pad,'frame',op='cut')
    g.preserved()


def verify(name):
    fn=dict(stops=stops,lift=lift,close=close,access=proof20.access)[name]
    path=D/(name+'.json')
    assert not path.exists()
    preflight()
    stock=parts()
    prior=k.load(D.parent/'roller-k24/fasteners.json')['files']
    files=prior|{key:stock[n]['step'] for key,n in [('frame','frame'),('frame-coupon','frame-coupon'),('cap','lid')]}
    r=dict(model=k.ref(F/'Roller-300-K28.limo'),runtime=BASE['runtime'],script=k.ref(Path(__file__)),
           method=k.ref(Path(inspect.getfile(fn))),groups=[],files=files,status='started')
    try:
        with k.NativeCadClient(timeout_seconds=210) as c:
            fn(c,r)
        preflight()
        k.read(r['model'])
        for g in r['groups']:
            assert g['source_metrics_preserved']
            for item in g['imports']:
                k.read(item['file'])
        rows=[v for g in r['groups'] for v in g['native_boolean_ledger']]
        for t in rows:
            assert t['empty_native_topology']==(t['result_metrics']['triangle_count']==0)==(t['result_metrics']['vertex_count']==0)
        r['findings']=[v['label'] for g in r['groups'] for v in g['native_boolean_ledger']
                       if v['empty_native_topology']!=g['expect_empty'][v['label']]]
        r['status']='findings' if r['findings'] else 'completed'
        print(name,len(rows),r['status'],r['findings'],flush=True)
    except BaseException as e:
        r.update(status='failed',error=repr(e)[:500])
        raise
    finally:
        k.save(path,r)


if __name__=='__main__':
    for name in sys.argv[1:]:
        verify(name)
