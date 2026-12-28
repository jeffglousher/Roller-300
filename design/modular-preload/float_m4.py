"""Outboard float and both hands. Rigid clearances and ideal contact only."""
from final_check import *

def float_check(path):
    assert __debug__ and not path.exists()
    r=job(__file__)|dict(groups=[],library=ref(OUT/'final_check.py'))
    try:
        with NativeCadClient(timeout_seconds=130) as c:
            g=Group(c,r,'M4 outward endplay and cartridge separation',
                    'donor receiver axle cushion_contact liner_contact cap carrier capbolt bridge servo')
            a=g.a
            # Bearing stack floats toward the wheel. Include an extra 0.15 bearing allowance.
            # The adapter alone moves in the receiver frame. No lateral TPU strain assumed.
            rigid=square(a,'Outer peg bound',6,1.35,35,67.101)
            a.combine(rigid,a.ring('Shoulder bound',28.72,0,30,55.501))
            g.positive('rigid offset bound',rigid)
            g.check('adapter in bound','donor',rigid,op='cut')
            swept=g.positive('rotor envelope',a.ring('Receiver OD',41,0,56.3,89.45))
            for k in ('receiver','liner_contact','cushion_contact'):
                g.check(k+' in envelope',k,swept,op='cut')
            for side in ('left','right'):
                def orient(key):return key if side=='left' else g.transform(key,flip=True)
                bound=orient(g.transform(rigid,y=-.45))
                peg=orient(g.transform('donor',y=-.45))
                for k in ('receiver','axle'):
                    g.check(side+' float offset '+k,bound,orient(k))
                g.check(side+' float at contact',peg,orient('cushion_contact'))
                rotor=orient(swept)
                for k in ('carrier','cap','capbolt','bridge','servo'):
                    g.check(side+' sweep vs '+k,rotor,orient(k))
                g.check(side+' reject skew proxy',orient(g.transform('donor',x=2,y=-.45)),
                        orient('receiver'),False,ctrl=True)
        confirm(r)
        r['unexpected']=[i['label']for g in r['groups']for i in g['native_boolean_ledger']
            if i['empty_native_topology']!=g['expect_empty'][i['label']]]
        r['status']='findings' if r['unexpected'] else 'screen passed'
        print(r['status'],r['unexpected'])
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:600])
        raise
    finally:save(path,r)
if __name__=='__main__':float_check(OUT/sys.argv[1])
