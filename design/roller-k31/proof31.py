"""Targeted K31 native clearance and service tests. Preserve findings."""
from chassis31 import *
from fit15 import Proof
import inspect


def fit(c,r):
    g=Proof(c,r,'Installed base and lateral separation','base frame lid arch slot pack Left Right post0 post1 post2 post3')
    a=g.a
    # Additive construction with frozen drive seats.
    g.check('K30 wholly retained','frame','base',op='cut')
    delta=g.check('added plates','base','frame',False,op='cut',ctrl=True)
    g.positive('added material',delta)
    core=a.box('Common middle',[-160,-67,0],[320,134,245])
    g.positive('middle',core)
    g.check('no added material between ears',delta,core)
    for part in ('base','arch'):
        for t in ('lid','slot','pack','Left','Right','post0','post1','post2','post3'):
            g.check(part+' vs '+t,part,t)
    g.check('split','arch','base')
    g.check('left lid','base',g.transform('lid',flip=True))
    g.check('right arch','base',g.transform('arch',flip=True))
    for n in ('arch','lid'):
        copy=g.transform(n)
        a.move(copy,[0,0,-.25])
        g.check('reject low '+n,copy,'base',False,ctrl=True)
    travel=a.box('Battery removal',[-298,-25,36],[317,50,44])
    g.positive('extraction',travel)
    g.check('pack lies inside path','pack',travel,op='cut')
    g.check('extraction loose','base',travel)
    a.move(travel,[0,0,1.8])
    g.check('extraction above nominal','base',travel)
    a.move(travel,[0,0,.4])
    g.check('reject high pack','base',travel,False,ctrl=True)
    legacy=a.ring('Old continuous tube',160,152,-105,105)
    g.positive('tube',legacy)
    g.check('tube blocks extraction',legacy,'pack',False,ctrl=True)
    g.check('tube blocks carrier',legacy,'slot',False,ctrl=True)
    g.preserved()


def drive(c,r):
    g=Proof(c,r,'Full tire, wheel removal and driver access','base arch lid tread_contact saddle')
    a=g.a
    # Same rotationally invariant band union as K23. Bind the K23 source solids in verify.
    sweep=a.ring('Lock and front',50,0,124,228)
    for n,d,i,y in [('hub',104,0,129),('spokes',239,92,128.7),('rim',246,208,108.4)]:
        a.combine(sweep,a.ring(n,d,i,y,228))
    g.positive('spin and pull',sweep)
    g.check('tire within spin','tread_contact',sweep,op='cut')
    for n in ('base','arch','lid'):
        g.check('left '+n,sweep,n)
        g.check('right '+n,g.transform(sweep,flip=True),n if n=='base' else g.transform(n,flip=True))
    g.check('reject 2 inward',g.transform(sweep,y=-2),'lid',False,ctrl=True)
    for j,(x,y,z,_) in enumerate(h.STATIONS):
        bit=g.positive('tool '+str(j),cylinder_z(a,'tool '+str(j),9,z,270,x,y))
        for name in ('arch','lid','base'):
            g.check('tool '+str(j)+' '+name,bit,name)
        if y>110:
            g.check('outer row hits tire '+str(j),bit,'tread_contact',False,ctrl=True)
            g.check('other outer row hits tire '+str(j),g.transform(bit,flip=True),
                    g.transform('tread_contact',flip=True),False,ctrl=True)
        else:
            g.check('remaining driver '+str(j),bit,sweep)
    # Lid passage test. Lift the arch off before removing the K30 lid.
    bound=a.box('Upper exit',[-41.6,0,123],[83.2,128,115])
    g.positive('upper bound',bound)
    g.check('arch crosses lid exit',bound,'arch',False,ctrl=True)
    g.preserved()


def joints(c,r):
    g=Proof(c,r,'Four M4 arch joints and bearing nut entries','base arch strap lid')
    a=g.a
    for j,s in enumerate((-1,1)):
        x=X*s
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
    # An arch lifted purely in Z cannot touch the base above Z123.
    # Its undercut spans the entire lid and a full vertical corridor.
    zone=g.positive('lift zone',a.box('Upper half',[-95,66,123],[190,18,96]))
    g.check('arch in upper half','arch',zone,op='cut')
    g.check('base below lift',zone,'base')
    for n,x0,y0,dx,dy in [('face',-41.5,78.5,83,4),('ears',-41.5,67,83,11.5)]:
        volume=g.positive(n,a.box(n,[x0,y0,115],[dx,dy,39]))
        g.check(n+' above lid clear',volume,'arch')
    g.preserved()


def run(name):
    path=D/(name+'.json')
    assert not path.exists()
    files=sources()
    b=k.load(D/'parts/build.json')
    assert b['sources']==files
    files.update({n:t['step']for n,t in b['parts'].items()})
    r=dict(runtime=k.runtime_receipt(),files=files,model=b['model'],script=k.ref(Path(__file__)),
           group_code=k.ref(Path(inspect.getfile(Proof))),groups=[],status='started')
    try:
        with k.NativeCadClient(timeout_seconds=175) as c:
            original=c.call
            def exact(n,args):
                result=original(n,args)
                if n=='sketch_begin':
                    original('sketch_set_grid_snap',dict(enabled=False))
                return result
            c.call=exact
            dict(fit=fit,drive=drive,joints=joints)[name](c,r)
        for ref in [*files.values(),r['model'],r['script']]:
            k.read(ref)
        g,=r['groups']
        r['findings']=[row['label']for row in g['native_boolean_ledger']
                       if row['empty_native_topology'] != g['expect_empty'][row['label']]]
        r['status']='findings' if r['findings'] else 'completed'
        print(name,len(g['native_boolean_ledger']),r['status'],r['findings'],flush=True)
    except BaseException as e:
        r.update(status='failed',error=repr(e)[:400])
        raise
    finally:
        k.save(path,r)


if __name__=='__main__':
    for name in sys.argv[1:]:
        run(name)
