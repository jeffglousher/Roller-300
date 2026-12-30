"""Native K23 drive trial. Preserve prior sources, measure filled external sweeps."""
from plate23 import *

def roll(c,r):
    g=Proof(c,r,'One full wheel, coaxial pull and rotation against fixed parts',
            'wheel wheel-center trim liner_contact nut key rim-ring tread_contact frame frame-coupon cap saddle bearing2')
    a=g.a
    # Each radial band's interval runs to Y228. An installed solid inside the
    # union stays inside throughout any spin and outward travel through 70 mm.
    cover=a.ring('Lock and front',50,0,124,228)
    for name,d,di,y in [('hub',104,0,129),('spokes',239,92,128.7),('rim',246,208,108.4)]:
        a.combine(cover,a.ring(name,d,di,y,228))
    g.positive('filled stroke',cover)
    for k in ('wheel','wheel-center','trim','liner_contact','nut','key','rim-ring','tread_contact'):
        g.check('contains '+k,k,cover,op='cut')
        assert g.d['poses'][k]['bbox_max'][1]+70<228
    for k in ('frame','frame-coupon','cap','bearing2'):
        g.check('travel '+k,cover,k)
    g.check('opposite frame',g.transform(cover,flip=True),'frame')
    for i,(x,y,z,h) in enumerate(STATIONS[2:]):
        g.check('bolt '+str(i),cover,g.transform('saddle',x=x-35,y=y-87.65))
    g.check('overrun cap',g.transform(cover,y=-2),'cap',False,ctrl=True)
    g.check('overrun race',g.transform(cover,y=-.1),'bearing2',False,ctrl=True)
    # K20 release fork and split-pin whole reach from the outboard face.
    reach=g.positive('full fork stroke',a.box('Fork and blade',[-62.2,141.3,113.8],[141.1,5.4,18.4]))
    for k in ('wheel','rim-ring','trim','tread_contact','frame-coupon','cap'):
        g.check('reach '+k,reach,k)
    crop=g.check('center crop','wheel',a.ring('Cut',50,0,123,145),False,ctrl=True)
    g.check('match forward','wheel-center',crop,op='cut')
    g.check('match reverse',crop,'wheel-center',op='cut')
    g.preserved()

def rim(c,r):
    g=Proof(c,r,'Off vehicle tire seat, screw and nut installation through four bosses',
            'wheel rim-ring trim tread_contact tread')
    a=g.a
    g.clear('wheel/tread_contact wheel/rim-ring rim-ring/tread_contact rim-ring/tread')
    g.check('keys squeeze','wheel','tread',False,ctrl=True)
    sweep=a.ring('Tire path',246,242,110.05,181)
    a.repeats(sweep,a.box('Keys',[120.2,110.05,119.8],[1.1,70.95,6.4],math.pi/6),mode='join')
    g.positive('travel',sweep)
    g.check('contains seated tire','tread_contact',sweep,op='cut')
    g.check('slide',sweep,'wheel')
    n=a.nut('Access AF7',7,111.1,123,85,132.9)
    a.move(n,[0,0,0],math.radians(7.5))
    g.positive('nut entry',n)
    driver=a.ring('Screw',4,0,124,210,(111.1,123))
    a.combine(driver,a.ring('Head path',7,0,144,211,(111.1,123)))
    a.move(driver,[0,0,0],math.radians(7.5))
    g.positive('screw entry',driver)
    g.check('reject head',g.transform(driver,y=-.1),'rim-ring',False,ctrl=True)
    g.check('reject nut',g.transform(n,y=.1),'wheel',False,ctrl=True)
    for i in range(4):
        for k,v in [('nut',n),('screw',driver),('trim','trim')]:
            b=g.transform(v,90*i)
            for p in ('wheel','rim-ring','tread_contact'):g.check(str(i)+' '+k+' '+p,b,p)
    g.preserved()

def run(key):
    dest=D/(key+'.json')
    assert __debug__ and not dest.exists() and runtime_receipt()==K['runtime']
    r=dict(runtime=K['runtime'],files={k:K['files'][k]for k in BASE['files']},script=ref(Path(__file__)),
           source=ref(K21/'review/views.json'),model=K['model'],groups=[],status='started')
    try:
        with NativeCadClient(timeout_seconds=240)as c:dict(roll=roll,rim=rim)[key](c,r)
        for v in [*r['files'].values(),r['source'],r['model'],r['script']]:read(v)
        r['findings']=[x['label']for d in r['groups']for x in d['native_boolean_ledger']if x['empty_native_topology']!=d['expect_empty'][x['label']]]
        r['status']='findings'if r['findings']else'completed'
        print(key,r['status'],r['findings'],flush=True)
    except BaseException as e:
        r['error']=repr(e)[:480]
        raise
    finally:save(dest,r)
if __name__=='__main__':
    for k in sys.argv[1:]:run(k)
