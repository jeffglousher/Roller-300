"""Check the crop, pitch and two-sided service against the actual coupon STEP."""
from coupon34 import *
import proof30
import inspect


def floor(c,data):
    g=Proof(c,data,'K31 stock and floor at R64','frame original')
    a=g.a
    g.check('No added material','frame','original',op='cut')
    lost=g.check('Stock below trim','original','frame',False,op='cut',ctrl=True)
    g.check('No loss above Z82',lost,a.box('Retained zone',[-120,-150,82],[240,300,60]))
    g.check('No remnant below Z82','frame',a.box('Trim zone',[-120,-150,10],[240,300,72]))
    plane=g.positive('floor',a.box('Floor',[-160,-160,-40],[320,320,99]))
    g.check('Uncut strikes at level','original',plane,False,ctrl=True)
    for angle in [0,-10,10,-16.5,16.5,-17.5,17.5]:
        t=math.radians(abs(angle))
        gap=64-math.sqrt(94**2-41**2)*math.sin(t)-41*math.cos(t)
        data['pitch_mm'][str(angle)]=gap
        g.check('Pitch '+str(angle),g.transform('frame',angle=angle),plane,gap>0,ctrl=gap<0)
    g.preserved()


def access(c,data):
    g=Proof(c,data,'Twelve stock stations and straight lid sweep','frame cap')
    a=g.a
    lid=g.positive('cap sweep',h.upper(a,sweep=True))
    g.check('Cap covered','cap',lid,op='cut')
    g.check('Lower near',lid,'frame')
    g.check('Lower far',g.transform(lid,flip=True),'frame')
    for i,(x,y,z,seat)in enumerate(h.STATIONS):
        tag=str(i)
        b=h.nut(a,'M4 '+tag,x,y,seat)
        a.combine(b,a.box('Travel '+tag,[x if x>0 else x-85,y-3.5,seat-3.2],[85,7,3.2]))
        driver=r.cylinder_z(a,'Shank '+tag,4,z-19.2,210,x,y)
        a.combine(driver,r.cylinder_z(a,'Bit '+tag,9,z,220,x,y))
        for n,t in [('Nut',b),('Driver',driver)]:
            g.positive(n+tag,t)
            g.check(n+tag+' cap',t,'cap')
            g.check(n+tag+' near',t,'frame')
            g.check(n+tag+' far',g.transform(t,flip=True),'frame')
        if i in (0,2):
            g.check(tag+' side error',g.transform(b,y=.45),'frame',False,ctrl=True)
            g.check(tag+' axis error',g.transform(driver,x=.5),'cap',False,ctrl=True)
    g.preserved()


def run(task):
    prev=k.load(h.D/'service.json')
    b=k.load(P/'build.json')
    assert b['sources']==sources()
    files=prev['files']|dict(frame=b['frame']['step'],original=b['sources']['original'])
    fn={'access':access,'floor':floor,'service':proof30.service26.verify,'lift':proof30.proof28.lift}[task]
    path=F/(task+'.json')
    assert not path.exists()
    data=dict(task=task,script=k.ref(Path(__file__)),method=k.ref(Path(inspect.getfile(fn))),
              files=files,runtime=k.runtime_receipt(),groups=[],pitch_mm={},status='started')
    try:
        with k.NativeCadClient(timeout_seconds=200)as c:
            original=c.call
            def exact(n,args):
                result=original(n,args)
                if n=='sketch_begin':
                    original('sketch_set_grid_snap',dict(enabled=False))
                return result
            c.call=exact
            proof30.service26.STATIONS=h.STATIONS
            fn(c,data)
        for g in data['groups']:
            assert g['source_metrics_preserved']
            for row in g['imports']:
                k.read(row['file'])
            for row in g['native_boolean_ledger']:
                assert row['empty_native_topology']==(row['result_metrics']['triangle_count']==0)==(row['result_metrics']['vertex_count']==0)
        data['findings']=[row['label']for g in data['groups']for row in g['native_boolean_ledger']
                         if row['empty_native_topology']!=g['expect_empty'][row['label']]]
        data['status']='findings' if data['findings'] else 'completed'
        print(task,len(g['native_boolean_ledger']),data['status'],data['findings'],flush=True)
    except BaseException as e:
        data.update(status='failed',error=repr(e)[:400])
        raise
    finally:
        k.save(path,data)


if __name__=='__main__':
    for task in sys.argv[1:]:
        run(task)
