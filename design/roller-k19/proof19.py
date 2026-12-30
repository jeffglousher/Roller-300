"""Unpowered K19. Filled bounds, physical fit limits and false-positive controls."""
from assembly19 import *
from proof17 import access,seat

def path(c,r):
    g=Proof(c,r,'Swept slide and entry, no removable enclosure, wheel off, center on',
            'cap frame frame-coupon servo opposite donor cushion_contact receiver inner wheel-center bearing1 bearing2')
    a=g.a
    # The smallest shoulder through the entire shift is radius 25.2.
    # Open recesses in the bound are the INTERSECTION of their positions at all offsets.
    for stage,z,t in [('slide',11.6,4),('seat',0,0)]:
        p=a.box('Side walls '+stage,[-41.5,80.6,123+z],[83,46.9+t,160])
        a.bore(p,'End opening '+stage,50.4,80,133,z=123+z)
        if not t:
            a.bore(p,'Race relief',55.2,83,124.3)
        a.combine(p,a.box('Top web '+stage,[-21,95,144+z],[42,17+t,149]))
        a.combine(p,a.box('Neck '+stage,[-26,25,144+z],[52,56.6+t,149]))
        a.combine(p,a.box('Clamp '+stage,[-23,12,133.5+z],[46,14+t,160]))
        for x in (-34.5,34.5):
            # Each socket exists in the whole region shown, from below to z139.4
            # seated, or 139.0 at the bottom of the entry step on the slide.
            top=139 if t else 139.4
            a.combine(p,a.box(stage+' '+str(x),[x-3.65,97.85,122],[7.3,12.3,top-122]),'cut')
        g.positive(stage,p)
        for dy in ([0,2,4] if t else [0]):
            b=g.transform('cap',y=dy)
            if z:a.move(b,[0,0,z])
            g.check(stage+' contains '+str(dy),b,p,op='cut')
        for k in 'frame frame-coupon servo donor receiver inner wheel-center cushion_contact bearing1 bearing2'.split():
            g.check(stage+' '+k,p,k)
        rev=g.transform(p,flip=True)
        for k in ('frame','opposite'):g.check(stage+' mirror '+k,rev,k)
        for k,d,lo,hi in [('donor',28.8,44.19,67.11),('hub',41,56.9,83),('center',50,124.3,210),
                         ('spacer',40,93,114.3),('A',55,83,93.3),('B',55,114,124.3)]:
            g.check(stage+' sweep '+k,p,a.ring(stage+' gauge '+k,d,0,lo,hi))
        if t:
            reject=g.transform('cap',y=4)
            a.move(reject,[0,0,10.5])
            g.check('early drop hits bearing',reject,'bearing1',False,ctrl=True)
            g.check('step prevents early drop',reject,'frame',False,ctrl=True)
    g.preserved()

def joint(c,r):
    g=Proof(c,r,'No screws or bearings needed to locate the lid','cap frame frame-coupon top')
    a=g.a
    for name,x,y in [('x+',1,0),('x-',-1,0),('y+',0,1),('y-',0,-1)]:
        for off in (.14,.16):
            b=g.transform('cap',x=x*off,y=y*off)
            g.check('bare '+name+' '+str(off),b,'frame-coupon',off<.15,ctrl=off>.15)
    # Verify unchanged lower interface and no missing material.
    g.check('prior lid contained','top','cap',op='cut')
    add=g.check('positive addition','cap','top',False,op='cut',ctrl=True)
    box=a.box('Upper slab',[-41.5,12,148],[83,115.5,6])
    g.positive('slab',box)
    g.check('only top changed',add,box,op='cut')
    for name,y0,y1 in [('inboard',83,93.3),('outboard',114,124.3)]:
        strip=a.box(name+' minimum roof',[-13,y0,150.6],[26,y1-y0,3.4])
        g.positive(name+' roof',strip)
        g.check(name+' fully covered',strip,'cap',op='cut')
        a.move(strip,[0,0,-.1])
        g.check(name+' thicker rejected',strip,'cap',False,op='cut',ctrl=True)
    g.preserved()

def neighbours(c,r):
    g=Proof(c,r,'Legacy envelope intersections and wheel removal','cap frame')
    rev=g.transform('cap',flip=True)
    for k,raw in surrounding():
        p=import_part(g.q,k,raw)
        r.setdefault('surroundings',{})[k]=sha(raw)
        g.positive(k,p)
        g.check(k+' left','cap',p,k!='tray',ctrl=k=='tray')
        g.check(k+' right',rev,p,k!='tray',ctrl=k=='tray')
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
    info=load(D/'final/views.json')
    assert info['files']==selected()
    r=dict(runtime=BASE['runtime'],files=selected()|dict(top=BASE['files']['cap']),
           source=ref(Path(__file__)),parents=[ref(K17/'proof17.py'),ref(K18/'travel18.py'),ref(K18/'proof18.py')],
           model=info['model'],groups=[],status='started')
    try:
        with NativeCadClient(timeout_seconds=220)as c:
            dict(access=access,seat=seat,travel=path,joint=joint,neighbours=neighbours)[key](c,r)
        for v in [*r['files'].values(),r['model']]:read(v)
        r['findings']=[x['label'] for g in r['groups'] for x in g['native_boolean_ledger'] if x['empty_native_topology']!=g['expect_empty'][x['label']]]
        r['status']='findings' if r['findings'] else 'completed'
        print(key,r['status'],r['findings'],flush=True)
    except BaseException as e:
        r['error']=repr(e)[:380]
        raise
    finally:save(dest,r)
if __name__=='__main__':
    for key in sys.argv[1:]:run(key)
