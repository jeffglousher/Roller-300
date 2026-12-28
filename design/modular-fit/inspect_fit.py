"""Reproduce M2 collisions and test the revised interface with native topology, no distance witnesses."""
from study import *

def inputs():
    build=load(WORK/'test-c/build.json')
    assert build['status']=='replayed'
    rows=catalog()
    return rows|{'new_'+k:v['step'] for k,v in build['parts'].items()}

def run(file):
    assert __debug__ and not file.exists()
    r=stamp()|dict(status='running',script=ref(Path(__file__)),files=inputs(),groups=[])
    def flush():save(file,r)
    def begin(name,items):
        nonlocal g,a,q,obj
        c.call('cad_new_project',{})
        g=dict(name=name,native_boolean_ledger=[],expect_empty={},controls=[])
        r['groups'].append(g)
        a=Maker(c)
        q=Audit(c,g)
        q.metrics()
        obj={}
        for key in items.split():
            v=r['files'][key]
            obj[key]=q.import_step(key,read(v),v)
        g['imports']=q.imports
        sync()
        g['poses']={key:pose[b] for key,b in obj.items()}
        for key in obj:positive(key,key)
        print(name,flush=True)
    def sync():
        nonlocal pose
        pose=q.metrics()
        a.ids=set(q.ids)
    def body(k):return obj.get(k,k)
    def copy(k,x=0,y=0,z=0,flip=False):
        sync()
        new=q.copy(body(k),mirror=flip)
        a.ids=set(q.ids)
        if x or y or z:a.move(new,[x,y,z])
        return new
    def test(name,u,v,empty=True,op='intersect',control=False):
        sync()
        assert name not in g['expect_empty']
        row=q.boolean(body(u),body(v),op,name)
        g['expect_empty'][name]=empty
        if control:g['controls'].append(row['id'])
        a.ids=set(q.ids)
        flush()
        if row['empty_native_topology']!=empty:
            print('FAIL',name,row['result_metrics'],flush=True)
            assert not control,name
        return row['scratch_body_id']
    def positive(k,b):
        test('positive '+k,b,b,False,control=True)
        return b
    g=a=q=obj=pose=None
    try:
        with NativeCadClient(timeout_seconds=120) as c:
            begin('A. Counterexample and exact replacement','donor receiver axle new_receiver new_axle')
            for k in ('receiver','axle'):
                test('M2 centered '+k,'donor',k)
            for x in (.22,.30):
                d=positive('offset '+str(x),copy('donor',x))
                for k in ('receiver','axle'):
                    test('M2 '+str(x)+' contact '+k,d,k,False,control=True)
                    test('M3 '+str(x)+' clears '+k,d,'new_'+k)
                    test('M3 right '+str(x)+' clears '+k,copy(d,flip=True),copy('new_'+k,flip=True))
            test('M3 socket still stops excessive offset',copy('donor',.45),'new_receiver',False,control=True)
            # Prove the adapter lies within a rounded square, then dilate the entire
            # profile by 0.35 in XZ. Arc centers do not move, only radii increase.
            # In the rotating receiver frame this contains every direction of a
            # parallel-axis translation at fixed relative clocking, throughout pull.
            begin('B. Continuous offset and axial pull','donor new_receiver new_axle')
            def cover(name,increment):
                k=a.rounded_square(name,1+increment,41,67.1001)
                a.combine(k,a.ring(name+' flange',28.02+increment*2,0,30,55.501))
                return positive(name,k)
            core=cover('Exact outer profile',0)
            test('actual adapter within core','donor',core,op='cut')
            hull=cover('All offsets to 0.35',.35)
            test('core contained',core,hull,op='cut')
            for k in ['new_receiver','new_axle']:
                test('left relative pull vs '+k,hull,k)
                test('right relative pull vs '+k,copy(hull,flip=True),copy(k,flip=True))
                test('0.3 outward float '+k,hull,copy(k,y=.3))
            # Challenge the minimum actual bore and seated head through full clamp and release.
            begin('C. Reversed tie and thrust face','new_axle new_receiver hub bearing1 inner cap carrier')
            for k in ('new_receiver','hub','bearing1','inner','cap','carrier'):
                test('new bolt vs '+k,'new_axle',k)
            for k in ('hub','bearing1','cap','carrier'):test('receiver vs '+k,'new_receiver',k)
            head=positive('bolt head corridor',a.hexagonal('AF10 head entry',10,35,72.6))
            test('head entry',head,'new_receiver')
            test('axial stop',copy(head,y=.1),'new_receiver',False,control=True)
            seat=positive('seat',a.ring('Seat band',9.6,7,72.61,72.81))
            test('flat reaction',seat,'new_receiver',op='cut')
            test('clear before seat',copy(seat,y=-.22),'new_receiver')
            # Point on the head midway along each flat. Require positive capture in the last 1.2 mm.
            block=positive('hex flat key',a.box('AF10.35 stop',[-2,71.3,128.22],[4,1.25,1.1]))
            test('antirotation flat backed',block,'new_receiver',op='cut')
            through=positive('through shank',a.ring('M6 length',6,0,32,148.2))
            for k in ('hub','new_receiver'):test('free shank '+k,through,k)
            test('bolt stays in receiver when clocked',copy('new_axle',y=-.2),'new_receiver')
            test('tenon relief',copy('hub',y=-.2),'new_receiver')
            test('tenon stop at 1.1',copy('hub',y=-1.1),'new_receiver',False,control=True)
            begin('D. Narrow spine, both ends','spine new_spine bridge carrier hold')
            test('original contained by new','spine','new_spine',op='cut')
            extra=test('positive rail additions','new_spine','spine',False,op='cut',control=True)
            bands=a.box('Rail bounds',[-28,-105,62],[56,210,7])
            test('all changes in rail zone',extra,bands,op='cut')
            for k,half,y0 in [('bridge',21,10),('carrier',27,70)]:
                lower=positive(k+' shoe sweep',a.box(k+' sweep',[-half-.14,y0,62],[2*half+.28,196-y0,7.01]))
                for side in ['L','R']:
                    def pick(b):return b if side=='L' else copy(b,flip=True)
                    test(side+' '+k+' sweep',pick(lower),'new_spine')
                    test(side+' '+k+' seated',pick(k),'new_spine')
                    for dx in [-.15,.15]:
                        part=pick(copy(k,x=dx))
                        test(side+k+str(dx)+' edge',part,'new_spine')
                        test(side+k+str(dx)+' rejects 0.17',pick(copy(k,x=dx*17/15)),'new_spine',False,control=True)
                    for sign in (-1,1):
                        clamp=pick(copy('hold',x=14*(sign-1),y=0 if k=='bridge' else 61))
                        test(side+k+str(sign)+' hold',clamp,'new_spine')
                bot=copy(k)
                a.combine(bot,a.box(k+' lower cut',[-55,5,62],[110,135,7]),'intersect')
                positive(k+' bottom',bot)
                test(k+' base in sweep',bot,lower,op='cut')
            begin('E. Nut socket and washer after hub insertion','wheel hub new_axle')
            for k in ['wheel','hub']:
                test('installed stud vs '+k,'new_axle',k)
            driver=positive('external socket',a.ring('18 mm reach',18,0,138.1,209))
            test('socket in wheel',driver,'wheel')
            test('socket above hub',driver,'hub')
            washer=positive('washer approach',a.ring('washer travel',12,0,138,209))
            test('washer in wheel',washer,'wheel')
        assert inputs()==r['files']
        for v in r['files'].values():read(v)
        assert stamp()['runtime']==r['runtime'] and sources()==r['source']
        r['preserved']=True
        r['unexpected']=[row['label']for grp in r['groups']for row in grp['native_boolean_ledger']if row['empty_native_topology']!=grp['expect_empty'][row['label']]]
        r['status']='findings' if r['unexpected']else 'screen passed'
    except BaseException as exc:
        r.update(status='incomplete',error=repr(exc)[:750])
        raise
    finally:flush()

if __name__=='__main__':run(WORK/sys.argv[1])
