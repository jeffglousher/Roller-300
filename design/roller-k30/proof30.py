"""K30 native closure and service checks. Keep the full reports for failed tests too."""
import inspect
from housing30 import (k, D, F, BASE, SEATS, STATIONS, parts, preflight,
                       sys, Path, upper as make_lid)
from fit15 import Proof
import proof17
import proof28

import service26
from order30 import order


def interference(g,name,raised,cap,y):
    # Positive control for .12 lift. A common subset proves overlap even
    # when meshing the entire lens fails. Reject a sliver above the race.
    a=g.a
    box=a.box(name+' shared core',[-.18,y,150.602],[.36,8,.015])
    g.positive(name+' core',box)
    g.check(name+' core inside bearing',box,raised,op='cut')
    g.check(name+' core inside roof',box,cap,op='cut')
    a.move(box,[0,0,.10])
    g.check(name+' escaped above steel',box,raised)
    g.check(name+' still in roof',box,cap,op='cut')


def close(c,r):
    g=Proof(c,r,'Vertical lid sweep and locating surfaces',
            'frame cap servo opposite donor receiver bearing1 bearing2 inner wheel-center')
    a=g.a
    p=make_lid(a,sweep=True)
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
        for dx in (-.34,-.22,.22,.34):
            # Include the full 0.10 mm lateral bearing travel plus the lid tolerance.
            g.check(label+' sideways '+str(dx),p,g.transform(axial,x=dx),abs(dx)<.32,ctrl=abs(dx)>.32)
        for dz in (.09,.12):
            t=g.transform(key)
            a.move(t,[0,0,dz])
            if dz==.12:
                interference(g,label,t,p,84+31*i)
            else:
                g.check(label+' lift '+str(dz),p,t)
    for axis,limit in (('x',.12),('y',.14)):
        for sign in (-1,1):
            for off in (limit-.01,limit+.01,.22):
                step=round(sign*off,3)
                lid=g.transform('cap',**{axis:step})
                g.check(axis+' bare lid '+str(step),lid,'frame',off<limit,ctrl=off>limit)
    for dx in (-.15,-.09,-.07,.07,.09,.15):
        g.check('servo lateral '+str(dx),g.transform('servo',x=dx),'frame',abs(dx)<.08,ctrl=abs(dx)>.08)
    for key in ('servo','frame'):
        raised=g.transform(key)
        a.move(raised,[0,0,.10])
        g.check('reject high '+key,raised,'cap',False,ctrl=True)
    for x in (-18.5,18.5):
        for sign in (-1,1):
            label=str((x,sign))
            pad=a.box('Joint '+label,[x+sign*3.4-.5,17,123],[1,4,.28])
            g.positive('rail '+label,pad)
            g.check('foot material '+label,pad,'cap',op='cut')
            a.move(pad,[0,0,-.28])
            g.check('rail material '+label,pad,'frame',op='cut')
    g.preserved()


def drop(c,r):
    g=Proof(c,r,'Servo drop, adapter and enlarged hub parking face',
            'frame frame-coupon servo opposite donor cushion_contact receiver')
    a=g.a
    motor=a.box('Servo case',[-10.02,6.29,93],[20.04,41.52,183])
    a.combine(motor,a.box('Motor ear',[-10.02,31,85.24],[20.04,2.71,193]))
    g.check('right inside',g.transform('opposite',flip=True),motor,op='cut')
    t=a.ring('Aligned adapter',28.8,0,44.19,67.11)
    a.combine(t,a.box('Input vertical',[-14.4,44.19,123],[28.8,22.92,160]))
    for name,obj,keys in [('motor',motor,['servo']),('input',t,['donor','cushion_contact'])]:
        g.positive(name,obj)
        for key in keys:
            g.check(name+' contains '+key,key,obj,op='cut')
        for key in ('frame','frame-coupon'):
            g.check(name+' '+key,obj,key)
        g.check(name+' opposite',g.transform(obj,flip=True),'frame')
    g.check('reject lateral',g.transform(motor,x=.15),'frame',False,ctrl=True)
    g.check('reject low input',a.ring('Oversize',33,0,48.5,56.9),'frame',False,ctrl=True)
    # The parking plane stays put. The new rails extend the stop to the split.
    # Bound both onset of contact and radial location on the hub end.
    near=g.transform('receiver',y=-.59)
    g.check('before park',near,'frame')
    g.check('before park right',g.transform(near,flip=True),'frame')
    over=g.transform('receiver',y=-.61)
    touch=g.check('park',over,'frame',False,ctrl=True)
    g.check('park right',g.transform(over,flip=True),'frame',False,ctrl=True)
    band=g.positive('parking face',a.ring('Parking face',41.02,29.18,56.889,56.901))
    g.check('only on face',touch,band,op='cut')
    g.preserved()


def access(c,r):
    # Instantiate the shared access checks at the new six screw stations.
    proof17.STATIONS=STATIONS
    proof17.access(c,r)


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
        for dz in (.09,.12):
            raised=g.transform(name)
            a.move(raised,[0,0,dz])
            if dz==.12:
                interference(g,name,raised,'cap',lo+1)
            else:
                g.check(name+' lift '+str(dz),raised,'cap')
    half=g.transform('frame-coupon')
    second=g.transform(half,flip=True)
    g.check('separate sides',half,second)
    a.combine(half,second)
    g.positive('both sides',half)
    g.check('full parent',half,'frame',op='cut')
    g.check('full cut','frame',half,op='cut')
    g.preserved()


def verify(name):
    fn=dict(closure=close,access=access,drop=drop,lift=proof28.lift,
            stops=stops,service=service26.verify,order=order)[name]
    path=D/(name+'.json')
    assert not path.exists()
    preflight()
    stock=parts()
    prior=k.load(D.parent/'roller-k24/fasteners.json')['files']
    files=prior|{key:stock[n]['step'] for key,n in [('frame','frame'),('frame-coupon','frame-coupon'),('cap','lid')]}
    files['bare']=k.load(D.parent/'roller-k26/review/views.json')['part']
    files['strap']=stock['strap']['step']
    r=dict(access_source=k.ref(Path(inspect.getfile(proof17.access))),model=k.ref(F/'Roller-300-K30.limo'),runtime=BASE['runtime'],script=k.ref(Path(__file__)),
           method=k.ref(Path(inspect.getfile(fn))),groups=[],files=files,status='started')
    try:
        with k.NativeCadClient(timeout_seconds=210) as c:
            # Disable grid rounding on all new probe sketches as well.
            original=c.call
            def exact(name,args):
                result=original(name,args)
                if name=='sketch_begin':
                    original('sketch_set_grid_snap',dict(enabled=False))
                return result
            c.call=exact
            service26.STATIONS=STATIONS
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
    for job in sys.argv[1:]:
        verify(job)
