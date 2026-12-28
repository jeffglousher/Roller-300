"""Release the old mask assumptions. Recheck the final wheel in a fresh document."""
from final_check import *

def fit(dest):
    assert not dest.exists() and __debug__
    r=job(__file__)|dict(groups=[],library=ref(OUT/'final_check.py'))
    try:
        with NativeCadClient(timeout_seconds=200)as c:
            g=Group(c,r,'M4 installed wheel and tool access','wheel axle receiver liner_contact liner bearing1 bearing2 inner outer carrier cap')
            a=g.a
            g.clear('wheel/axle wheel/receiver wheel/liner_contact wheel/bearing1 wheel/bearing2 wheel/inner wheel/outer wheel/carrier wheel/cap')
            g.check('free-state squeeze','wheel','liner',False)
            for theta in (-.1,.1):
                g.check('wheel engagement '+str(theta),g.transform('wheel',theta),'liner_contact',False)
            for title,d,y in [('tool',18,139.6),('washer',12,138),('stem',6,38)]:
                env=g.positive(title,a.ring(title,d,0,y,211))
                g.check(title+' access',env,'wheel')
            g.check('0.30 tenon depth reserve',g.transform('receiver',y=.3),'wheel')
            g.check('1.10 tenon bottom',g.transform('receiver',y=1.1),'wheel',False,ctrl=True)
            seat=g.positive('washer land',a.ring('Land',11.95,8.3,137.4,137.99))
            g.check('wheel land supported',seat,'wheel',op='cut')
            g.check('wheel land open',g.transform(seat,y=.62),'wheel')
            sample=partset('receiving')['wheel-end']['step']
            r['sample']=sample
            end=g.positive('journal sample',g.q.import_step('sample',read(sample),sample))
            g.check('coupon in original wheel',end,'wheel',op='cut')
            clip=g.positive('tip zone',a.ring('Cut',46,0,77,96))
            tip=g.check('wheel clipped end','wheel',clip,False,ctrl=True)
            g.check('wheel tip in coupon',tip,end,op='cut')
            save(dest,r)
            trim(c,r)
        confirm(r)
        r['unexpected']=[i['label']for g in r['groups']for i in g['native_boolean_ledger'] if i['empty_native_topology']!=g['expect_empty'][i['label']]]
        r['status']='findings' if r['unexpected'] else 'screen passed'
        print(r['status'],r['unexpected'])
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:600])
        raise
    finally:save(dest,r)
if __name__=='__main__':fit(OUT/sys.argv[1])
