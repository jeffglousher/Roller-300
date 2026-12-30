"""Rigid service envelopes. Explicit positive controls and restored source metrics."""
from assembly21 import *
from service15 import drop
from proof20 import sample
def slide(c,r):
    g=Proof(c,r,'Pull 170 aft, shoe screws out, undocked, boot disconnected','frame cradle shoe pack band-96 band-54 boot servo opposite')
    a=g.a
    old=g.positive('K20',a.import_ref('K20',ROOT/BASE['files']['frame']['path']))
    g.check('old pack collision',old,'pack',False,ctrl=True)
    gauge=a.box('Release',[19,-21,41],[56,42,34])
    g.positive('plug clearance',gauge)
    g.check('plug too close in K20',gauge,old,False,ctrl=True)
    g.check('boot inside release','boot',gauge,op='cut')
    for k in 'frame cradle shoe pack'.split():g.check('C1 '+k,gauge,k)
    # Every constituent box spans the whole move and is monotonic to the rear face.
    q=a.box('Pack and front lip',[-298,-25,34],[320,50,46])
    for name,x,y,z,h in [('Feet',-23,42,34,3.2),('Rails and bands',-23,28.9,34,46.8),('Band tails',-44,28.9,33.2,1.8)]:
        a.combine(q,a.box(name,[-298,-y,z],[298+x,2*y,h]))
    g.positive('loaded travel',q)
    for k in 'shoe pack band-96 band-54'.split():
        g.check('loaded '+k,k,q,op='cut')
        g.check('withdrawn '+k,g.transform(k,x=-170),q,op='cut')
    for k in 'frame cradle servo opposite'.split():g.check('slide '+k,q,k)
    # S02 interface upper bounds. Leg region must start in front of the shoe.
    for s in (-1,1):
        v=a.box('Foot and post '+str(s),[-17,28 if s>0 else -40,34],[52.5,12,6])
        a.combine(v,a.box('Front upright '+str(s),[24,32 if s>0 else -44,39],[10,12,76.2]))
        for k,w in [('slide',q),('plug',gauge),('frame','frame'),('cradle','cradle')]:
            g.check(str(s)+' arm '+k,v,w)
    for label,x,y,z,hit in [('lift',0,0,2.1,'frame'),('side',0,1.1,0,'cradle'),('low',0,0,-.1,'cradle'),('dock',-170,0,0,'base')]:
        t=g.transform(q,x=x,y=y)
        if z:a.move(t,[0,0,z])
        if hit=='base':hit=a.import_ref('Dock in way',ROOT/r['files']['base']['path'])
        g.check('reject '+label,t,hit,False,ctrl=True)
    v=g.transform('pack')
    a.move(v,[0,0,1.99])
    g.check('1.99 high',v,'frame')
    a.move(v,[0,0,.02])
    g.check('2.01 high',v,'frame',False,ctrl=True)
    g.preserved()
def hardware(c,r):
    g=Proof(c,r,'Install nuts and lower tie before adding the shoe','frame cradle shoe pack band-96 band-54')
    a=g.a
    # Gauge cylinders are created at the origin then translated. Independent of source sketches.
    def rod(k,x,y,z0,z1,d):
        b=cylinder_z(a,k,d,z0,z1,0,0)
        a.move(b,[x,y,0])
        return b
    for x,y in POINTS:
        L=str((x,y))
        b=rod('M4 passage '+L,x,y,0,90.2,4)
        a.combine(b,rod('Washer passage '+L,x,y,0,71,9))
        g.positive('bolt '+L,b)
        for k in ['frame','cradle']:g.check(k+' '+L,b,k)
        g.check('reject old center '+L,g.transform(b,x=-x/11,y=y/49),'frame',False,ctrl=True)
        u=nut(a,'Entry end '+L,x,y,89.2)
        a.combine(u,a.box('Sweep '+L,[x if x>0 else x-43,y-3.5,86],[43,7,3.2]))
        g.positive('entry '+L,u)
        g.check('side nut '+L,u,'frame')
        g.check('entry high '+L,g.transform(u,y=.3),'frame',False,ctrl=True)
    for x,y in SHOE:
        L=str((x,y))
        b=rod('Socket '+L,x,y,-30,30,11)
        a.combine(b,rod('Shoe shank '+L,x,y,26,230,4))
        a.combine(b,rod('Shoe washer '+L,x,y,37.2,230,9))
        g.positive('shoe installation '+L,b)
        for k in 'frame cradle shoe pack band-96 band-54'.split():g.check('shoe fastener '+k+L,b,k)
        g.check('misaligned '+L,g.transform(b,y=.3),'shoe',False,ctrl=True)
    g.preserved()
def frame(c,r):
    g=Proof(c,r,'K20 seat preservation and direct half','frame old frame-coupon cap')
    a=g.a
    high=a.box('Above cuts',[-50,-130,90.61],[100,260,80])
    now=g.check('current upper','frame',high,False,ctrl=True)
    then=g.check('old upper','old',high,False,ctrl=True)
    g.check('upper retained',then,now,op='cut')
    g.check('upper excess',now,then,op='cut')
    q=g.transform('frame-coupon')
    q2=g.transform(q,flip=True)
    g.check('joint',q,q2)
    a.combine(q,q2)
    g.positive('joined',q)
    g.check('whole frame',q,'frame',op='cut')
    g.check('no missing half','frame',q,op='cut')
    for s in (-1,1):
        v=a.box('Floor '+str(s),[-10.6,31 if s>0 else -34,82],[21.2,3,2.85])
        g.check('ear floor '+str(s),v,'frame',op='cut')
        a.move(v,[0,0,.1])
        g.check('ear relief '+str(s),v,'frame',False,op='cut',ctrl=True)
    cslot=a.box('Wire floor',[-12,-6,82],[24,12,4])
    g.check('shelf',cslot,'frame',op='cut')
    g.preserved()
def run(k):
    dest=D/(k+'.json')
    assert __debug__ and not dest.exists() and runtime_receipt()==BASE['runtime']
    r=dict(runtime=BASE['runtime'],files=selected21()|{'old':BASE['files']['frame']}|{name:v['step']for name,v in load(K20/'trial/build.json')['parts'].items()},
           source=ref(Path(__file__)),inputs=[ref(K20/'proof20.py'),ref(K15/'service15.py')],groups=[],status='started')
    try:
        with NativeCadClient(timeout_seconds=230)as c:
            dict(slide=slide,hardware=hardware,frame=frame,drop=drop,sample=sample)[k](c,r)
        for v in r['files'].values():read(v)
        r['findings']=[x['label']for d in r['groups']for x in d['native_boolean_ledger']if x['empty_native_topology']!=d['expect_empty'][x['label']]]
        r['status']='findings' if r['findings']else'completed'
        print(k,r['status'],r['findings'],flush=True)
    except BaseException as e:
        r['error']=repr(e)[:350]
        raise
    finally:save(dest,r)
if __name__=='__main__':
    for k in sys.argv[1:]:run(k)
