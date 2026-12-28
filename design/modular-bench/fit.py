"""Native containment, installed fits and rotating/tool covers for the substitute."""
from trial import *

def geometry(c,r):
    g=Group(c,r,'Full length output and insertion',
        'stub bearing1 inner outer bearing2 carrier cap capbolt axle receiver liner_contact')
    a=g.a
    g.clear('stub/bearing1 stub/inner stub/outer stub/bearing2 stub/carrier stub/cap stub/capbolt stub/axle stub/receiver stub/liner_contact')
    for angle in (-.1,.1):
        g.check('engages '+str(angle),g.transform('stub',angle),'liner_contact',False,ctrl=True)
    g.check('stack short 0.30',g.transform('receiver',y=.30),'stub')
    g.check('bottom at 1.10',g.transform('receiver',y=1.10),'stub',False,ctrl=True)
    for title,d,y in [('socket',18,139.6),('washer',12,138),('bolt',6,35)]:
        v=g.positive(title,a.ring(title,d,0,y,220))
        g.check(title+' pass',v,'stub')
    seat=g.positive('seat',a.ring('Seat',11.95,8.3,137.4,137.99))
    g.check('land backed',seat,'stub',op='cut')
    g.check('land open',g.transform(seat,y=.62),'stub')
    cover=a.ring('Journal path',35,0,78,220)
    a.combine(cover,a.ring('Shoulder path',41,0,124,220))
    g.positive('rotating and withdrawal cover',cover)
    g.check('stub contained','stub',cover,op='cut')
    for k in ('bearing1','bearing2','inner','outer','carrier','cap','capbolt'):
        g.check('sweep vs '+k,cover,k)
    g.check('reject 0.1 overtravel',g.transform(cover,y=-.1),'bearing2',False,ctrl=True)

def comparison(c,r):
    g=Group(c,r,'Same geometry inside the M4 wheel','stub')
    wheel=files()['wheel']
    r['extra']={'wheel':wheel}
    full=g.positive('wheel',g.q.import_step('wheel',read(wheel),wheel))
    clip=g.positive('crop',g.a.ring('R20.5 region',41,0,77,145))
    cut=g.check('wheel center',full,clip,False,ctrl=True)
    g.check('all stub material present','stub',cut,op='cut')
    g.check('nothing missing from center',cut,'stub',op='cut')

def run(dest):
    assert __debug__ and not dest.exists()
    r=start(__file__)|dict(groups=[])
    try:
        with NativeCadClient(timeout_seconds=240) as c:
            geometry(c,r)
            save(dest,r)
            comparison(c,r)
        preserve(r)
        read(r['extra']['wheel'])
        r['unexpected']=[v['label']for g in r['groups']for v in g['native_boolean_ledger']
                        if v['empty_native_topology']!=g['expect_empty'][v['label']]]
        r['status']='findings' if r['unexpected'] else 'screen passed'
        print(r['status'],r['unexpected'])
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:400])
        raise
    finally:save(dest,r)
if __name__=='__main__':run(BENCH/'fit.json')
