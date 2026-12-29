"""What does the bearing actually slide over, and where do the two spacers go?"""
from bearing_review import *
def files():
    return inputs()|{'coupon':load(D/'coupon/build.json')['parts']['gauge']['step']}
def trial(c,r):
    g=Group(c,r,'Round bore over both drives','smooth relieved bearing1 bearing2 coupon')
    a=g.a
    # Crop from the first wheel-side face through the entire drive square and tip.
    # A 30.5 bore surrounds it from Y124 outward. The two bearing IDs are 35.
    cut=g.positive('end window',a.ring('Wheel end only',42,0,124,150))
    bore=g.positive('bore',a.ring('Test bore',30.5,0,124,150))
    undersized=g.positive('small',a.ring('Too small',30,0,124,150))
    for k in ('smooth','relieved'):
        tip=g.check(k+' tip',k,cut,False,ctrl=True)
        g.check(k+' fits',tip,bore,op='cut')
        g.check(k+' corners',tip,undersized,False,op='cut',ctrl=True)
        g.check(k+' inner',k,'bearing1')
        g.check(k+' outer',k,'bearing2')
    shoulder=g.positive('crop',a.ring('Inboard stop',43,0,86,124))
    g.ids['journal']=g.check('smooth cut','smooth',shoulder,False,ctrl=True)
    g.check('extra','coupon','journal',op='cut')
    g.check('missing','journal','coupon',op='cut')

def order(c,r):
    g=Group(c,r,'Bearing order and concentric spacers','coupon bearing1 bearing2 inner outer wheel-center')
    a=g.a
    g.clear('coupon/bearing1 coupon/bearing2 coupon/inner coupon/outer inner/outer bearing1/inner bearing2/inner bearing1/outer bearing2/outer bearing2/wheel-center')
    envelope=g.positive('slide bore',a.ring('Full cylinder',35,0,89,210))
    for k in ('bearing1','bearing2','inner','outer'):
        g.check('slide '+k,envelope,k)
    g.check('first stop',g.transform('bearing1',y=-.1),'coupon',False,ctrl=True)
    g.check('last stop',g.transform('bearing2',y=.1),'wheel-center',False,ctrl=True)
    for k in ('inner','outer'):
        g.check('first '+k,g.transform('bearing1',y=.1),k,False,ctrl=True)
        g.check('last '+k,g.transform('bearing2',y=-.1),k,False,ctrl=True)
    g.check('gap occupied',g.transform('outer',y=7),'bearing2',False,ctrl=True)
    g.check('undersize',a.ring('Small inner diameter',40,34.96,92,98),'coupon',False,ctrl=True)

def run():
    dest=D/'contacts.json'
    assert __debug__ and not dest.exists()
    r=receipt(__file__)|dict(groups=[],files=files(),inputs=[ref(D/'bearing_review.py'),ref(K9/'base9.py'),ref(OUT/'final_check.py')])
    try:
        with NativeCadClient(timeout_seconds=240)as c:
            for fn in (order,trial):
                fn(c,r)
                save(dest,r)
        finish(r)
        assert r['files']==files()
        for v in [*r['files'].values(),*r['inputs']]:read(v)
        r['unexpected']=[i['label']for g in r['groups']for i in g['native_boolean_ledger']if i['empty_native_topology']!=g['expect_empty'][i['label']]]
        r['status']='findings'if r['unexpected']else 'screen passed'
        print(r['status'],r['unexpected'])
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:550])
        raise
    finally:save(dest,r)
if __name__=='__main__':run()
