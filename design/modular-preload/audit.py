"""Independent native intersections, deliberate contacts and continuous axial covers."""
from selected import *

class Group:
    def __init__(self,c,r,name,keys):
        c.call('cad_new_project',{})
        print(name,flush=True)
        self.d=dict(name=name,native_boolean_ledger=[],expect_empty={},controls=[])
        r['groups'].append(self.d)
        self.a=Maker(c)
        self.q=Audit(c,self.d)
        self.q.metrics()
        self.ids={}
        for k in keys.split():
            v=r['files'][k]
            self.ids[k]=self.q.import_step(k,read(v),v)
        self.d['imports']=self.q.imports
        data=self.sync()
        self.d['poses']={k:data[b]for k,b in self.ids.items()}
        for k in self.ids:self.positive(k,k)

    def sync(self):
        p=self.q.metrics()
        self.a.ids=set(self.q.ids)
        return p

    def pick(self,k):return self.ids.get(k,k)

    def transform(self,k,angle=0,x=0,y=0,flip=False):
        self.sync()
        b=self.q.copy(self.pick(k),mirror=flip)
        self.a.ids=set(self.q.ids)
        if angle or x or y:self.a.move(b,[x,y,0],math.radians(angle))
        return b

    def check(self,name,u,v,empty=True,op='intersect',ctrl=False):
        self.sync()
        assert name not in self.d['expect_empty']
        row=self.q.boolean(self.pick(u),self.pick(v),op,name)
        self.d['expect_empty'][name]=empty
        self.a.ids=set(self.q.ids)
        if ctrl:self.d['controls'].append(row['id'])
        if row['empty_native_topology']!=empty:
            print('FINDING',name,str(row['result_metrics'])[:150],flush=True)
            assert not ctrl,name
        return row['scratch_body_id']

    def positive(self,name,k):
        self.check('positive '+name,k,k,False,ctrl=True)
        return k
    def clear(self,seq):
        for pair in seq.split():self.check(pair,*pair.split('/'))

def drive(c,r):
    g=Group(c,r,'Square contact and preload','donor cushion cushion_contact receiver axle liner liner_contact')
    g.clear('donor/cushion_contact cushion_contact/receiver donor/receiver donor/axle cushion_contact/axle receiver/axle liner_contact/receiver liner_contact/axle')
    g.check('intentional compression input', 'cushion','donor',False)
    g.check('intentional compression mouth','cushion','receiver',False)
    g.check('intentional compression well','liner','receiver',False)
    for theta in (-.1,.1):
        for u,v in [('donor','cushion_contact'),('cushion_contact','receiver'),('liner_contact','receiver')]:
            g.check('twist '+u+' '+str(theta),g.transform(u,theta),v,False)
    g.check('rigid backup input',g.transform('donor',8),'receiver',False,ctrl=True)
    a=g.a
    plug=g.positive('output profile',square(a,'Plug',8,1,78,89))
    g.check('output seated',plug,'liner_contact')
    g.check('intentional compression plug',plug,'liner',False)
    for theta in (-.1,.1):g.check('twist output '+str(theta),g.transform(plug,theta),'liner_contact',False)
    g.check('backup output',g.transform(plug,43),'receiver',False,ctrl=True)
    g.check('no early bottom',g.transform(plug,y=-.2),'receiver')
    g.check('positive bottom',g.transform(plug,y=-1.1),'receiver',False,ctrl=True)

def service(c,r):
    g=Group(c,r,'Both side engagement and service','donor receiver axle cushion_contact liner_contact cap bearing1 carrier')
    a=g.a
    g.clear('receiver/cap receiver/bearing1 receiver/carrier axle/cap axle/carrier')
    def cover(name,h):
        p=square(a,name,6,1+h,36,67.101)
        a.combine(p,a.ring(name+' shoulder',28.02+2*h,0,30,55.501))
        return g.positive(name,p)
    core=cover('aligned',0)
    g.check('input contained','donor',core,op='cut')
    wide=cover('offset',.35)
    g.check('all parallel offsets',core,wide,op='cut')
    for side in ('left','right'):
        def pick(b):return b if side=='left' else g.transform(b,flip=True)
        peg=pick(wide)
        for k in ('receiver','axle'):
            g.check(side+' rigid pull '+k,peg,pick(k))
        g.check(side+' seated pull nominal',pick(core),pick('cushion_contact'))
        g.check(side+' reject gross tilt substitute',pick(g.transform('donor',x=3)),pick('receiver'),False)
    head=g.positive('head corridor',a.hexagonal('Bolt entry',10,30,72.6))
    g.check('head passes',head,'receiver')
    g.check('shoulder stops',g.transform(head,y=.1),'receiver',False,ctrl=True)
    seat=g.positive('seat band',a.ring('Seat',9.6,7,72.61,73.21))
    g.check('seat backed',seat,'receiver',op='cut')
    key=g.positive('head flat',a.box('Flat',[-2,70.01,128.22],[4,2.58,1.25]))
    for j in range(6):
        g.check('head key '+str(j),g.transform(key,60*j),'receiver',op='cut')
    for k,center,start,end in [('cushion',6,25,64.5),('liner',8,78.5,128)]:
        profile=square(a,k,center,3.5,start,end)
        a.combine(profile,square(a,k+' opening',center,1,start-.1,end+.1),'cut')
        g.positive(k+' path',profile)
        g.check(k+' path contained',k+'_contact',profile,op='cut')
        g.check(k+' insertion',profile,'receiver')
        g.check(k+' over bolt',profile,'axle')

