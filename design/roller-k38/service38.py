"""Native containment proofs and service corridors. All gauges in installed coordinates."""
from assembly38 import *
from fit15 import Proof
from proof17 import cylinder_z
from chassis38 import toe
import inspect
import proof31


def stock():
    data=k.load(D.parent/'roller-k30/closure.json')['files']|k.load(D.parent/'roller-k31/drive.json')['files']
    base,lid,arch=inputs().values()
    data.update(base=base,arch=arch,lid=lid,cap=lid,frame=base)
    v=k.load(F/'views.json')
    doc=k.native(v['model'])
    for i,n in [(1,'servo'),(2,'opposite'),(3,'donor'),(5,'receiver'),(7,'cushion_contact'),
                (11,'inner'),(13,'bearing1'),(15,'bearing2'),(19,'tread_contact'),(31,'base'),
                (32,'lid'),(36,'strap'),(55,'arch')]:
        assert k.read(data[n])==base64.b64decode(doc['body_features'][i-1]['data_base64']),n
    return data


def witness(c,r):
    # Use exact Common for the free poses. At interference, a nonzero box
    # contained in both solids proves penetration without meshing a thin lens.
    for hand in (1,-1):
        g=Proof(c,r,'Race witnesses '+str(hand),'base lid bearing1 bearing2')
        a=g.a
        lid=g.transform('lid',flip=True) if hand<0 else 'lid'
        for n,y0 in [('bearing1',84),('bearing2',115)]:
            y=y0 if hand>0 else -y0-8
            ring=g.transform(n,flip=True) if hand<0 else n
            for label,x,z,corner,size in [
                ('down',0,-.10,[19.444,y,103.477],[.014,8,.014]),
                ('up',0,.10,[-.16,y,150.55],[.32,8,.03]),
                ('positive X',.10,0,[27.55,y,122.6],[.025,8,.3]),
                ('negative X',-.10,0,[-27.575,y,122.6],[.025,8,.3])]:
                key=n+' '+label
                t=g.transform(ring,x=x)
                if z:
                    a.move(t,[0,0,z])
                box=g.positive(key,a.box(key,corner,size))
                g.check(key+' in moved steel',box,t,op='cut')
                g.check(key+' in housing',box,lid if z>0 else 'base',op='cut')
                g.check(key+' outside centered steel',box,ring)
                if label=='down':
                    a.move(t,[0,0,-.03])
                    g.check(key+' also blocked at -0.13',box,t,op='cut')
        g.preserved()


def lift(c,r):
    g=Proof(c,r,'Straight arch extraction after wheel and arch screws','base arch lid')
    a=g.a
    # The arch above Z123 cannot hit the lower. At and below the split,
    # the feet are contained by upward-opening prisms with vertical back walls.
    # Extruding the top section upward covers the complete 110 mm lift.
    high=a.box('Plate corridor',[-94,67,123],[188,15.5,204])
    a.combine(high,a.box('Opening',[-42.5,66,122],[85,18,33]),'cut')
    for s in (-1,1):
        t=toe(a,s,False)
        a.combine(high,t)
    g.positive('filled arch lift',high)
    g.check('contains arch','arch',high,op='cut')
    g.check('contains last pose',a.placed(g.transform('arch'),[0,0,110]),high,op='cut')
    for flipped in (False,True):
        swept=g.transform(high,flip=flipped)
        local=g.transform('lid',flip=flipped)
        for n,m in [('base','base'),('other arch',g.transform('arch',flip=not flipped)),
                    ('other lid',g.transform('lid',flip=not flipped)),('lid',local)]:
            g.check(str(flipped)+' lift vs '+n,swept,m)
        g.check('wrong alignment '+str(flipped),g.transform(swept,x=.35),'base',False,ctrl=True)
    g.preserved()


def axles(c,r):
    g=Proof(c,r,'Both race strokes and vertical entry','base lid bearing1 bearing2 receiver inner')
    a=g.a
    for n,lo,hi in [('bearing1',83.,93.30),('bearing2',114.,124.30)]:
        annulus=g.positive(n+' through float',a.ring(n+' plus float',55,35,lo,hi))
        g.check(n+' nominal',n,annulus,op='cut')
        g.check(n+' outward',g.transform(n,y=.30),annulus,op='cut')
        drop=a.ring(n+' filled',55,0,lo,hi)
        a.combine(drop,a.box(n+' descent',[-27.5,lo,123],[55,hi-lo,100]))
        g.positive(n+' descent',drop)
        g.check(n+' includes float',annulus,drop,op='cut')
        for s in (False,True):
            g.check(n+' vertical '+str(s),g.transform(drop,flip=s),'base')
            g.check(n+' no axial lip '+str(s),g.transform(annulus,flip=s),g.transform('lid',flip=s))
            g.check(n+' shoulder '+str(s),g.transform(drop,flip=s,y=(1 if s else -1)*(.1 if lo==83 else -.1)),
                    'base',False,ctrl=True)
    g.preserved()


