"""K22 fixed tray assembly and service, world mm. Rigid gauges only."""
from carrier22 import *
E=ROOT/'electronics/stack-01'
def arms():
    snapshot=load(E/'joint.json')
    assert snapshot['inputs']['frame']==files()['frame'] and not snapshot['cut_four_arm_bores']
    return {'left-arm':snapshot['geometry']['Arm 1']['file'],'right-arm':snapshot['geometry']['Arm -1']['file']}
def translation(c,r):
    g=Proof(c,r,'Remove gate, park boot, release straps, slide pack only','carrier frame pack boot base gate left-arm right-arm')
    a=g.a
    def box(k,x,y,z,w,d,h):
        return g.positive(k,a.box(k,[x,y,z],[w,d,h]))
    move=box('Pack sweep',-298,-25,36,317,50,44)
    g.check('start','pack',move,op='cut')
    g.check('end',g.transform('pack',x=-170),move,op='cut')
    for k in ('carrier','frame','left-arm','right-arm'):g.check('travel '+k,move,k)
    for k in ('base','gate'):g.check('blocked by '+k,move,k,False,ctrl=True)
    g.check('forward stop',g.transform('pack',x=.1),'carrier',False,ctrl=True)
    for s in (-1,1):
        for v in (.69,.71):
            g.check('shift '+str(s*v),g.transform(move,y=s*v),'carrier',v<.7,ctrl=True)
    for h in (1.99,2.01):
        m=g.transform(move)
        a.move(m,[0,0,h])
        g.check('height '+str(h),m,'frame',h<2,ctrl=True)
    plug=box('Plug access',19,-21,41,56,42,34)
    g.check('boot included','boot',plug,op='cut')
    for k in ('carrier','frame','pack','left-arm','right-arm'):g.check('release '+k,plug,k)
    for h in (1.99,2.01):
        m=g.transform(plug)
        a.move(m,[0,0,-h])
        g.check('lip drop '+str(h),m,'carrier',h<2,ctrl=True)
    # Gate is translated up only after removing both rear bolts.
    stop=a.box('Crossbar lift',[-135,-41,37.2],[6.2,82,240])
    for s in (-1,1):a.combine(stop,a.box('Gate ear '+str(s),[-130,29 if s>0 else -41,37.2],[26,12,240]))
    g.positive('gate lift',stop)
    g.check('gate contained','gate',stop,op='cut')
    for k in ('carrier','pack','frame'):g.check('gate service '+k,stop,k)
    g.check('gate blocks dock','base','gate',False,ctrl=True)
    for v in (.79,.81):g.check('gate arrest '+str(v),g.transform('pack',x=-v),'gate',v<.8,ctrl=True)
    g.preserved()
def straps(c,r):
    g=Proof(c,r,'Webbing feeds from below, closure accessed from above','carrier pack frame gate band-96 band-54')
    a=g.a
    for x in BANDS:
        k='band'+str(x)
        for name in ('carrier','pack','frame','gate'):g.check(k+' clears '+name,k,name)
        # A wider 11 x 1.6 flat tab and 20 x 22 access above the middle.
        for s in [-1,1]:
            m=a.box('Feed '+str((x,s)),[x-.5,s*30-.8,0],[11,1.6,185])
            g.positive('feed '+str((x,s)),m)
            for key in ('carrier','pack','gate','frame'):g.check('feed '+str((x,s))+key,m,key)
            g.check('feed obstruction '+str((x,s)),g.transform(m,y=.8*s),'carrier',False,ctrl=True)
        z=a.box('Grip '+str(x),[x-5,-11,80.8],[20,22,185])
        g.positive('grip '+k,z)
        for key in ('frame','carrier','gate','pack'):g.check('access '+k+key,z,key)
    g.preserved()
def mount(c,r):
    g=Proof(c,r,'S02 feet before frame, post driver and rear gate tools','carrier frame left-arm right-arm gate pack')
    a=g.a
    def pin(label,x,y,lo,hi,d):
        b=cylinder_z(a,label,d,lo,hi,0,0)
        a.move(b,[x,y,0])
        return b
    for k in ('left-arm','right-arm'):g.check('mount '+k,k,'carrier')
    for pts,kind in ((POINTS,'post'),(LEGS,'arm'),(GATE,'gate')):
        for x,y in pts:
            k=kind+str((x,y))
            if kind=='gate':
                m=pin(k,x,y,-10,30,11)
                a.combine(m,pin(k+' shaft',x,y,26,230,4))
                a.combine(m,pin(k+' washer',x,y,45.2,230,9))
                targets=['carrier','gate','pack','frame']
            else:
                seat,end=(71,90.2)if kind=='post'else(30,45.2)
                m=pin(k,x,y,-10,seat,9)
                a.combine(m,pin(k+' shaft',x,y,seat-.8,end,4))
                if kind=='arm':
                    # A plain nut must fit on the arm before the frame is lowered.
                    a.combine(m,nut(a,k+' nut',x,y,43.2))
                targets=['carrier','frame',('left-arm' if y>0 else 'right-arm')]
            g.positive(k,m)
            for t in targets:g.check(k+'/'+t,m,t)
            g.check(k+' displaced',g.transform(m,x=.3),'carrier',False,ctrl=True)
    g.preserved()
def run(k):
    dest=D/(k+'.json')
    assert __debug__ and not dest.exists() and runtime_receipt()==K['runtime']
    r=dict(runtime=K['runtime'],files=files()|arms(),script=ref(Path(__file__)),electrical=ref(E/'joint.json'),
           source=ref(D/'carrier/build.json'),groups=[],status='started')
    try:
        with NativeCadClient(timeout_seconds=240)as c:
            dict(translation=translation,straps=straps,mount=mount)[k](c,r)
        for v in r['files'].values():read(v)
        r['findings']=[x['label']for d in r['groups']for x in d['native_boolean_ledger']if x['empty_native_topology']!=d['expect_empty'][x['label']]]
        r['status']='findings'if r['findings']else'completed'
        print(k,r['status'],r['findings'],flush=True)
    except BaseException as e:
        r['error']=repr(e)[:480]
        raise
    finally:save(dest,r)
if __name__=='__main__':
    for k in sys.argv[1:]:run(k)
