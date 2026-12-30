from final15 import *
import time

class Proof(Group):
    def preserved(self):
        metrics=self.sync()
        assert all(metrics[b]==self.d['poses'][k]for k,b in self.ids.items())
        self.d['source_metrics_preserved']=True

def access(c,r):
    g=Proof(c,r,'Cap installation, side nuts and tool access',
            'frame frame-coupon saddle cap bearing1 bearing2')
    a=g.a
    x,y=BOLTS[0]
    slot=nut(a,'Nominal hex',x,y,118.4)
    a.combine(slot,a.box('Level side approach',[x,y-3.5,115.2],[60,7,3.2]))
    g.positive('nut stroke',slot)
    g.check('too deep',g.transform(slot,x=-.55),'frame',False,ctrl=True)
    g.check('miss flats',g.transform(slot,y=.45),'frame',False,ctrl=True)
    tool=cylinder_z(a,'Shank sweep',4,113.6,200,x,y)
    a.combine(tool,cylinder_z(a,'Washer head and bit',9,132.8,210,x,y))
    g.positive('driver and shank path',tool)
    g.check('miss cap',g.transform(tool,x=.5),'cap',False,ctrl=True)
    g.check('miss base',g.transform(tool,x=.5),'frame-coupon',False,ctrl=True)
    for i,(xi,yi) in enumerate(BOLTS):
        entry=g.transform(slot,y=yi-y)
        if xi<0:
            c.call('solid_move_copy',dict(body_ids=[entry],copy=False,translation=dict(x=0,y=0,z=0),
                rotation=[0,0,1,0],pivot=dict(x=0,y=yi,z=0)))
        above=g.transform(tool,x=xi-x,y=yi-y)
        cap,race='cap','bearing1' if i<2 else 'bearing2'
        for key,v in [('top',above),('nut',entry)]:
            label=f'{i} {key} '
            for k in ('frame','frame-coupon',cap,race):g.check(label+k,v,k)
            g.check(label+'opposite',g.transform(v,flip=True),'frame')
    # With the keeper seated, the closest lip is 25.2 from the axis.
    # The continuous lower half of a self-contained cap is completely open.
    stock=g.positive('outer ring clearance',a.ring('OD through seats',55,0,83,124.30))
    for k in ('cap',):
        g.check('clear seated '+k,stock,k)
        raised=g.transform(k)
        a.move(raised,[0,0,2])
        g.check('lift off '+k,stock,raised)
        lowered=g.transform(k)
        a.move(lowered,[0,0,-.3])
        g.check('reject tight '+k,stock,lowered,False,ctrl=True)

    g.preserved()

def rim(c,r):
    g=Proof(c,r,'Swept wheel and cap removal corridors',
        'wheel wheel-center trim liner_contact nut key rim-ring tread_contact frame frame-coupon cap saddle')
    a=g.a
    # Using the original full-wheel cover, with no journal filler below Y124.
    cover=a.ring('Center and lock',41,0,124,228)
    for name,d,di,y in [('hub',104,0,129),('spokes',239,92,128.7),('rim',246,208,108.4)]:
        a.combine(cover,a.ring(name,d,di,y,228))
    g.positive('full pull',cover)
    for k in ('wheel','wheel-center','trim','liner_contact','nut','key','rim-ring','tread_contact'):
        g.check('contains '+k,k,cover,op='cut')
    for k in ('frame','frame-coupon','cap',):
        g.check('withdraw '+k,cover,k)
    g.check('mirrored pull',g.transform(cover,flip=True),'frame')
    for i,(x,y) in enumerate(BOLTS):g.check('bolt '+str(i),cover,g.transform('saddle',x=x-X,y=y-FIRST))
    # Assembly and removal of the caps happens with the small center, not the rim.
    for k,lo,hi in [('cap',80.6,HIGH)]:
        # Filled upper bounding prism, excluding rotating clearance common to the two ends.
        t=a.box('Vertical '+k,[-41.5,lo,123],[83,hi-lo,154])
        a.bore(t,'Free aperture '+k,50.4,lo-1,hi+1)
        a.bore(t,'Bearing bore '+k,55.2,83,124.3)
        g.positive('vertical '+k,t)
        g.check('sweep covers '+k,k,t,op='cut')
        for v in ('frame-coupon','wheel-center'):
            g.check('cap lift '+k+' '+v,t,v)
        g.check('including reverse '+k,g.transform(t,flip=True),'frame')
        for radius,start,end in [(55,83,124.3),(41,57.5,83),(50,124.3,140.3)]:
            g.check('corridor '+k+str(radius),t,a.ring(k+str(radius),radius,0,start,end))
    g.check('reject rim past seat',g.transform(cover,y=-2.0),'cap',False,ctrl=True)

    g.preserved()

