"""K9 direct checks of the bearing seats and both sets of axial stops."""
from base9 import *
def shape(c,r):
    g=Group(c,r,'Shaft, coupons and invariants','receiver original gauge')
    a=g.a
    # Stronger than a box comparison. The new drive is a subset of the old one.
    g.check('no added material','receiver','original',op='cut')
    diff=g.check('material removed','original','receiver',False,op='cut',ctrl=True)
    zone=g.positive('bearing region',a.ring('Only inside seats',35.2,32.9,89,124))
    g.check('confined to seats',diff,zone,op='cut')
    slab=g.positive('cut window',a.ring('Gauge crop',43,0,86,124))
    cut=g.check('actual end','receiver',slab,False,ctrl=True)
    g.check('coupon extra','gauge',cut,op='cut')
    g.check('coupon missing',cut,'gauge',op='cut')
    # Gauge shoulder and two bands. Nominal OD is limited by a circular envelope.
    nose=g.check('ahead','receiver',a.ring('All ahead',45,0,89,160),False,ctrl=True)
    stroke=g.positive('through bore',a.ring('Moving shaft',35,0,89,210))
    g.check('bounded',nose,stroke,op='cut')
    for y in (95,117):
        ring=a.ring('Small bore '+str(y),40,34.96,y,y+1)
        g.check('undersized '+str(y),ring,'gauge',False,ctrl=True)
    for y,od in [(89,34.6),(104,35.01),(123.8,33.5)]:
        ring=a.ring('Entry '+str(y),40,od,y,y+.1)
        g.positive('entry tool '+str(y),ring)
        g.check('entry '+str(y),ring,'gauge')

def races(c,r):
    g=Group(c,r,'Bearing motion and axial capture','gauge bearing1 bearing2 inner outer wheel-center')
    a=g.a
    g.clear('gauge/bearing1 gauge/bearing2 gauge/inner gauge/outer inner/outer bearing1/inner bearing1/outer bearing2/inner bearing2/outer bearing2/wheel-center')
    tool=g.positive('stroke',a.ring('All bearing insertions',35,0,89,210))
    for k in ['bearing1','bearing2','inner','outer']:
        g.check('slide '+k,tool,k)
    for j,sgn in [(1,1),(2,-1)]:
        k='bearing'+str(j)
        end='gauge' if j==1 else 'wheel-center'
        g.check('inner stop '+k,g.transform(k,y=-sgn*.10),end,False,ctrl=True)
        inward=g.transform(k,y=sgn*.10)
        for name in ('inner','outer'):
            g.check('spacer stop '+name+k,inward,name,False,ctrl=True)
    for sign in (-1,1):
        g.check('pilot pass '+str(sign),g.transform('inner',x=.14*sign),'gauge')
        g.check('pilot stop '+str(sign),g.transform('inner',x=.20*sign),'gauge',False,ctrl=True)
    for k in ('bearing1','bearing2'):
        for sign in (-1,1):
            g.check('offset '+k+str(sign),g.transform(k,x=.10*sign),'gauge',False,ctrl=True)

def pocket(c,r):
    g=Group(c,r,'Both lips and full pocket travel','bearing1 bearing2 outer keeper-in keeper-out frame frame-coupon')
    a=g.a
    sweep=g.positive('outer stroke',a.ring('Bearing pocket',62,35,89,124.3))
    for k in ('keeper-in','keeper-out','frame','frame-coupon'):
        g.check('full float '+k,sweep,k)
    g.check('opposite full float',g.transform(sweep,flip=True),'frame')
    for k,d,cap in [('bearing1',-.1,'keeper-in'),('bearing2',.40,'keeper-out')]:
        far=g.transform(k,y=d)
        for block in ('frame','frame-coupon',cap):
            g.check(k+' obstructed '+block,far,block,False,ctrl=True)
        g.check('opposite stop '+k,g.transform(far,flip=True),'frame',False,ctrl=True)
    big=a.ring('Over diameter',62.4,35,90,123)
    for k in ('keeper-in','keeper-out','frame'):
        g.check('oversize '+k,big,k,False,ctrl=True)

def installed(c,r):
    g=Group(c,r,'Full receiver in both hands','receiver bearing1 bearing2 inner outer frame frame-coupon keeper-in keeper-out nut key wheel-center liner_contact')
    for name in ('bearing1','bearing2','inner','outer','frame','frame-coupon','keeper-in','keeper-out','nut','key','wheel-center','liner_contact'):
        g.check('installed '+name,'receiver',name)
    g.check('opposite receiver',g.transform('receiver',flip=True),'frame')
    g.check('inboard shoulder',g.transform('receiver',y=.1),'bearing1',False,ctrl=True)
    g.check('wrong lead',g.transform('nut',angle=-90,y=.8),'receiver',False,ctrl=True)
    g.check('lock stop',g.transform('receiver',angle=8),'key',False,ctrl=True)

def run(file,names):
    assert __debug__
    dest=D/(file+'.json')
    assert not dest.exists()
    r=receipt(__file__)|dict(groups=[],files=refs9(),inputs=[ref(D/'base9.py'),ref(K7/'base7.py'),ref(OUT/'final_check.py')])
    try:
        with NativeCadClient(timeout_seconds=240)as c:
            for name in names:
                globals()[name](c,r)
                save(dest,r)
        finish(r)
        assert r['files']==refs9()
        for v in [*r['files'].values(),*r['inputs']]:read(v)
        r['unexpected']=[i['label']for g in r['groups']for i in g['native_boolean_ledger']if i['empty_native_topology']!=g['expect_empty'][i['label']]]
        r['status']='findings'if r['unexpected']else 'screen passed'
        print(r['status'],r['unexpected'],flush=True)
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:550])
        raise
    finally:save(dest,r)

if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
