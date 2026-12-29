"""Installed native CAD only. Every check uses a new scratch copy."""
from k11 import *
from paths_retry import surrounding

def stop(c,r):
    g=Group(c,r,'Stop before bottoming','receiver frame frame-coupon donor servo opposite cushion_contact')
    a=g.a
    for flip,side in [(False,'L'),(True,'R')]:
        def hand(v):return g.transform(v,flip=True) if flip else g.pick(v)
        donor=hand('donor')
        sleeve=hand('cushion_contact')
        servo='opposite' if flip else 'servo'
        for t in [0,.36,.59,.61]:
            p=hand(g.transform('receiver',y=-t))
            label=side+' '+str(t)+' '
            g.check(label+'frame',p,'frame',t<.6)
            if not flip:g.check(label+'crop',p,'frame-coupon',t<.6)
            g.check(label+'servo',p,servo)
            g.check(label+'driver',p,donor)
            g.check(label+'TPU',p,sleeve)
            if t==.61:
                for s in (-1,1):
                    zone=a.box('Pad side '+side+str(s),[8.69 if s>0 else -19.71,48.45,67],[11.02,8.46,56.1])
                    bounded=g.check(label+'pad '+str(s),p,hand(zone),False,ctrl=True)
                    g.check(label+'actual pad '+str(s),bounded,'frame',False,ctrl=True)
        g.check(side+' donor/frame',donor,'frame')
        g.check(side+' servo/frame',servo,'frame')
        g.check(side+' cushion/frame',sleeve,'frame')
    for t in (.9,1.74,1.76):
        g.check('isolated fixed cushion '+str(t),g.transform('receiver',y=-t),'cushion_contact',t<1.75)
    g.check('donor/cushion','donor','cushion_contact')
    g.check('driver rotation control',g.transform('donor',angle=.25),'cushion_contact',False,ctrl=True)
    g.check('hub rotation control',g.transform('receiver',angle=-.25),'cushion_contact',False,ctrl=True)

def continuous(c,r):
    g=Group(c,r,'Aligned sweeps relative to the hub','receiver donor cushion_contact')
    a=g.a
    # The adapter is contained by a two-stage envelope that covers all
    # relative axial translations from undocked to 0.9 mm past nominal.
    core=square(a,'Swept drive',6,1.0,24,68.01)
    a.combine(core,a.ring('Shoulder',28.02,0,24,56.41))
    g.positive('input envelope',core)
    for t in [-14,-.45,0,.90]:
        g.check('donor enclosed '+str(t),g.transform('donor',y=t),core,op='cut')
    g.check('peg travel',core,'receiver')
    g.check('aligned peg through insert',core,'cushion_contact')
    # Solid exterior bounds check insertion and axial shift of an installed
    # TPU envelope with nominal redistribution only. No free-fit strain model.
    sleeve=square(a,'Insert sweep',6,3.5,35,66.61)
    g.positive('insert stroke',sleeve)
    g.check('insert into socket',sleeve,'receiver')
    for t in [-.45,0,.90]:
        g.check('insert enclosed '+str(t),g.transform('cushion_contact',y=t),sleeve,op='cut')
    for t in [-.9,.45]:
        g.check('carried insert vs driver '+str(t),g.transform('cushion_contact',y=t),'donor')
    g.check('insertion offset control',g.transform(sleeve,x=.3),'receiver',False,ctrl=True)
    g.check('overrun control',g.transform(core,y=2.0),'receiver',False,ctrl=True)

