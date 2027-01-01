"""Native assembly probes. Use independent intersections and positive controls at each stage."""
from review32 import *

def lead(g,name,index):
    r=S05['routes'][name]
    p,q=r['waypoints_mm'][index-1:index+1]
    label=name+' '+str(index)
    i=cylinder(g.a,label,p,q,r['diameter'])
    m=g.sync()[i]
    assert all(math.dist(m[key],xyz)<.002 for key,xyz in zip(('bbox_min','bbox_max'),S05['poses'][label]))
    return g.positive(label,i)


def seats(c,r):
    g=prior.Proof(c,r,'Receiving clearances and stop faces','Carrier Pack Pad Backing Stop-1 Stop1')
    a=g.a
    g.check('seated','Pack','Carrier')
    for dx in (-1,.1):
        g.check('pack shift '+str(dx),g.transform('Pack',x=dx),'Carrier',dx<0,ctrl=dx>0)
    for sign in (-1,1):
        for offset in (.69,.71):
            g.check('guide '+str(sign*offset),g.transform('Pack',y=sign*offset),'Carrier',offset<.7,ctrl=offset>.7)
        stop='Stop'+str(sign)
        g.check('stop nominal '+stop,stop,'Carrier')
        g.check('stop forward '+stop,g.transform(stop,x=.1),'Carrier',False,ctrl=True)
        for x in (-11,11):
            t=str((x,sign))
            for tag,y,d,z0,z1,hit in [('Arm',34,4.4,29,35,False),('Post',49,4.4,70,83,False),
                                     ('Washer path',49,9,29,71,False),('Washer seat',49,9,70.2,71.1,True)]:
                b=g.positive(tag+t,cylinder_z(a,tag+t,d,z0,z1,x,sign*y))
                g.check('fit '+tag+t,b,'Carrier',not hit,ctrl=hit)
    g.check('pad against case','Pad','Pack')
    g.check('pad advance',g.transform('Pad',x=.1),'Pack',False,ctrl=True)
    g.check('pad clear of rails','Pad','Carrier')
    g.check('pad up to 1.4 toward right',g.transform('Pad',y=-1.4),'Carrier')
    # Move slightly past the stop plane to distinguish contact from lateral overlap.
    for sign in (-1,1):
        for dy in (1.4,1.6):
            g.check('pad side '+str(sign*dy),g.transform('Pad',y=sign*dy,x=.1),'Carrier',dy<1.5,ctrl=dy>1.5)
    g.preserved()


def service(c,r):
    g=prior.Proof(c,r,'Inert gauge removal and service access','Carrier Pack base lid Left Right Boot')
    a=g.a
    travel=g.positive('entire stroke',a.box('Withdrawal',[REAR-170,-25,36],[317,50,44]))
    g.check('pack inside','Pack',travel,op='cut')
    g.check('removed inside',g.transform('Pack',x=-170),travel,op='cut')
    fc=lead(g,'FC',5)
    for key in ('Carrier','base','Left','Right',fc):
        g.check('travel '+str(key),travel,key)
    g.check('FC clearance',fc,'Carrier')
    for j in (4,5):
        g.check('RUN '+str(j)+' carrier',lead(g,'RUN',j),'Carrier')
    a.move(travel,[0,0,1.8])
    g.check('high extraction',travel,'base')
    a.move(travel,[0,0,.4])
    g.check('too high',travel,'base',False,ctrl=True)
    grip=g.positive('plug release',a.box('Release',[FRONT,-21,41],[56,42,34]))
    for key in ('Carrier','base','Left','Right',fc):
        g.check('release '+str(key),grip,key)
    run=lead(g,'RUN',2)
    g.check('RUN clear',grip,run)
    g.check('unplugged boot',g.transform('Boot',x=26),grip,op='cut')
    g.check('boot start','Boot',grip,op='cut')
    a.move(grip,[0,-.6,0])
    g.check('RUN margin consumed',grip,run,False,ctrl=True)
    other=g.transform('lid',flip=True)
    for x in BANDS:
        for key,y,z,w in [('grip',-11,80.8,22),('near',29.2,0,1.6),('far',-30.8,0,1.6)]:
            label=key+str(x)
            width=20 if key=='grip'else 11
            obj=g.positive(label,a.box(label,[x-width/2,y,z],[width,w,185]))
            for part in ('base','lid',other,'Carrier'):
                g.check(label+' '+str(part),obj,part)
    g.preserved()


def attitude(c,r):
    g=prior.Proof(c,r,'Station and floor at matched pitch','Carrier Pack Pad Backing Stop-1 Stop1 Stand-1 Stand1 Wall')
    a=g.a
    ground=g.positive('floor',a.box('Floor',[-300,-160,-70],[560,320,70]))
    for angle in (-17.3,-17,-15,0,13,15):
        for part in ('Carrier','Pack'):
            copy=g.transform(part,angle=angle)
            hit=part=='Carrier' and angle==-17.3
            g.check(part+' pitch '+str(angle),copy,ground,not hit,ctrl=hit)
    for n in ('Pad','Backing','Stop-1','Stop1','Stand-1','Stand1'):
        g.check(n+' floor',g.transform(n,angle=TILT),ground)
    # The wedge's back face lands on a vertical wall in the tilted view.
    for s in ('Stand-1','Stand1'):
        g.check(s+' wall',s,'Wall')
        g.check(s+' recess',g.transform(s,x=-.1),'Wall',False,ctrl=True)
        g.check(s+' into back',g.transform(s,x=.1),'Backing',False,ctrl=True)
    g.preserved()


def run(name):
    src=stock()
    for key in ('base','lid','Left','Right'):
        src[key]=V['files'][key]
    path=D/(name+'.json')
    assert __debug__ and not path.exists()
    r=dict(files=src,script=k.ref(Path(__file__)),runtime=k.runtime_receipt(),groups=[],status='started')
    try:
        with k.NativeCadClient(timeout_seconds=180)as c:
            original=c.call
            def exact(n,args):
                result=original(n,args)
                if n=='sketch_begin':
                    original('sketch_set_grid_snap',dict(enabled=False))
                return result
            c.call=exact
            dict(seats=seats,service=service,attitude=attitude)[name](c,r)
        for ref in [*src.values(),r['script']]:
            k.read(ref)
        g,=r['groups']
        r['findings']=[row['label']for row in g['native_boolean_ledger']
                       if row['empty_native_topology']!=g['expect_empty'][row['label']]]
        r['status']='findings' if r['findings'] else 'completed'
        print(len(g['native_boolean_ledger']),r['status'],r['findings'],flush=True)
    except BaseException as e:
        r.update(status='failed',error=repr(e)[:360])
        raise
    finally:
        k.save(path,r)


if __name__=='__main__':
    for name in sys.argv[1:]:
        run(name)
