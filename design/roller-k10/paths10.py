"""K10 native inspection. Fail with a preserved record on any unexpected result."""
from base10 import *
from axial7 import threads
from service7 import lift,sample
from play7 import play
sys.path.insert(0,str(K9))
from travel9 import supported

def release(c,r):
    g=Group(c,r,'Press fork, release and lock','key nut receiver coupon stub wheel-center tool')
    a=g.a
    g.clear('key/nut key/receiver key/coupon key/stub key/wheel-center')
    for sign in (-1,1):
        g.check('nut stop '+str(sign),g.transform('nut',angle=sign*3),'key',False,ctrl=True)
        g.check('post stop '+str(sign),g.transform('receiver',angle=sign*8),'key',False,ctrl=True)
        clip=a.box('Half catch '+str(sign),[-30,142,123 if sign>0 else 117],[10,4,6])
        hook=g.check('crop '+str(sign),'key',clip,False,ctrl=True)
        g.check('catch '+str(sign),g.transform(hook,x=1.5),'nut',False,ctrl=True)
    g.check('head stop',g.transform('key',x=-1),'nut',False,ctrl=True)
    g.check('rigid pull',g.transform('key',x=1.5),'nut',False,ctrl=True)
    swept=g.positive('blade sweep',a.box('Compressed stroke',[-29.1,142.4,118.95],[102,TH,8.1]))
    for k in ('nut','receiver','wheel-center','coupon','stub'):
        g.check('stroke '+k,swept,k)
    for k in ('nut','receiver'):
        g.check('fully out '+k,g.transform('key',x=STROKE),k)
        g.check('force entry '+k,g.transform('key',x=30 if k=='receiver' else 41),k,False,ctrl=True)
        g.check('port sag '+k,g.transform(swept,y=.4),k,False,ctrl=True)
    # 12 mm clear start, through the point where the tool bottoms on the nose, to handoff.
    cover=g.positive('fork sweep',a.box('Fork stroke',[-62.1,141.35,113.9],[41.7,5.3,18.2]))
    for t in (-12,PUSH):
        g.check('tool covered '+str(t),g.transform('tool',x=t),cover,op='cut')
    for k in ('nut','receiver','wheel-center','coupon','stub'):g.check('fork '+k,cover,k)
    g.check('fork open',g.transform('tool',x=-12),'key')
    g.check('fork closes','tool','key',False,ctrl=True)
    g.check('fork overrun',g.transform('tool',x=4.),'nut',False,ctrl=True)

def access(c,r):
    g=Group(c,r,'Installed release both sides','key tool wheel trim rim-ring tread_contact frame frame-coupon')
    a=g.a
    b=g.positive('reach',a.box('Whole push and pull',[-62.2,141.3,113.8],[141.1,5.4,18.4]))
    for k,t in [('key',0),('key',STROKE),('tool',-12),('tool',PUSH)]:
        g.check(k+' bound '+str(t),g.transform(k,x=t),b,op='cut')
    for k in ('wheel','rim-ring','tread_contact','frame','frame-coupon'):g.check('access '+k,b,k)
    for i in range(4):g.check('trim '+str(i),b,g.transform('trim',angle=90*i))
    g.check('other side',g.transform(b,flip=True),'frame')
    g.check('web control',g.transform(b,y=-2.2),'wheel',False,ctrl=True)
    spin=g.positive('spin',a.ring('Spin',60,0,142.2,145.8))
    g.check('inside spin','key',spin,op='cut')
    g.check('spin wheel',spin,'wheel')
    g.check('spin frame',spin,'frame')
    g.check('spin opposite',g.transform(spin,flip=True),'frame')
    g.check('too small','key',a.ring('Short bound',57,0,142.2,145.8),False,op='cut',ctrl=True)

def equivalence(c,r):
    g=Group(c,r,'Source changes and full coupon','receiver coupon nut old-nut old-receiver')
    a=g.a
    port=a.box('Port limits',[-24,142.09,118.79],[48,3.82,8.42])
    g.positive('port',port)
    for k in ('nut','receiver'):
        g.check(k+' subset',k,'old-'+k,op='cut')
        delta=g.check(k+' removed','old-'+k,k,False,op='cut',ctrl=True)
        if k=='receiver':
            outside=g.check('outside journal',delta,a.ring('Seat finish',35.02,33.28,89,124),False,op='cut',ctrl=True)
            delta=outside
        g.check(k+' confined',delta,port,op='cut')
    cut=g.check('true cut','receiver',a.ring('Coupon region',44,0,86,149),False,ctrl=True)
    g.check('coupon extra','coupon',cut,op='cut')
    g.check('coupon missing',cut,'coupon',op='cut')
    g.clear('coupon/nut')

def races(c,r):
    g=Group(c,r,'Smooth seat, one spacer','coupon bearing1 bearing2 inner wheel-center liner_contact receiver')
    a=g.a
    g.clear('coupon/bearing1 coupon/bearing2 coupon/inner bearing1/inner bearing2/inner bearing2/wheel-center coupon/liner_contact coupon/wheel-center')
    tool=g.positive('journal bore',a.ring('All bearing insertions',34.9,0,89,220))
    for k in ('bearing1','bearing2','inner'):g.check('slide '+k,tool,k)
    nose=g.check('shaft nose','receiver',a.ring('Ahead of shoulder',43,0,89,149),False,ctrl=True)
    g.check('bounded',nose,tool,op='cut')
    for i,(sign,end)in enumerate([(1,'coupon'),(-1,'wheel-center')],1):
        k='bearing'+str(i)
        g.check('stop '+k,g.transform(k,y=-sign*.10),end,False,ctrl=True)
        g.check('spacer '+k,g.transform(k,y=sign*.10),'inner',False,ctrl=True)
    for k,limit in [('inner',.20),('bearing1',.05),('bearing2',.05)]:
        for sign in (-1,1):
            g.check('free '+k+str(sign),g.transform(k,x=sign*(limit-.01)),'coupon')
            g.check('reject '+k+str(sign),g.transform(k,x=sign*(limit+.03)),'coupon',False,ctrl=True)

def run(file,methods):
    dest=D/(file+'.json')
    assert __debug__ and not dest.exists()
    files=refs10()|{'old-'+k:selected7()[k] for k in ('receiver','nut')}
    r=receipt(__file__)|dict(groups=[],files=files,inputs=[ref(p)for p in (D/'base10.py',K7/'base7.py',OUT/'final_check.py',K9/'travel9.py',K7/'play7.py',K7/'service7.py',K7/'axial7.py',D/'mount10.py')])
    try:
        import mount10
        with NativeCadClient(timeout_seconds=240)as c:
            for name in methods:
                method={f.__name__:f for f in (races,mount10.pocket,equivalence,sample,release,access,threads,mount10.drive,mount10.mount,lift,mount10.service,supported,play)}[name]
                method(c,r)
                save(dest,r)
        finish(r)
        for v in [*r['files'].values(),*r['inputs']]:read(v)
        r['unexpected']=[i['label']for g in r['groups']for i in g['native_boolean_ledger']if i['empty_native_topology']!=g['expect_empty'][i['label']]]
        r['status']='findings'if r['unexpected']else 'screen passed'
        print(r['status'],r['unexpected'],flush=True)
        if r['unexpected']:raise SystemExit(1)
    except Exception as e:
        r.update(status='incomplete',error=repr(e)[:550])
        raise
    finally:save(dest,r)

if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