def lidpath(c,r):
    g=Proof(c,r,'Lid sweep, arches and wheels removed',
            'base lid bearing1 bearing2 receiver inner servo opposite donor cushion_contact')
    a=g.a
    # Solid above every local underside, preserving the actual K38 crown.
    sweep=g.transform('lid')
    a.combine(sweep,a.box('Bearing rise',[-41.5,79.8,151],[83,47.7,130]))
    a.combine(sweep,a.box('Coupler rise',[-31,56.9,149],[62,22.9,132]))
    a.combine(sweep,a.box('Servo rise',[-25.5,.4,149],[51,56.5,132]))
    a.combine(sweep,a.box('Lead clearance',[-12,-1,122],[24,7,170]),'cut')
    # Fill from the washer seat down to the first continuous shell around
    # each hole. No material can enter the through-hole below that level.
    for j,(x,y,z,_) in enumerate(h.STATIONS):
        a.combine(sweep,cylinder_z(a,'Access '+str(j),10.6,z-.41,160,x,y))
    g.positive('sweep',sweep)
    g.check('starts here','lid',sweep,op='cut')
    last=g.transform('lid')
    a.move(last,[0,0,110])
    g.check('ends here',last,sweep,op='cut')
    for s in (False,True):
        t=g.transform(sweep,flip=s)
        g.check('lower '+str(s),t,'base')
        g.check('servo '+str(s),t,'opposite' if s else 'servo')
        g.check('other lid '+str(s),t,g.transform('lid',flip=not s))
        for n in ('bearing1','bearing2','receiver','inner','donor','cushion_contact'):
            g.check(n+' '+str(s),t,g.transform(n,flip=s))
        g.check('offset '+str(s),g.transform(t,x=.3),'base',False,ctrl=True)
    g.preserved()


def access(c,r):
    g=Proof(c,r,'Four M4 arch joints and bearing nut entries','base arch strap lid')
    a=g.a
    Y=73
    for j,s in enumerate((-1,1)):
        x=66*s
        tool=cylinder_z(a,'cap driver '+str(j),9,133,270,x,Y)
        a.combine(tool,cylinder_z(a,'clear shank '+str(j),4,113.8,142,x,Y))
        g.positive('new tool '+str(j),tool)
        screw=g.transform('strap',x=x-18.5,y=Y-19)
        a.move(screw,[0,0,.2])
        entry=h.nut(a,'arch nut '+str(j),x,Y,118.6)
        a.combine(entry,a.box('nut lateral '+str(j),[min(x,x+55*s),Y-3.5,115.4],[55,7,3.2]))
        g.positive('entry '+str(j),entry)
        for label,obj in [('tool',tool),('hardware',screw),('nut',entry)]:
            for n in ('arch','base','lid'):
                g.check(str(j)+' '+label+' '+n,obj,n)
            g.check(str(j)+' other '+label,g.transform(obj,flip=True),'base')
        g.check('misalignment '+str(j),g.transform(tool,x=.5),'arch',False,ctrl=True)
        g.check('nut overshoot '+str(j),g.transform(entry,y=.5),'base',False,ctrl=True)
    for j,(x,y,z,seat) in enumerate(h.STATIONS):
        entry=h.nut(a,'original nut '+str(j),x,y,seat)
        a.combine(entry,a.box('side entry '+str(j),[x if x>0 else x-100,y-3.5,seat-3.2],[100,7,3.2]))
        g.positive('original nut '+str(j),entry)
        g.check('K30 nut '+str(j),entry,'base')
        g.check('K30 nut other '+str(j),g.transform(entry,flip=True),'base')
    g.preserved()


def run(job):
    fn={'witness':witness,'lift':lift,'axles':axles,'lidpath':lidpath,
        'wheel':proof31.drive,'access':access}[job]
    path=F/(job+'.json')
    assert not path.exists()
    v=k.load(F/'views.json')
    files=stock()
    rec=dict(script=k.ref(Path(__file__)),method=k.ref(Path(inspect.getfile(fn))),
             model=v['model'],runtime=k.runtime_receipt(),files=files,groups=[],status='started')
    try:
        assert rec['runtime']==v['runtime']
        with k.NativeCadClient(timeout_seconds=210)as c:
            raw=c.call
            def exact(name,args):
                result=raw(name,args)
                if name=='sketch_begin':
                    raw('sketch_set_grid_snap',dict(enabled=False))
                return result
            c.call=exact
            fn(c,rec)
        assert files==stock()
        k.read(rec['model'])
        for group in rec['groups']:
            assert group['source_metrics_preserved']
            for item in group['imports']:
                k.read(item['file'])
        rows=[t for g in rec['groups']for t in g['native_boolean_ledger']]
        for t in rows:
            assert t['empty_native_topology']==(t['result_metrics']['triangle_count']==0)==(t['result_metrics']['vertex_count']==0)
        rec['findings']=[t['label']for g in rec['groups']for t in g['native_boolean_ledger']
                         if t['empty_native_topology']!=g['expect_empty'][t['label']]]
        print(job,len(rows),rec['findings'],flush=True)
        rec['status']='findings' if rec['findings'] else 'completed'
    except BaseException as e:
        rec.update(status='failed',error=repr(e)[:350])
        raise
    finally:
        k.save(path,rec)


if __name__=='__main__':
    for job in sys.argv[1:]:
        run(job)
