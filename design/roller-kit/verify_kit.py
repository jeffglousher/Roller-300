"""Independent assembly checks for short kit bolts and side nut loading."""
from kit import *
from paths_retry import surrounding

def installed(*studies):
    s=m5.selected()
    for k in ('M4','M5'):del s[k]
    for name in ('mounts','half',*studies):
        d=load(K/name/'build.json')
        assert d['status']=='replayed'
        s.update({k:v['step']for k,v in d['parts'].items()})
    return s

def common(c,r):
    g=Group(c,r,'Production and half','frame frame-coupon servo servo-keeper opposite keeper-in keeper-out bearing1 bearing2 receiver wheel-center')
    g.clear('frame/servo frame/opposite frame/servo-keeper frame/keeper-in frame/keeper-out servo/servo-keeper frame/bearing1 frame/bearing2 frame/receiver frame/wheel-center keeper-in/bearing1 keeper-out/bearing2')
    b=g.transform('frame-coupon')
    other=g.transform('frame-coupon',flip=True)
    g.check('disjoint',b,other)
    g.a.combine(b,other)
    g.positive('both',b)
    g.check('missing','frame',b,op='cut')
    g.check('excess',b,'frame',op='cut')
    for k in ('servo','bearing1','servo-keeper'):
        b=g.transform(k)
        g.a.move(b,[0,0,-.2])
        g.check('reject lowered '+k,b,'frame' if k!='servo-keeper'else 'servo',False,ctrl=True)
    g.check('float available',g.transform('bearing2',y=.3),'frame')
    g.check('reject excess float',g.transform('bearing2',y=.4),'frame',False,ctrl=True)

def load_slots(c,r):
    for key,(x,y,z,t,roof)in stations.items():
        motor=key=='strap'
        g=Group(c,r,'Side load '+key,'frame frame-coupon '+key+' '+('servo-keeper servo' if motor else 'keeper-in keeper-out bearing1 bearing2'))
        a=g.a
        # From the open side, the nut travels between the flats in the slot.
        # Actual hex including its entire leading half, then the swept rectangle.
        entry=nut(a,'AF7 leading end',x,y,roof)
        a.combine(entry,a.box('X translation',[x,y-3.5,roof-3.2],[60,7,3.2]))
        g.positive('nut path',entry)
        g.check('negative depth control',g.transform(entry,x=-.5),'frame',False,ctrl=True)
        g.check('wrong flats',g.transform(entry,y=.4),'frame',False,ctrl=True)
        low=g.transform(entry)
        a.move(low,[0,0,-.6])
        g.check('nut on slot floor',low,'frame')
        upper=cylinder_z(a,'M4 shank',4,t-19.2,200,x,y)
        a.combine(upper,cylinder_z(a,'Head washer and tool',9,t,210,x,y))
        g.positive('bolt path',upper)
        g.check('misaligned bolt',g.transform(upper,x=.45),'frame',False,ctrl=True)
        for i,(xi,yi)in enumerate(locations(key)):
            axis=g.transform(key,x=xi-x,y=yi-y)
            ins=g.transform(upper,x=xi-x,y=yi-y)
            tool=g.transform(entry,y=yi-y)
            if xi<0:
                a.c.call('solid_move_copy',dict(body_ids=[tool],copy=False,translation=dict(x=0,y=0,z=0),
                       rotation=[0,0,1,0],pivot=dict(x=0,y=yi,z=0)))
            for m,v in [('bolt',axis),('nut entry',tool),('top entry',ins)]:
                label=str(i)+' '+m+' '
                g.check(label+'full',v,'frame')
                g.check(label+'mirror',g.transform(v,flip=True),'frame')
                g.check(label+'half',v,'frame-coupon')
                for u in (('servo','servo-keeper')if motor else ('keeper-in' if i<2 else 'keeper-out','bearing1'if i<2 else 'bearing2')):
                    g.check(label+u,v,u)

def clear(c,r):
    g=Group(c,r,'Chassis references and service covers','frame servo-keeper keeper-in keeper-out strap saddle')
    r['references']={}
    for k,raw in surrounding():
        g.ids[k]=import_part(g.q,k,raw)
        r['references'][k]=dict(sha256=sha(raw))
        g.positive(k,k)
    for k in r['references']:g.check('frame vs '+k,'frame',k)
    for k in ('servo-keeper','keeper-in','keeper-out','strap','saddle'):
        for i,(xi,yi)in enumerate(locations(k)if k in stations else [(0,0)]):
            b=g.transform(k,x=xi-stations[k][0],y=yi-stations[k][1])if i else k
            for side,v in [('L',b),('R',g.transform(b,flip=True))]:
                for j in r['references']:g.check(side+k+str(i)+' vs '+j,v,j)

def probe(dest,methods,studies=()):
    assert __debug__ and not dest.exists()
    paths=[Path(sys.argv[0]).resolve(),K/'kit.py',C/'register.json',C/'M5/views.json',OUT/'final_check.py']
    r=receipt(__file__)|dict(groups=[],files=installed(*studies),inputs=[ref(p)for p in paths])
    try:
        with NativeCadClient(timeout_seconds=230)as c:
            for test in methods:
                test(c,r)
                save(dest,r)
        finish(r)
        assert r['files']==installed(*studies)
        for v in [*r['files'].values(),*r['inputs']]:read(v)
        r['unexpected']=[i['label']for g in r['groups']for i in g['native_boolean_ledger']if i['empty_native_topology']!=g['expect_empty'][i['label']]]
        r['status']='findings'if r['unexpected']else 'screen passed'
        print(r['status'],r['unexpected'],flush=True)
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:490])
        raise
    finally:save(dest,r)

if __name__=='__main__':probe(K/sys.argv[1],[globals()[v]for v in sys.argv[2:]])