def output(c,r):
    g=Group(c,r,'One-piece wheel, support and clamp','wheel axle receiver liner_contact liner bearing1 bearing2 inner outer carrier cap')
    a=g.a
    g.clear('wheel/axle wheel/receiver wheel/liner_contact wheel/bearing1 wheel/bearing2 wheel/inner wheel/outer wheel/carrier wheel/cap')
    g.check('intentional wheel overlap','wheel','liner',False)
    for theta in [-.1,.1]:g.check('wheel engagement '+str(theta),g.transform('wheel',theta),'liner_contact',False)
    path=g.positive('bearing insertion',a.ring('35mm sweep',35,0,78,190))
    for k in ('bearing1','bearing2','inner','outer','carrier','cap'):
        g.check('journal vs '+k,path,k)
    box=a.box('Wheel clipping',[-131,77,0],[262,47,246])
    tip=g.check('inserted end','wheel',box,False,ctrl=True)
    g.check('all entering geometry bounded',tip,path,op='cut')
    for title,d,y in [('tool',18,139.6),('washer',12,138),('stem',6,38)]:
        env=g.positive(title,a.ring(title,d,0,y,211))
        g.check(title+' access',env,'wheel')
    g.check('axle end retention',g.transform('receiver',y=.3),'wheel',False)

def trim(c,r):
    g=Group(c,r,'Tread fit and service','wheel tread_contact tread rim-ring trim')
    a=g.a
    g.clear('wheel/tread_contact wheel/rim-ring rim-ring/tread_contact tread/rim-ring')
    g.check('key squeeze','tread','wheel',False)
    for theta in (-.1,.1):
        g.check('tread reversal '+str(theta),g.transform('tread_contact',theta),'wheel',False)
    sweep=a.ring('Tire travel',246,242,110.05,183.55)
    a.repeats(sweep,a.box('Teeth',[120.2,110.05,119.8],[1.1,73.5,6.4],math.pi/6),mode='join')
    g.positive('travel',sweep)
    g.check('contains tire','tread_contact',sweep,op='cut')
    g.check('tire slide',sweep,'wheel')
    nut=g.positive('nut',a.nut('Trim in',5.5,111,123,90,140.5))
    tool=g.positive('driver',a.ring('Trim driver',5.8,0,148.15,196,(111,123)))
    for i in range(6):
        p=g.transform('trim',60*i)
        for k in ('wheel','rim-ring'):g.check('trim '+str(i)+' '+k,p,k)
        g.check('nut '+str(i),g.transform(nut,60*i),'wheel')
        g.check('driver '+str(i),g.transform(tool,60*i),'rim-ring')

def sweep(c,r):
    g=Group(c,r,'Rotating envelopes','carrier cap capbolt')
    a=g.a
    for k,d,i,y,z in [('shoulder',41,8,124,130),('wheel web',104,8,130,143.7),
                     ('forks',239,92,128.7,143.7),('rim',246,208,108.4,148.3)]:
        shape=g.positive(k,a.ring(k,d,i,y,z))
        for item in ['carrier','cap','capbolt']:g.check(k+' vs '+item,shape,item)
    g.check('web foul control',g.transform(a.ring('Foul',104,8,130,143.7),y=-3),'carrier',False,ctrl=True)

def run(dest,names):
    assert __debug__ and not dest.exists()
    r=job(__file__)|dict(groups=[])
    try:
        with NativeCadClient(timeout_seconds=200) as c:
            for name in names:
                globals()[name](c,r)
                save(dest,r)
        confirm(r)
        r['unexpected']=[i['label']for g in r['groups']for i in g['native_boolean_ledger']if i['empty_native_topology']!=g['expect_empty'][i['label']]]
        r['status']='findings' if r['unexpected'] else 'screen passed'
        print(r['status'],r['unexpected'],flush=True)
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:600])
        raise
    finally:save(dest,r)
if __name__=='__main__':run(OUT/sys.argv[1],sys.argv[2:])
