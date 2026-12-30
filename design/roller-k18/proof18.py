"""Unpowered K18. Filled bounds, physical fit limits and false-positive controls."""
from assembly18 import *
from proof17 import access,seat,neighbours
from service15 import drop
from fit15 import unit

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
            a.combine(p,a.box('Top web',[-21,95,144],[42,17,149]))
        a.combine(p,a.box('Neck '+stage,[-26,25,144+z],[52,56.6+t,149]))
        a.combine(p,a.box('Clamp '+stage,[-23,12,133.5+z],[46,14+t,160]))
        for x in (-34.5,34.5):
            # Each socket exists in the whole region shown, from below to z139.4
            # seated, or 139.0 at the bottom of the entry step on the slide.
            top=139 if t else 139.4
            a.combine(p,a.box(stage+' '+str(x),[x-3.65,97.85,122],[7.3,12.3,top-122]),'cut')
        g.positive(stage,p)
        for dy in ([0,4] if t else [0]):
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
    g=Proof(c,r,'No screws or bearings needed to locate the lid','cap frame frame-coupon old top')
    a=g.a
    for name,x,y in [('x+',1,0),('x-',-1,0),('y+',0,1),('y-',0,-1)]:
        for off in (.14,.16):
            b=g.transform('cap',x=x*off,y=y*off)
            g.check('bare '+name+' '+str(off),b,'frame-coupon',off<.15,ctrl=off>.15)
    g.check('lid subtractive','cap','top',op='cut')
    g.check('base additive','old','frame',op='cut')
    half=g.transform('frame-coupon')
    other=g.transform(half,flip=True)
    g.check('half boundary',half,other)
    a.combine(half,other)
    g.positive('joined',half)
    g.check('all frame',half,'frame',op='cut')
    g.check('exact half','frame',half,op='cut')
    for s in [1,-1]:
        h=g.transform('frame-coupon',flip=s<0)
        g.check('lands '+str(s),g.transform('cap',flip=s<0),h)
    gauge=a.ring('Check straight lower saddle',55.18,0,75,146)
    g.positive('gauge',gauge)
    g.check('lower remains open',gauge,'frame')
    g.check('lower remains open right',g.transform(gauge,flip=True),'frame')
    g.preserved()

def run(key):
    dest=D/(key+'.json')
    assert __debug__ and not dest.exists() and runtime_receipt()==BASE['runtime']
    info=load(D/'final/views.json')
    assert info['files']==selected()
    r=dict(runtime=BASE['runtime'],files=selected()|dict(old=BASE['files']['frame'],top=BASE['files']['cap']),
           source=ref(Path(__file__)),parents=[ref(K17/'proof17.py'),ref(K15/'service15.py'),ref(K15/'fit15.py')],
           model=info['model'],groups=[],status='started')
    try:
        with NativeCadClient(timeout_seconds=220)as c:
            dict(path=path,joint=joint,access=access,seat=seat,neighbours=neighbours,drop=drop,unit=unit)[key](c,r)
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