def external(c,r):
    g=Proof(c,r,'One cap with two end faces and uninterrupted lower seat',
            'frame frame-coupon cap bearing1 bearing2')
    a=g.a
    # A complete cylinder, larger than either bearing, through all of the base.
    # A narrower annulus checks every axial pocket position against both caps.
    tunnel=g.positive('through cradle',a.ring('Through',55.18,0,73,136))
    zone=g.positive('all axial positions',a.ring('Pocket',55,35,83,124.30))
    for k in ['frame','frame-coupon']:
        g.check('no lower ledge '+k,tunnel,k)
        g.check('with pocket float '+k,zone,k)
    g.check('no lower ledge right',g.transform(tunnel,flip=True),'frame')
    g.check('reject tight seat',a.ring('Wrong race',55.4,35,84,93),'frame',False,ctrl=True)
    for key,cap,t in [('bearing1','cap',-.10),('bearing2','cap',.40)]:
        g.check('covers '+key,key,zone,op='cut')
        g.check('running span '+key,zone,cap)
        pushed=g.transform(key,y=t)
        g.check('free with cap off '+key,pushed,'frame')
        hit=g.check('positive end stop '+key,pushed,cap,False,ctrl=True)
        # Overtravel must be wholly on the outer race side of the reference mask.
        g.check('away from seal '+key,hit,a.ring('Outer land'+str(len(g.d['native_boolean_ledger'])),56,50.39,82,125),op='cut')
        g.check('overlap reaches face '+key,hit,a.ring('Lip limit'+str(len(g.d['native_boolean_ledger'])),56,51,82,125),False,op='cut',ctrl=True)
        g.check('opposite '+key,g.transform(pushed,flip=True),g.transform(cap,flip=True),False,ctrl=True)
        g.check('reject radial oversize '+key,a.ring('Wrong OD'+str(len(g.d['native_boolean_ledger'])),55.4,35,83,124),cap,False,ctrl=True)
    g.check('reject 6007',a.ring('6007',62,35,83,107),'frame-coupon',False,ctrl=True)

    g.preserved()

def unit(c,r):
    g=Proof(c,r,'Drop, lift and axial service with wheel center removed',
            'frame frame-coupon cap receiver bearing1 bearing2 inner wheel-center')
    a=g.a
    def rise(name,d,lo,hi):
        p=a.ring(name,d,0,lo,hi)
        a.combine(p,a.box(name+' to top',[-d/2,lo,123],[d,hi-lo,160]))
        return p
    def around(label,body,includes):
        g.positive(label,body)
        for k in includes.split():g.check(label+' contains '+k,k,body,op='cut')
        for k in ('frame','frame-coupon'):g.check(label+' '+k,body,k)
        g.check(label+' mirrored',g.transform(body,flip=True),'frame')
    lift=rise('Rear',41,57.5,83)
    a.combine(lift,rise('Outer',55,82.5,148))
    around('vertical envelope',lift,'receiver inner bearing1 bearing2 wheel-center')
    # Full rotational and withdrawal bound for center, liner, pin, nut and hub nose.
    radius=a.ring('Outboard stroke',50,0,124,214)
    around('center stroke',radius,'wheel-center')
    for k in ('cap',):g.check('wheel slide '+k,radius,k)
    cover=a.ring('Service envelope',41,0,56.9,83)
    a.combine(cover,a.ring('Journal envelope',34.9,0,82,148))
    around('stationary stop',cover,'receiver')
    g.check('inmost covered',g.transform('receiver',y=-.60),cover,op='cut')
    for k in ('cap','bearing1','bearing2','inner'):
        g.check('service span '+k,cover,k)
    for t in (.59,.61):
        hub=g.transform('receiver',y=-t)
        g.check('parking '+str(t),hub,'frame-coupon',t<.60)
        g.check('parking right '+str(t),g.transform(hub,flip=True),'frame',t<.60)
    g.check('overrun with center',g.transform('wheel-center',y=-.1),'bearing2',False,ctrl=True)

    g.preserved()

def run(name,methods,scope,source):
    assert __debug__ and methods and runtime_receipt()==BASE['runtime']
    path=D/(name+'.json')
    assert not path.exists()
    r=dict(script=ref(source),driver=ref(Path(__file__)),runtime=BASE['runtime'],files=selected()|{'prior':BASE['files']['frame'],'inverted':k15.selected()['cap']},
           groups=[],methods=methods,status='incomplete')
    started=time.monotonic()
    try:
        with NativeCadClient(timeout_seconds=220)as c:
            for method in methods:
                scope[method](c,r)
                print(method,round(time.monotonic()-started,1),flush=True)
                save(path,r)
        for f in r['files'].values():read(f)
        r['unexpected']=[row['label']for g in r['groups']for row in g['native_boolean_ledger']
                         if row['empty_native_topology']!=g['expect_empty'][row['label']]]
        r['status']='findings' if r['unexpected'] else 'completed'
        assert not r['unexpected'],r['unexpected']
    except BaseException as exc:
        r['error']=repr(exc)[:420]
        raise
    finally:save(path,r)
if __name__=='__main__':run(sys.argv[1],sys.argv[2:],globals(),Path(__file__))
