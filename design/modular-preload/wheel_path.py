"""Final M4, prove the full wheel inside a union of coaxial swept volumes."""
from final_check import *

def run_path(path):
    assert __debug__ and not path.exists()
    r=job(__file__)|dict(groups=[],library=ref(OUT/'final_check.py'))
    try:
        with NativeCadClient(timeout_seconds=240)as c:
            g=Group(c,r,'M4 wheel into bearings','wheel receiver liner_contact axle')
            a=g.a
            g.clear('wheel/receiver wheel/axle wheel/liner_contact')
            for title,y,empty in [('short stack clears',.2,True),('bottom rejects',1.1,False)]:
                g.check(title,g.transform('receiver',y=y),'wheel',empty)
            # From the bearing end outward. Rim extends ahead of the shoulder, far outside the housing.
            cover=g.positive('shaft',a.ring('Journal envelope',35,0,78,124))
            for name,od,di,y,z in [('neck',41,0,124,130),('disk',104,0,130,143.7),
                                   ('spokes',239,92,128.7,143.7),('rim',246,208,108.4,148.3)]:
                a.combine(cover,a.ring(name,od,di,y,z))
            g.positive('entire wheel cover',cover)
            g.check('complete wheel contained','wheel',cover,op='cut')
            # Repeat the old cylinder-only rejection. Bound the entire difference in the rim zone.
            clip=a.box('Inboard limit',[-131,77,-2],[262,47,250])
            tip=g.check('inboard geometry','wheel',clip,False,ctrl=True)
            cylinder=a.ring('Bore path',35,0,78,190)
            remainder=g.check('outside journal',tip,cylinder,False,op='cut',ctrl=True)
            g.check('only rim ahead',remainder,a.ring('Only lip',246,208,108.39,124.01),op='cut')
            save(path,r)
            g=Group(c,r,'Continuous wheel install','carrier cap capbolt bearing1 bearing2 inner outer')
            a=g.a
            for name,od,di,y in [('shaft',35,0,78),('neck',41,0,124),('disk',104,0,130),
                                  ('spokes',239,92,128.7),('rim',246,208,108.4)]:
                mask=g.positive(name,a.ring(name,od,di,y,218))
                for k in g.ids:g.check('pull '+name+' vs '+k,mask,k)
            g.check('reject short seat',a.ring('Shoulder stop',41,0,123.9,130),'bearing2',False,ctrl=True)
        confirm(r)
        r['unexpected']=[i['label']for g in r['groups']for i in g['native_boolean_ledger'] if i['empty_native_topology']!=g['expect_empty'][i['label']]]
        r['status']='findings' if r['unexpected'] else 'screen passed'
        print(r['status'],r['unexpected'])
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:600])
        raise
    finally:save(path,r)
if __name__=='__main__':run_path(OUT/sys.argv[1])