def routes(c,r):
    g=Group(c,r,'Vertical drop and rotation envelopes','receiver frame frame-coupon donor servo opposite cushion_contact bearing1 bearing2 inner')
    a=g.a
    def vertical(name,diam,y0,y1):
        solid=a.ring(name,diam,0,y0,y1)
        a.combine(solid,a.box('Up '+name,[-diam/2,y0,123],[diam,y1-y0,160]))
        return solid
    def test(name,body,members):
        g.positive(name,body)
        for k in members.split():g.check(name+' contains '+k,k,body,op='cut')
        for k in ['frame','frame-coupon']:g.check(name+' '+k,body,k)
        g.check(name+' opposite',g.transform(body,flip=True),'frame')
    v=a.box('Servo case',[-10.02,6.29,93],[20.04,41.52,183])
    a.combine(v,a.box('Motor ear',[-10.02,31,85.24],[20.04,2.71,193]))
    g.check('right servo inside',g.transform('opposite',flip=True),v,op='cut')
    test('case',v,'servo')
    test('input',vertical('Adapter and TPU',28.8,44.19,67.11),'donor cushion_contact')
    test('races',vertical('Races',62,89,124.30),'bearing1 bearing2 inner')
    hub=vertical('Hub',41,57.5,89.45)
    a.combine(hub,vertical('Journal',35,88.9,148.36))
    test('hub',hub,'receiver')
    # Full-diameter continuous ring envelope until just before inward stop.
    v=a.ring('All angles',41,0,56.91,89.45)
    a.combine(v,a.ring('Shaft zone',35,0,88.3,148.36))
    test('free spin',v,'receiver')
    g.check('positive overtravel',g.transform(v,y=-.04),'frame-coupon',False,ctrl=True)
    g.check('reject deeper',g.transform(v,y=-.02),'frame',False,ctrl=True)
    g.check('lateral allowance',g.transform(v,x=.5),'frame')

def delta(c,r):
    g=Group(c,r,'Production cut and retained interfaces','receiver prior-hub frame frame-coupon prior-frame')
    a=g.a
    half=g.transform('frame-coupon')
    other=g.transform(half,flip=True)
    g.check('separate halves',half,other)
    a.combine(half,other)
    g.positive('combined',half)
    g.check('no excess',half,'frame',op='cut')
    g.check('no missing','frame',half,op='cut')
    g.check('frame additive only','prior-frame','frame',op='cut')
    added=g.check('pads','frame','prior-frame',False,op='cut',ctrl=True)
    for i in (-1,1):
        t=a.box('Keepout '+str(i),[-20,48.49 if i>0 else -56.91,66.99],[40,8.42,56.02])
        g.positive('zone '+str(i),t)
        added=g.check('one side '+str(i),added,t,i==1,op='cut')
    for k,raw in surrounding():
        v=import_part(g.q,k,raw)
        r.setdefault('surroundings',{})[k]=sha(raw)
        g.positive(k,v)
        g.check('frame vs '+k,'frame',v)
    g.check('input removal only','receiver','prior-hub',op='cut')
    for k,prior in [('prior-hub','receiver')]:
        changed=g.check('delta '+k,k,prior,False,op='cut',ctrl=True)
        g.check('all before shoulder '+k,changed,a.ring('Input side',42,0,55,78),op='cut')

def run(name):
    dest=D/(name+'.json')
    assert __debug__ and not dest.exists()
    files=selected()|{'prior-frame':selected10()['frame'],'prior-hub':selected10()['receiver']}
    r=dict(runtime=runtime_receipt(),files=files,groups=[],script=ref(Path(__file__)),base=ref(D/'k11.py'),status='incomplete')
    assert r['runtime']==load(D/'final/build.json')['runtime']
    try:
        with NativeCadClient(timeout_seconds=175)as c:
            for method in sys.argv[2:]:
                globals()[method](c,r)
                save(dest,r)
        for f in files.values():read(f)
        r['unexpected']=[o['label']for x in r['groups'] for o in x['native_boolean_ledger']
                         if o['empty_native_topology']!=x['expect_empty'][o['label']]]
        r['status']='findings' if r['unexpected'] else 'completed'
        print(r['status'],r['unexpected'],flush=True)
        assert not r['unexpected']
    except BaseException as e:
        r['error']=repr(e)[:540]
        raise
    finally:save(dest,r)
if __name__=='__main__':run(sys.argv[1])
