"""Unpowered K20. Filled bounds, physical fit limits and false-positive controls."""
from assembly20 import *
from service15 import drop
from fit15 import unit
from proof17 import access,seat

def path(c,r):
    g=Proof(c,r,'Free approach and centered vertical entry, no removable enclosure, wheel off, center on',
            'cap frame frame-coupon servo opposite donor cushion_contact receiver inner wheel-center bearing1 bearing2')
    a=g.a
    # The smallest shoulder through the entire shift is radius 25.2.
    # Open recesses in the bound are the INTERSECTION of their positions at all offsets.
    for stage,z,t in [('approach',12,4),('seat',0,0)]:
        p=a.box('Side walls '+stage,[-41.5,80.6,123+z],[83,46.9+t,160])
        a.bore(p,'End opening '+stage,50.4,80,133,z=123+z)
        if not t:
            a.bore(p,'Race relief',55.2,83,124.3)
        a.combine(p,a.box('Top web '+stage,[-21,95,144+z],[42,17+t,149]))
        a.combine(p,a.box('Neck '+stage,[-26,25,144+z],[52,56.6+t,149]))
        a.combine(p,a.box('Clamp '+stage,[-23,12,133.5+z],[46,14+t,160]))
        if not t:
            for x in (-34.5,34.5):
                # Use the smaller of the two sockets. It remains open throughout lift.
                a.combine(p,a.box(stage+' '+str(x),[x-3.65,97.85,122],[7.3,12.3,4.6]),'cut')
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
            g.check('no guide protection here',reject,'frame')
            low=g.transform('cap',y=4)
            a.move(low,[0,0,3.3])
            g.check('past guides but into race',low,'bearing1',False,ctrl=True)
            g.check('guides clear at 3.3',low,'frame')
    g.preserved()

def joint(c,r):
    g=Proof(c,r,'No screws or bearings needed to locate the lid','cap frame frame-coupon old top')
    a=g.a
    for name,x,y in [('x+',1,0),('x-',-1,0),('y+',0,1),('y-',0,-1)]:
        for off in (.14,.16):
            b=g.transform('cap',x=x*off,y=y*off)
            g.check('bare '+name+' '+str(off),b,'frame-coupon',off<.15,ctrl=off>.15)
    # The older lid has larger voids. All changed solids are local to the two pads.
    g.check('previous lid contained','top','cap',op='cut')
    g.check('frame contained','frame','old',op='cut')
    extra=g.check('filled entry and socket','cap','top',False,op='cut',ctrl=True)
    removed=g.check('unused height','old','frame',False,op='cut',ctrl=True)
    for side in (1,-1):
        x=side*34.5
        for obj,y0,z0,dy,dz in [(extra,93.34,123,16.82,16.41),(removed,98,125.19,12,13.82)]:
            box=a.box('Local '+str((side,obj)),[x-4,y0,z0],[8,dy,dz])
            if obj==extra:g.check('lid volume '+str(side),obj,box,False,ctrl=True)
            else:g.check('key volume '+str(side),obj,box,False,ctrl=True)
        land=a.box('Low boss '+str(side),[x-3.5,98,123],[7,12,2.2])
        g.check('full foot '+str(side),land,'frame-coupon',op='cut')
        a.move(land,[0,0,.1])
        g.check('bevel present '+str(side),land,'frame-coupon',False,op='cut',ctrl=True)
    half=g.transform('frame-coupon')
    other=g.transform(half,flip=True)
    g.check('half boundary',half,other)
    a.combine(half,other)
    g.positive('joined',half)
    g.check('all frame',half,'frame',op='cut')
    g.check('exact half','frame',half,op='cut')
    gauge=a.ring('Check straight lower saddle',55.18,0,75,146)
    g.positive('gauge',gauge)
    g.check('lower remains open',gauge,'frame')
    g.check('lower remains open right',g.transform(gauge,flip=True),'frame')
    for name,y0,y1 in [('inboard',83,93.3),('outboard',114,124.3)]:
        strip=a.box(name+' minimum roof',[-13,y0,150.6],[26,y1-y0,3.4])
        g.positive(name+' roof',strip)
        g.check(name+' fully covered',strip,'cap',op='cut')
        a.move(strip,[0,0,-.1])
        g.check(name+' thicker rejected',strip,'cap',False,op='cut',ctrl=True)
    g.preserved()

def sample(c,r):
    g=Proof(c,r,'Exact samples, side slot and shank','frame-coupon cap receiver bearing1 test-base test-lid journal')
    a=g.a
    for key,k,origin,size in [('test-base','frame-coupon',[28.2,80,109],[14,33,20]),
                             ('test-lid','cap',[28.2,80,122],[14,33,32]),
                             ('journal','receiver',[-21,83,102],[42,10,42])]:
        clip=a.box('Trim '+key,origin,size)
        piece=g.check('exact '+key,k,clip,False,ctrl=True)
        g.check(key+' excess',key,piece,op='cut')
        g.check(key+' missing',piece,key,op='cut')
    g.check('seat','test-lid','test-base')
    g.check('journal fits','journal','bearing1')
    g.check('overshift journal',g.transform('journal',x=.08),'bearing1',False,ctrl=True)
    for shift in (.14,.16):
        for axis in ('x','y'):
            g.check(axis+str(shift),g.transform('test-lid',**{axis:shift}),'test-base',shift<.15,ctrl=shift>.15)
    x,y,z,seat=STATIONS[2]
    entry=nut(a,'M4 test',x,y,seat)
    a.combine(entry,a.box('Entry sample',[x,y-3.5,seat-3.2],[60,7,3.2]))
    tool=cylinder_z(a,'Driver sample',4,z-19.2,210,x,y)
    a.combine(tool,cylinder_z(a,'Washer sample',9,z,220,x,y))
    for label,v in [('side',entry),('top',tool)]:
        g.positive(label,v)
        for k in ['test-lid','test-base']:g.check(label+' '+k,v,k)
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
    r=dict(runtime=BASE['runtime'],files=selected()|dict(top=BASE['files']['cap'],old=BASE['files']['frame'])|{k:v['step'] for k,v in load(D/'trial/build.json')['parts'].items()},
           source=ref(Path(__file__)),parents=[ref(K17/'proof17.py'),ref(K15/'service15.py'),ref(K15/'fit15.py'),ref(K19/'proof19.py')],
           model=info['model'],groups=[],status='started')
    try:
        with NativeCadClient(timeout_seconds=220)as c:
            dict(sample=sample,drop=drop,unit=unit,access=access,seat=seat,travel=path,joint=joint,neighbours=neighbours)[key](c,r)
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
