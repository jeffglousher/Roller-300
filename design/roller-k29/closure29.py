"""Recheck the full lid sweep with independent float relative to each native bearing."""
import inspect
from lid29 import k, D, F, K28, BASE, SEATS, START, END, RELIEF, parts, preflight, Path
from fit15 import Proof


def close(c,r):
    g=Proof(c,r,'Vertical lid sweep, bearing travel and bilateral control',
            'frame cap servo opposite donor receiver bearing1 bearing2 inner wheel-center')
    a=g.a
    # A single upper bound from each lower surface to above all installed geometry.
    # Cut the arch before the vertical apertures for the two locating pads.
    p=a.box('Bearing sweep',[-41.5,START,123],[83,END-START,158])
    a.bore(p,'Over the rotating stack',51,79,129)
    for i,(lo,hi) in enumerate(SEATS):
        a.bore(p,'Upper groove '+str(i),55.4,lo-RELIEF,hi+RELIEF)
    a.combine(p,a.box('Roof travel',[-19.7,41,144],[39.4,40,140]))
    a.combine(p,a.box('Over motor',[-23,.4,144],[46,41.6,140]))
    a.combine(p,a.box('Pad sweep',[-13,12,133.5],[26,14,145]))
    for s in (-1,1):
        a.combine(p,a.box('Servo rail '+str(s),[12 if s>0 else -23,.4,133.2],[11,41.6,146]))
        a.combine(p,a.box('Socket '+str(s),[s*34.5-3.75,97.75,122],[7.5,12.5,4.8]),'cut')
    g.positive('lid sweep',p)
    g.check('lid inside sweep','cap',p,op='cut')
    for t in 'frame servo donor receiver bearing1 bearing2 inner wheel-center'.split():
        g.check('lid clears '+t,p,t)
    rev=g.transform(p,flip=True)
    for t in ('frame','opposite','cap'):
        g.check('lid on other side '+t,rev,t)
    for i,(lo,hi) in enumerate(SEATS):
        label='Axial range '+str(i)
        # Cover the whole LOWER groove, including independent race float, plus ±0.25 locator shift.
        axial=g.positive(label,a.ring(label,55,35,lo-.25,hi+.25))
        key='bearing'+str(i+1)
        pose=g.d['poses'][key]
        lower=round(lo-pose['bbox_min'][1],4)
        upper=round(hi-pose['bbox_max'][1],4)
        assert (lower,upper)==[(0.,.8),(-.5,.3)][i]
        for dy in sorted({lower,0.,.3,upper}):
            race=g.transform(key,y=dy)
            g.check(label+' contains '+str(dy),race,axial,op='cut')
        # Reverse the bad assumption as a positive control against the actual lower frame.
        if i==1:
            wrong=g.transform(key,y=.8)
            g.check('outboard plus .8 exits gauge',wrong,axial,False,op='cut',ctrl=True)
            g.check('outboard plus .8 blocked by lower shoulder',wrong,'frame',False,ctrl=True)
        g.check(label+' descend',p,axial)
        g.check(label+' right',rev,g.transform(axial,flip=True))
        for sign in (-1,1):
            g.check(label+' reject more '+str(sign),p,g.transform(axial,y=sign*.16),False,ctrl=True)
        for dx in (.18,.22):
            g.check(label+' sideways '+str(dx),p,g.transform(axial,x=dx),dx<.2,ctrl=dx>.2)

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


def verify():
    fn=close
    name='closure'
    path=D/'closure.json'
    assert not path.exists()
    preflight()
    stock=parts()
    prior=k.load(D.parent/'roller-k24/fasteners.json')['files']
    files=prior|{key:stock[n]['step'] for key,n in [('frame','frame'),('frame-coupon','frame-coupon'),('cap','lid')]}
    r=dict(model=k.ref(F/'Roller-300-K29.limo'),runtime=BASE['runtime'],script=k.ref(Path(__file__)),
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
    verify()
