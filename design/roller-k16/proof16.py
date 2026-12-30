"""Check K16 changes on the existing K15 base. Filled screw, nut and service paths."""
from roller16 import *
from fit15 import Proof
from paths_retry import surrounding

def access(c,r):
    for family,stations in [('servo',STATIONS[:2]),('bearing',STATIONS[2:])]:
        g=Proof(c,r,family+' screws and side nuts','cap frame frame-coupon')
        a=g.a
        x,y,z,seat=stations[0]
        entry=nut(a,'M4 flat',x,y,seat)
        a.combine(entry,a.box('M4 slot entry',[x,y-3.5,seat-3.2],[60,7,3.2]))
        tool=cylinder_z(a,'Shank',4,z-19.2,210,x,y)
        a.combine(tool,cylinder_z(a,'Washer and bit',9,z,220,x,y))
        g.positive('nut',entry)
        g.positive('drive',tool)
        g.check('wrong AF position',g.transform(entry,y=.45),'frame',False,ctrl=True)
        g.check('driver misaligned',g.transform(tool,x=.5),'cap',False,ctrl=True)
        for i,(xi,yi,zi,si) in enumerate(stations):
            assert abs(xi)==x and zi==z and si==seat
            t=g.transform(tool,x=xi-x,y=yi-y)
            n=g.transform(entry,y=yi-y)
            if xi<0:
                c.call('solid_move_copy',dict(body_ids=[n],copy=False,translation=dict(x=0,y=0,z=0),
                    rotation=[0,0,1,0],pivot=dict(x=0,y=yi,z=0)))
            for label,b in [('drive',t),('nut',n)]:
                l=label+' '+str(i)+' '
                for k in ['cap','frame','frame-coupon']:g.check(l+k,b,k)
                g.check(l+'right',g.transform(b,flip=True),'frame')
        g.preserved()

def seat(c,r):
    g=Proof(c,r,'Axial stops, bearing contacts, service positions','cap bearing1 bearing2 servo frame-coupon')
    a=g.a
    for label,lo,s in [('bearing1',83,-.1),('bearing2',114,.4)]:
        d=a.ring(label+' probe',55,35,lo+.01,lo+10.01)
        g.positive(label+' gauge',d)
        for delta in [.10,.13]:
            moved=g.transform(d)
            a.move(moved,[0,0,delta])
            g.check(label+' lift '+str(delta),moved,'cap',delta<.12,ctrl=delta>.12)
        for x in [.09,.12]:
            g.check(label+' lateral '+str(x),g.transform(d,x=x),'cap',x<.10,ctrl=x>.10)
        g.check(label+' axial free',g.transform(label,y=.30),'cap')
        hit=g.check(label+' beyond',g.transform(label,y=s),'cap',False,ctrl=True)
        mask=a.ring(label+' OD land',56,50.39,82,125)
        g.check(label+' outer only',hit,mask,op='cut')
    g.check('servo touching','servo','cap')
    high=g.transform('servo')
    a.move(high,[0,0,.1])
    g.check('servo 0.1 high',high,'cap',False,ctrl=True)
    for x in [-21,12]:
        shim=a.box('Spacer '+str(x),[x,13,133.2],[9,12,.30])
        a.zhole(shim,'Packing opening '+str(x),5,x+4.5,19,132,135)
        g.positive('packing '+str(x),shim)
        g.check('packing on bed '+str(x),shim,'frame-coupon')
        g.check('packing under clamp '+str(x),shim,'cap')
        a.move(shim,[0,0,.10])
        g.check('raised packing '+str(x),shim,'cap',False,ctrl=True)
    g.preserved()

def lift(c,r):
    # Fixed external bounds extruded upward, net of apertures invariant under lift.
    g=Proof(c,r,'Filled vertical approach. Wheel and upper enclosure off, hardware out.',
            'cap frame frame-coupon servo opposite donor cushion_contact receiver inner wheel-center bearing1 bearing2')
    a=g.a
    collar=a.box('Bearing travel',[-41.5,80.6,123],[83,46.9,160])
    a.bore(collar,'Ends',50.4,80,128)
    for name,lo,hi in [('A',83,94.5),('B',112.5,124.3)]:
        a.bore(collar,name+' float',55.2,lo,hi)
    # Between the races the cross tie extends to Z144. Bound this band
    # by retaining a full 21 mm radius instead of the end lip bore.
    filler=a.ring('Tie lower limit',51,42,94.5,112.5)
    a.combine(filler,a.box('Upper half',[-30,93,123],[60,22,60]),'intersect')
    a.combine(collar,filler)
    for s in [-1,1]:
        a.combine(collar,a.box('High rail '+str(s),[20 if s>0 else -30,38,135],[10,42.6,150]))
        a.combine(collar,a.box('Low rail '+str(s),[13 if s>0 else -30,25,135],[17,29,150]))
    a.combine(collar,a.box('Clamp',[-23,12,133.5],[46,14,160]))
    g.positive('bound',collar)
    g.check('covers lid','cap',collar,op='cut')
    for k in 'frame frame-coupon servo donor receiver inner wheel-center cushion_contact bearing1 bearing2'.split():
        g.check('approach '+k,collar,k)
    other=g.transform(collar,flip=True)
    for k in ['frame','opposite']:g.check('right '+k,other,k)
    for k,diam,lo,hi in [('socket',28.8,44.19,67.11),('body',41,56.9,83),('center',50,124.3,210),
            ('inner',40,93,114.3),('race A',55,83,93.3),('race B',55,114,124.3)]:
        g.check('turn '+k,collar,a.ring(k+' sweep',diam,0,lo,hi))
    g.check('rejection',g.transform(collar,x=.3),'bearing1',False,ctrl=True)
    g.preserved()

def neighbours(c,r):
    g=Proof(c,r,'K15 legacy references and wheel removal','cap frame')
    rev=g.transform('cap',flip=True)
    for k,raw in surrounding():
        p=import_part(g.q,k,raw)
        r.setdefault('surroundings',{})[k]=sha(raw)
        g.positive(k,p)
        g.check(k+' left','cap',p)
        g.check(k+' right',rev,p)
    a=g.a
    wheel=a.ring('Center and lock',41,0,124,228)
    for name,d,di,y in [('hub',104,0,129),('spokes',239,92,128.7),('rim',246,208,108.4)]:
        a.combine(wheel,a.ring(name,d,di,y,228))
    g.positive('wheel',wheel)
    g.check('wheel travel',wheel,'cap')
    g.check('wheel shifted',g.transform(wheel,y=-2),'cap',False,ctrl=True)
    g.preserved()

def run(key):
    dest=D/(key+'.json')
    assert __debug__ and not dest.exists() and runtime_receipt()==BASE['runtime']
    info=load(D/'roller/views.json')
    assert info['files']==selected()
    r=dict(runtime=BASE['runtime'],files=selected(),source=ref(Path(__file__)),model=info['model'],groups=[],status='started')
    try:
        with NativeCadClient(timeout_seconds=240)as c:
            dict(access=access,lift=lift,seat=seat,neighbours=neighbours)[key](c,r)
        for v in [*r['files'].values(),r['model']]:read(v)
        r['findings']=[x['label'] for g in r['groups'] for x in g['native_boolean_ledger'] if x['empty_native_topology']!=g['expect_empty'][x['label']]]
        r['status']='findings' if r['findings'] else 'completed'
        print(key,r['status'],r['findings'],flush=True)
    except BaseException as e:
        r['error']=repr(e)[:380]
        raise
    finally:save(dest,r)
if __name__=='__main__':
    for k in sys.argv[1:]:run(k)
