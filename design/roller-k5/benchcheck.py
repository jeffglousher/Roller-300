"""Separate native check for the integral seat coupon, matching the same selected nut and pin."""
from base5 import *

def run():
    out=D/'trial.json'
    assert __debug__ and not out.exists()
    refs=selected5()
    r=receipt(__file__)|dict(groups=[],files={k:refs[k]for k in ('nut','key','receiver')},
                            inputs=[ref(D/'base5.py'),ref(OUT/'final_check.py')])
    r['files']['thread-stud']=load(D/'bench/build.json')['parts']['thread-stud']['step']
    try:
        with NativeCadClient(timeout_seconds=240)as c:
            g=Group(c,r,'Seated lock on integral sample','thread-stud nut key receiver')
            g.clear('nut/thread-stud key/thread-stud')
            for k in ('receiver','thread-stud'):
                gauge=g.a.ring(k+' tip',12.4,0,127,150)
                g.ids[k+' tip']=g.check(k+' crop',k,gauge,False,ctrl=True)
            for u,v in [('receiver','thread-stud'),('thread-stud','receiver')]:
                g.check(u+' identical',u+' tip',v+' tip',op='cut')
            g.check('seating face',g.transform('nut',y=-.12),'thread-stud',False,ctrl=True)
            g.check('lift needed',g.transform('key',x=7.6),'nut',False,ctrl=True)
        finish(r)
        for v in [*r['files'].values(),*r['inputs']]:read(v)
        r['unexpected']=[i['label']for g in r['groups']for i in g['native_boolean_ledger']if i['empty_native_topology']!=g['expect_empty'][i['label']]]
        r['status']='findings'if r['unexpected']else 'screen passed'
        print(r['status'],r['unexpected'])
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:550])
        raise
    finally:save(out,r)

if __name__=='__main__':run()
