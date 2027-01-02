"""Replaceable aft contact bar. Only drill two vertical holes in the K32 rear tie."""
from assembly38 import *
from proof17 import cylinder_z
from fit15 import Proof
from copy import deepcopy

S=D/'skid'
K32=k.load(D.parent/'roller-k32/carrier/build.json')
X=-103
CENTERS=(-42,42)
FLOOR=18.8
SEAT=26.4
AFT=-110
PARTS={61:'carrier',90:'runner',91:'boltL',92:'boltR'}


def bar(a):
    p=[(-113,30),(-113,FLOOR+3),(AFT,FLOOR),(-96,FLOOR),(-93,FLOOR+3),(-93,30)]
    b=h.prism(a,'Wear bar',[(x,z-123)for x,z in p],-49,49)
    for y in CENTERS:
        a.zhole(b,'Clearance '+str(y),4.5,X,y,18,31)
        a.zhole(b,'Recess '+str(y),10.4,X,y,18,SEAT)
    return b


def hardware(a,y):
    s=str(y)
    b=cylinder_z(a,'M4x16 shank '+s,4,SEAT-.8,SEAT+15.2,X,y)
    a.combine(b,cylinder_z(a,'Cap head '+s,7,SEAT-4.8,SEAT-.8,X,y))
    a.combine(b,cylinder_z(a,'Washer '+s,9,SEAT-.8,SEAT,X,y))
    a.combine(b,h.nut(a,'Nut '+s,X,y,39.2))
    return b


def build():
    assert K32['model']['sha256']=='76d2ffc91097f1955f475c9ad0bbabbcc8625971c6ecaea504eabf6c6e44d9e0'
    assert K32['runtime']==V['runtime']==k.runtime_receipt()
    assert K32['part']['step']==V['files']['Carrier']
    d=k.native(K32['model'])
    S.mkdir()
    with k.NativeCadClient(timeout_seconds=200) as c:
        k.open_model(c,d)
        a=h.ExactMaker(c)
        assert a.bodies()==K32['replay']
        a.ids={1}
        for y in CENTERS:
            a.zhole(1,'Runner fixing '+str(y),4.5,X,y,29,37)
        runner=bar(a)
        parts=dict(carrier=a.output(S,'carrier',1,'assembly Z down'),
                   runner=a.output(S,'runner',runner,'assembly Z up'))
        for label,y in zip(('boltL','boltR'),CENTERS):
            parts[label]=a.output(S,label,hardware(a,y))
        ids=[v['body']for v in parts.values()]
        assert set(ids)==a.ids
        k.view(c,'06 Aft contact bar',ids,[-226,-132,-97],[-53,0,43])
        k.view(c,'07 Two underside screws',ids,[-233,159,-56],[-65,0,39],
               {runner:[0,0,-18],ids[2]:[0,0,-44],ids[3]:[0,0,-44]})
        k.view(c,'08 Raised hardware',ids,[-214,12,186],[-66,0,30])
        c.call('recall_named_view',dict(name='06 Aft contact bar'))
        model=S/'Runner.limo'
        saved=json.loads(a.save(model))
        poses=a.bodies()
        assert saved['views'][:5]==d['views']
    reopen(model,saved,poses)
    k.save(S/'build.json',dict(source=K32['model'],runtime=V['runtime'],model=k.ref(model),
        script=k.ref(Path(__file__)),parts=parts,replayed=True,poses=poses,
        views=[v['name']for v in saved['views']],features=len(saved['document']['history']['features'])))
    print('Skid and carrier replayed',flush=True)


def height(degrees,x=AFT,z=FLOOR):
    t=math.radians(degrees)
    return 123+x*math.sin(t)+(z-123)*math.cos(t)


