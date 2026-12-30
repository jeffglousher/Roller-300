"""Verify current shaft mesh, cross-lock access and rejection controls."""
from assembly20 import *
import thread10

def thread():
    # Replay the existing pitch-band method on the actual current registered meshes.
    pins=load(K19/'register.json')['installed']
    assert all(pins[k]['installed']==selected()[k] for k in ('receiver','nut'))
    original=thread10.parts10
    try:
        thread10.parts10=lambda:pins
        s=thread10.study()
    finally:thread10.parts10=original
    assert s['pitch']==3.2 and s['clocking_bound_mm']>0 and s['lower_radial_bound_mm']>0
    return s

def release(c,r):
    g=Proof(c,r,'Pin, fork and compressed blade on the current drive',
            'key nut receiver wheel-center tool frame-coupon frame cap')
    a=g.a
    g.clear('key/nut key/receiver key/wheel-center')
    for sign in (-1,1):
        g.check('post pass '+str(sign),g.transform('key',angle=1.55*sign),'receiver')
        g.check('post stop '+str(sign),g.transform('key',angle=1.8*sign),'receiver',False,ctrl=True)
        g.check('nut pass '+str(sign),g.transform('nut',angle=.75*sign),'key')
        g.check('nut stop '+str(sign),g.transform('nut',angle=.95*sign),'key',False,ctrl=True)
        clip=a.box('Half catch '+str(sign),[-30,142,123 if sign>0 else 117],[10,4,6])
        hook=g.check('crop '+str(sign),'key',clip,False,ctrl=True)
        g.check('catch '+str(sign),g.transform(hook,x=1.5),'nut',False,ctrl=True)
    g.check('head stop',g.transform('key',x=-1),'nut',False,ctrl=True)
    g.check('rigid pull',g.transform('key',x=1.5),'nut',False,ctrl=True)
    blade=g.positive('blade sweep',a.box('Compressed stroke',[-29.1,142.4,118.95],[102,3.2,8.1]))
    fork=g.positive('fork sweep',a.box('Fork stroke',[-62.1,141.35,113.9],[41.7,5.3,18.2]))
    reach=g.positive('reach',a.box('Whole push and pull',[-62.2,141.3,113.8],[141.1,5.4,18.4]))
    for k in ('nut','receiver','wheel-center'):
        g.check('stroke '+k,blade,k)
        g.check('fork '+k,fork,k)
    for k,t in [('key',0),('key',52),('tool',-12),('tool',2.4)]:
        p=g.transform(k,x=t)
        g.check(k+' bound '+str(t),p,reach,op='cut')
        if k=='tool':g.check('fork bound '+str(t),p,fork,op='cut')
    for k in ('frame','frame-coupon','cap'):g.check('access '+k,reach,k)
    g.check('other side',g.transform(reach,flip=True),'frame')
    g.check('fork open',g.transform('tool',x=-12),'key')
    g.check('fork closes','tool','key',False,ctrl=True)
    g.check('fork overrun',g.transform('tool',x=4.),'nut',False,ctrl=True)
    for t in (.12,.15):
        p=g.transform('nut',angle=2.3,y=t)
        g.check('pin '+str(t),p,g.transform('key',angle=1.55))
        g.check('thread '+str(t),p,'receiver',t<.15,ctrl=t>=.15)
    g.preserved()

def run():
    dest=D/'release.json'
    assert __debug__ and not dest.exists() and runtime_receipt()==BASE['runtime']
    info=load(D/'final/views.json')
    assert info['files']==selected()
    r=dict(runtime=BASE['runtime'],files=selected()|{'tool':load(K19/'register.json')['bench_tool']['tool']['free_step']},
           source=ref(Path(__file__)),parents=[ref(K10/'paths10.py'),ref(K10/'thread10.py'),ref(K10.parent/'roller-k7/play7.py')],
           model=info['model'],groups=[],status='started')
    try:
        r['pitch']=thread()
        with NativeCadClient(timeout_seconds=220)as c:release(c,r)
        for v in [*r['files'].values(),r['model']]:read(v)
        r['findings']=[x['label'] for g in r['groups'] for x in g['native_boolean_ledger'] if x['empty_native_topology']!=g['expect_empty'][x['label']]]
        r['status']='findings' if r['findings'] else 'completed'
        print(r['status'],r['findings'],flush=True)
    except BaseException as e:
        r['error']=repr(e)[:380]
        raise
    finally:save(dest,r)
if __name__=='__main__':run()
