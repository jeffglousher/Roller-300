"""Bracket spline seating using its actual reference proxy. No screw or thread assumptions."""
from trial import *

def check(c,r):
    g=Group(c,r,'Motor adapter and seating range',
            'servo donor bridge ear receiver axle cushion_contact')
    a=g.a
    spline=g.positive('spline zone',a.ring('Spline mask',5.93,0,43.799,47.801))
    for label,dy in [('as drawn',0),('fully seated',-.10)]:
        b='donor' if dy==0 else g.transform('donor',y=dy)
        contact=g.check(label+' intentional interference',b,'servo',False,ctrl=True)
        g.check(label+' confined to spline',contact,spline,op='cut')
        g.check(label+' rigid',b,'receiver')
        g.check(label+' contact',b,'cushion_contact')
        g.check(label+' bolt',b,'axle')
        g.check(label+' at outward float',b,g.transform('cushion_contact',y=.45))
        g.check(label+' rigid at float',b,g.transform('receiver',y=.45))
    excessive=g.check('overdrive spline',g.transform('donor',y=-.12),'servo',False,ctrl=True)
    # A compressed proxy reaches the central web before the shoulder touches the case.
    g.check('reject spline beyond seat',excessive,a.ring('End plane',5.4,3.5,47.789,47.799),False,ctrl=True)
    contact=g.check('overdrive into case',g.transform('donor',y=-.45),'servo',False,ctrl=True)
    g.check('case clash exceeds spline',contact,spline,False,op='cut',ctrl=True)
    # Ø3 and Ø6 are test cylinders through the adapter only. No thread is modelled.
    for label,d,y,z in [('shank',3,47.8,51),('head',6,50.5,95),('driver',5,50.5,110)]:
        test=g.positive(label,a.ring(label,d,0,y,z))
        g.check(label+' entry',test,'donor')
    g.check('larger head rejected',a.ring('Too large',6.5,0,50.5,68),'donor',False,ctrl=True)
    g.check('head cannot sink past seat',a.ring('Too deep',6,0,50.4,51),'donor',False,ctrl=True)
    g.check('servo screw land',a.ring('Seat band',5.9,4.1,50.05,50.49),'donor',op='cut')
    # D28.02 bounding cylinder covers servo-side rotation, stepped at the square.
    rot=a.ring('Spline shoulder path',28.02,0,44.1,55.5)
    a.combine(rot,a.ring('Square path',19,0,55.4,67.1))
    g.positive('adapter sweep',rot)
    g.check('drawn inside sweep','donor',rot,op='cut')
    g.check('seated inside sweep',g.transform('donor',y=-.1),rot,op='cut')
    g.check('sweep vs bridge',rot,'bridge')
    g.check('sweep vs ear',rot,'ear')
    clash=g.check('sweep includes spline',rot,'servo',False,ctrl=True)
    g.check('no case rub',clash,spline,op='cut')

def main(dest):
    assert __debug__ and not dest.exists()
    r=start(__file__)|dict(groups=[])
    try:
        with NativeCadClient(timeout_seconds=140) as c:check(c,r)
        preserve(r)
        r['unexpected']=[v['label']for g in r['groups']for v in g['native_boolean_ledger']
                        if v['empty_native_topology']!=g['expect_empty'][v['label']]]
        r['status']='findings' if r['unexpected'] else 'screen passed'
        print(r['status'],r['unexpected'])
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:400])
        raise
    finally:save(dest,r)
if __name__=='__main__':main(BENCH/'servo-fit.json')
