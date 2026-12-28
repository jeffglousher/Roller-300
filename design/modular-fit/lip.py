"""Local replacement for the carrier. Rim reinforcement starts on the print bed."""
from study import *
from plastic import slice_at_count

def build(a,export,r):
    v=catalog()['carrier']
    r['inputs'].append(v)
    read(v)
    body=a.import_ref('M2 carrier',ROOT/v['path'])
    a.combine(body,a.ring('Bed side reinforcement',83,79,122.3,127.3))
    a.combine(body,a.box('Open removal slots',[-29.45,124,121.5],[58.9,4,3]),'cut')
    export('carrier',body)

def test(folder):
    r=stamp()|dict(script=ref(Path(__file__)),build=ref(folder/'build.json'),status='running',plates={},
                   native_boolean_ledger=[],expect_empty={},files=catalog())
    dest=folder/'local.json'
    assert not dest.exists() and __debug__
    v=json.loads(read(r['build']))['parts']['carrier']
    r['files']['proposal']=v['step']
    for n in [90,5]:
        with tempfile.TemporaryDirectory(dir=WORK,prefix='private-')as t:
            slicer.WORK=Path(t)
            row=slice_at_count('carrier',read(v['stl']),v['pose'],n,Path(t))
            row.pop('preview')
            r['plates'][str(n)]=row
            save(dest,r)
            print(n,row['estimate_g'],str(row['toolpaths']['flagged_layers'])[:110],flush=True)
    with NativeCadClient(timeout_seconds=120) as c:
        c.call('cad_new_project',{})
        a=Maker(c)
        q=Audit(c,r)
        q.metrics()
        def check(label,b,t,empty=True,op='intersect'):
            q.metrics()
            row=q.boolean(b,t,op,label)
            a.ids=set(q.ids)
            r['expect_empty'][label]=empty
            save(dest,r)
            assert row['empty_native_topology']==empty,label
            return row['scratch_body_id']
        def positive(label,b):
            check('positive '+label,b,b,False)
            return b
        def part(k):
            row=r['files'][k]
            return positive(k,q.import_step(k,read(row),row))
        cup=part('proposal')
        old=part('carrier')
        delta=check('new material',cup,old,False,'cut')
        check('rim only',delta,positive('annulus',a.ring('Limit',83.01,79.98,122.29,127.31)),op='cut')
        cut=check('removed material',old,cup,False,'cut')
        check('slot only',cut,positive('slot',a.box('Slot limit',[-29.46,124.29,121.49],[58.92,3.02,3.02])),op='cut')
        check('bearing route',positive('race',a.ring('Race path',62,35,45,124.3)),cup)
        check('race caught',positive('overshoot',a.ring('Overshoot',62,35,124.2,124.5)),cup,False)
        check('annular sweep',positive('sweep',a.ring('Wheel bolts',78,70,127.7,147.5)),cup)
        check('hub neck',positive('hub',a.ring('Inner shoulder',41,8,124,130)),cup)
        check('hub flange',positive('flange',a.ring('Flange',86,8,130,138)),cup)
        for x in (-29.45,29.45):
            check('drift '+str(x),positive('pin '+str(x),a.ring('Drift',2.5,0,124,160,(x,123))),cup)
        check('ports open',positive('open',a.box('Access',[-29.45,124.3,121.55],[58.9,4,2.9])),cup)
        bolt=part('capbolt')
        for i in range(3):
            pin=bolt if i==0 else positive('tie'+str(i),a.pattern(bolt,i*math.tau/3))
            check('tie '+str(i),pin,cup)
        r['imports']=q.imports
    for v in r['files'].values():read(v)
    assert r['source']==sources() and r['runtime']==runtime_receipt()
    r.update(status='local only',preserved=True)
    save(dest,r)
    print('local checks',len(r['expect_empty']),flush=True)

if __name__=='__main__':
    dest=WORK/sys.argv[1]
    if not dest.exists():author(dest,build)
    test(dest)