def verify(c,r):
    g=Proof(c,r,'Replaceable bar, screw approach and bearing planes',
            'carrier runner boltL boltR Carrier Pack Pad Stop1 Stop-1')
    a=g.a
    g.check('only removal','carrier','Carrier',op='cut')
    holes=g.check('material drilled','Carrier','carrier',False,op='cut',ctrl=True)
    for j,y in enumerate(CENTERS):
        mask=a.box('Drill limit '+str(y),[X-2.26,y-2.26,29],[4.52,4.52,8])
        if j==0:
            holes=g.check('first hole',holes,mask,False,op='cut',ctrl=True)
        else:
            g.check('last hole',holes,mask,op='cut')
    g.check('bar on tie','runner','carrier')
    g.check('recess shoulder',a.placed(g.transform('runner'),[0,0,.15]),'carrier',False,ctrl=True)
    for key,y in zip(('boltL','boltR'),CENTERS):
        for part in ('runner','carrier','Pack','Pad','Stop1','Stop-1'):
            g.check(key+' installed '+part,key,part)
        bit=cylinder_z(a,'Driver '+key,9,0,SEAT,X,y)
        a.combine(bit,cylinder_z(a,'Shank '+key,4,SEAT-.1,41.6,X,y))
        top=cylinder_z(a,'Nut socket '+key,12,36,120,X,y)
        for n,t in [('bit',bit),('nut socket',top)]:
            g.positive(n+' '+key,t)
            for part in ('runner','carrier','Pack','Pad'):
                g.check(key+' '+n+' '+part,t,part)
        g.check('offset '+key,g.transform(bit,x=.4),'carrier',False,ctrl=True)
    path=g.positive('slide',a.box('Pack withdrawal',[-286,-25,36],[317,50,44]))
    for n in ('runner','carrier','boltL','boltR'):
        g.check(n+' withdrawal',n,path)
    g.check('pack at start','Pack',path,op='cut')
    g.check('pack at end',g.transform('Pack',x=-170),path,op='cut')
    for n in ('Pad','Stop-1','Stop1'):
        g.check('dock clear '+n,n,'runner')
        g.check('dock while 2 mm proud '+n,g.transform(n,x=2),'runner')
    ground=g.positive('floor',a.box('Floor',[-260,-150,-80],[520,300,80]))
    for deg in (-13,0,10.5,11.3,15,17.3):
        for key in ('runner','carrier','boltL','boltR'):
            hit=(key=='runner' and deg>=11.3) or (key=='carrier' and deg>17.1) or (
                key in ('boltL','boltR') and deg>=15)
            g.check(key+' floor '+str(deg),g.transform(key,angle=-deg),ground,not hit,ctrl=hit)
    g.preserved()


def check():
    path=S/'checks.json'
    assert not path.exists()
    build=k.load(S/'build.json')
    files=V['files']|{n:t['step'] for n,t in build['parts'].items()}
    r=dict(model=build['model'],script=k.ref(Path(__file__)),runtime=k.runtime_receipt(),files=files,groups=[],status='started')
    lo,hi=0.,20.
    for _ in range(40):
        mid=(lo+hi)/2
        if height(mid)>0:
            lo=mid
        else:
            hi=mid
    r.update(first_angle_deg=hi,remaining_at_stop_mm=height(hi,-116,30))
    try:
        with k.NativeCadClient(timeout_seconds=220)as c:
            raw=c.call
            def exact(n,args):
                out=raw(n,args)
                if n=='sketch_begin':
                    raw('sketch_set_grid_snap',dict(enabled=False))
                return out
            c.call=exact
            verify(c,r)
        for i in [*files.values(),r['model'],r['script']]:
            k.read(i)
        g,=r['groups']
        assert g['source_metrics_preserved']
        r['findings']=[t['label']for t in g['native_boolean_ledger']
                       if t['empty_native_topology']!=g['expect_empty'][t['label']]]
        r['status']='findings' if r['findings'] else 'completed'
        print(len(g['native_boolean_ledger']),r['findings'],flush=True)
    except BaseException as e:
        r.update(status='failed',error=repr(e)[:350])
        raise
    finally:
        k.save(path,r)


if __name__=='__main__':
    for action in sys.argv[1:]:
        {'build':build,'check':check}[action]()
