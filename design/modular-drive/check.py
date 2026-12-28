"""Native rigid fit and continuous exclusion volumes. All Booleans use copies in new docs."""
from plates import parts
from common import *
from screen import DONORS,CACHE

GROUPS=['rotor-b','frame-b','wheel-f','metal-a']
def catalog():
    d=load(HERE/'installed/installed.json')
    assert d['source']==ref(CUP) and digest(CUP)==CUP_HASH
    data=parts(GROUPS)|d['parts']
    return {k:v['step'] for k,v in data.items()}

def run(dest,jobs):
    assert not dest.exists() and __debug__
    files=catalog()
    r=dict(script=ref(Path(__file__)),inputs=files,protected=sources(),runtime=runtime_receipt(),contexts=[],release=False,status='running')
    def commit():save(dest,r)
    commit()
    def start(label,names):
        nonlocal a,q,ctx,b
        c.call('cad_new_project',{})
        ctx=dict(name=label,native_boolean_ledger=[],checks={},controls=[],mirrors={},poses={})
        r['contexts'].append(ctx)
        a=Maker(c)
        q=Audit(c,ctx)
        q.metrics()
        ctx['imports']=q.imports
        b={}
        for k in names.split():
            row=files[k]
            b[k]=q.import_step(k,read(row),row)
        sync()
        ctx['poses']={k:measurements[v]for k,v in b.items()}
        for k in b:
            ctrl(k,b[k])
        print(label,'loaded',flush=True)
    def sync():
        nonlocal measurements
        measurements=q.metrics()
        a.ids=set(q.ids)
    def resolve(k):return b[k] if isinstance(k,str) else k
    def test(name,x,y,op='intersect',empty=True,control=False):
        sync()
        assert name not in ctx['checks']
        row=q.boolean(resolve(x),resolve(y),op,name)
        ctx['checks'][name]=dict(id=row['id'],expect_empty=empty,passed=row['empty_native_topology']==empty)
        if control:ctx['controls'].append(row['id'])
        if row['empty_native_topology']!=empty:
            print('FINDING',name,str(row['result_metrics'])[:230],flush=True)
        commit()
        assert not control or row['empty_native_topology']==empty,name
        a.ids=set(q.ids)
        return row['scratch_body_id']
    def ctrl(name,k):
        test('positive '+name,k,k,empty=False,control=True)
        return k
    def cp(body,xyz=None,mirror=False):
        sync()
        k=q.copy(resolve(body),mirror=mirror)
        a.ids=set(q.ids)
        if xyz:a.move(k,xyz)
        return k
    def mirror(k):
        if str(k) not in ctx['mirrors']:
            ctx['mirrors'][str(k)]=ctrl('mirrored '+str(k),cp(k,mirror=True))
        return ctx['mirrors'][str(k)]
    def side(by,k):return k if by=='L' else mirror(k)
    def clear(names):
        for entry in names.split():
            x,y=entry.split('/')
            test(entry,x,y)
    def group(label,ids,tools):
        for i,k in enumerate(ids):
            for tool in tools:
                test(f'{label} {i+1} vs {tool}',k,tool)
    def around(name,count):
        return [b[name]]+[a.pattern(b[name],math.tau*i/count) for i in range(1,count)]
    a=q=ctx=b=measurements=None
    try:
        with NativeCadClient(timeout_seconds=180) as c:
            if 'jig' in jobs:
                start('Removable matched gauge strips','carrier bridge spine donor receiver axle servo')
                for k,span,y0,y1 in [('bridge',21,10.5,34),('carrier',27,70.5,83)]:
                    for sign in [-1,1]:
                        off=span if sign==1 else -span-.3
                        label=k+' '+str(sign)
                        obj=ctrl(label,a.box('Shim '+label,[off,y0,62],[.3,y1-y0,7]))
                        test(label+' vs floor',obj,'spine')
                        test(label+' vs seated foot',obj,k)
                        test(label+' rejects shifted foot',obj,cp(k,[.05*sign,0,0]),empty=False,control=True)
                        lift=ctrl('lift '+label,a.box('Gauge lift '+label,[off,y0,62],[.3,y1-y0,108]))
                        test(label+' extract vs floor',lift,'spine')
                        test(label+' extract vs shoe',lift,k)
                for dx,dz in [(.06,.06),(-.06,.06),(.06,-.06),(-.06,-.06),(.1,0),(0,.1)]:
                    dev=cp('donor',[dx,0,dz])
                    for k in ('receiver','axle'):
                        test('residual '+str((dx,dz))+' '+k,dev,k)
                for k in ['receiver','axle']:
                    test('reject measured offset '+k,cp('donor',[.22,0,0]),k,empty=False,control=True)
            if 'alignment' in jobs:
                start('Alignment and assembly offsets','receiver donor axle spine bridge carrier hold servo')
                for dx,dz in [(0,0),(.06,.06),(.1,0),(.15,0),(.22,0),(.45,0),(.6,0)]:
                    obj=cp('donor',[dx,0,dz])
                    for k,limit in [('receiver',.28),('axle',.20)]:
                        test('X'+str(dx)+' Z'+str(dz)+' vs '+k,obj,k,empty=dx<limit)
                for dx in [-.30,.30]:
                    for k in ['bridge','carrier']:
                        moved=cp(k,[dx,0,0])
                        test(k+' guide limit '+str(dx),moved,'spine')
                        for sign in [-1,1]:
                            bolt=cp('hold',[14*(sign-1)+dx/2,0 if k=='bridge' else 61,0])
                            test(k+str((dx,sign))+' floor',bolt,'spine')
                            test(k+str((dx,sign))+' shoe',bolt,moved)
                test('bad 0.6 offset hits receiver',cp('donor',[.6,0,0]),'receiver',empty=False,control=True)
                for j in [0,.3]:
                    # The assembled cartridge pulls the hub and receiver outward together.
                    test('axial float '+str(j),cp('receiver',[0,j,0]),'donor')
                tip=ctrl('6 mm longest tip',a.ring('Full length clearance',6,0,63.8,79))
                test('offset tip',tip,cp('donor',[.06,0,.06]))
                test('seated driver access',a.ring('Drive reach',5,0,51,105),'donor')
            if 'seat' in jobs:
                start('Ear clamp and unmodified adapter','servo opposite bridge donor receiver axle ear hold spine')
                clear('servo/bridge servo/opposite bridge/donor bridge/spine servo/spine hold/spine hold/bridge donor/receiver donor/axle receiver/axle')
                for s,current,other in [('L','servo','opposite'),('R','opposite','servo')]:
                    plate=side(s,'bridge')
                    test(s+' case clearance',current,plate)
                    contact=test(s+' intentional spline press',current,side(s,'donor'),empty=False)
                    spline=a.ring(s+' spline D5.93',5.93,0,43.75,47.85)
                    test(s+' only spline interference',contact,side(s,spline),'cut')
                    test(s+' peg through receiver',side(s,'donor'),side(s,'receiver'))
                    test(s+' opposing clearance',plate,other)
                    ear=[b['ear']]+[cp('ear',[x,0,z]) for x,z in [(10,0),(0,-49),(10,-49)]]
                    for i,u in enumerate(ear):
                        key=s+' ear '+str(i)
                        v=side(s,u)
                        for k,j in [('case',current),('bridge',plate),('peg',side(s,'donor'))]:
                            test(key+' vs '+k,v,j)
                start('Outer race retention and feet','spine carrier cap receiver hub bearing1 bearing2 inner outer hold capbolt axle')
                clear('carrier/spine cap/carrier cap/receiver carrier/receiver receiver/hub carrier/hub cap/hub axle/hub axle/receiver bearing1/carrier bearing2/carrier bearing1/hub bearing2/hub inner/hub outer/carrier cap/bearing1 inner/outer bearing1/inner bearing2/inner bearing1/outer bearing2/outer receiver/bearing1')
                bolts=around('capbolt',3)
                group('cup bolts',bolts,['carrier','cap','receiver','bearing1','hub'])
                clamps=[cp('hold',[x,61,0])for x in (0,-28)]
                group('cart clamps',clamps,['spine','carrier','cap','receiver',*bolts])
                loadway=ctrl('bearing route',a.ring('Bearing insertion',62,35,45,124))
                for x in ['bearing1','bearing2','inner','outer']:
                    test(x+' loading contained',x,loadway,'cut')
                test('cup bore all stations',loadway,'carrier')
                test('inward cartridge off stop rejected',cp('carrier',[0,-.4,0]),'spine',empty=False,control=True)
                test('inward plate off stop rejected',cp('hold',[0,-1,0]),'spine',empty=False,control=True)
            if 'motion' in jobs:
                start('Continuous pull either side','spine carrier bridge servo opposite donor receiver cap capbolt axle hub ear hold')
                peg=a.rounded_square('Peg relative sweep',1,43,67.1001)
                a.combine(peg,a.ring('Shoulder relative sweep',28.02,0,31.79,55.501))
                ctrl('peg cover',peg)
                test('adapter in relative sweep','donor',peg,'cut')
                test('pull off peg',peg,'receiver')
                # The solid peg cover fills its central bore. Use the actual donor against
                # the entire worst-length screw tip cylinder swept in the peg frame.
                tip=ctrl('extended M6 tip',a.ring('Worst M6 end',6,0,63.8,80))
                test('long tip swept vs donor',tip,'donor')
                test('right long tip swept vs donor',mirror(tip),mirror('donor'))
                test('intentional filled peg vs tip',tip,peg,empty=False,control=True)
                broad=a.ring('Wide cylinder',81,0,80.8,192)
                for j in (1,3,5):
                    a.combine(broad,a.ring('Tie tip '+str(j),4,0,76,82,polar(35.8,j)))
                a.combine(broad,a.box('Lower shoe',[-27.1,70,62],[54.2,122,30]))
                a.combine(broad,a.ring('Receiver path',43,0,56.3,154))
                a.combine(broad,a.ring('Outer flange',87,0,129.9,208))
                ctrl('cartridge path',broad)
                for k in ['carrier','cap','capbolt','receiver','axle','hub']:
                    test(k+' inside travel',k,broad,'cut')
                motor=a.box('Motor travel',[-19.1,10,62],[38.2,170,84])
                a.combine(motor,a.box('Wide shoe',[-21.1,10,62],[42.2,170,10.1]))
                a.combine(motor,a.box('Motor back',[-10.5,6,84.75],[21,8,57]))
                ctrl('motor path',motor)
                for k in ['servo','bridge','donor','ear']:
                    test(k+' inside travel',k,motor,'cut')
                test('right case inside actual route','opposite',mirror(motor),'cut')
                for s,case,other in [('L','servo','opposite'),('R','opposite','servo')]:
                    def both(mask,fixed,name):
                        for k in fixed:test(s+' '+name+' vs '+str(k),side(s,mask),k)
                    both(broad,['spine',case,other,side(s,'bridge'),side(s,'hold')],'cartridge')
                    both(motor,['spine',other],'motor')
                    test(s+' peg and coupling',side(s,peg),side(s,'receiver'))
                    test(s+' motor inward stop',cp(side(s,'bridge'),[0,-.5 if s=='L' else .5,0]),'spine',empty=False,control=True)
                    test(s+' shoe inward stop',cp(side(s,'carrier'),[0,-.5 if s=='L' else .5,0]),'spine',empty=False,control=True)
                refs={v['s31_source_body_id']:v for v in load(DONORS)['retained_S31_native_imports']}
                for k,i in [('hood',461),('tray',505),('cradle',664),('battery envelope',689)]:
                    with zipfile.ZipFile(CACHE) as z:raw=z.read(refs[i]['member'])
                    assert sha(raw)==refs[i]['payload_sha256']
                    obj=ctrl(k,import_part(q,k,raw))
                    if k=='cradle':
                        old=ctrl('original bridge',a.import_ref('Original ear bridge',HERE/'frame-a/bridge.step'))
                        test('superseded plate clashes',old,obj,empty=False,control=True)
                        test('superseded right plate clashes',mirror(old),obj,empty=False,control=True)
                    test('floor vs '+k,'spine',obj)
                    for s in ['L','R']:
                        test(s+' motor path vs '+k,side(s,motor),obj)
                        test(s+' cartridge path vs '+k,side(s,broad),obj)
            if 'access' in jobs:
                start('Bench nut and bearing access','cap carrier hub receiver donor bridge servo spine')
                nut=ctrl('actual nut sweep',a.hexagonal('AF10 locknut entry',10,44,74.6))
                test('M6 nut clears socket to stop',nut,'receiver')
                test('flat stop catches nut',cp(nut,[0,.12,0]),'receiver',empty=False,control=True)
                seat=a.ring('Continuous axial seat',9.6,7,74.61,74.8)
                test('solid seat behind nut',seat,'receiver','cut')
                test('seat open in front',cp(seat,[0,-.21,0]),'receiver')
                test('no stub bottom at 0.2',cp('hub',[0,-.2,0]),'receiver')
                test('stub reaches bottom at 1.1',cp('hub',[0,-1.1,0]),'receiver',empty=False,control=True)
                for j in (1,3,5):
                    x,z=polar(35.8,j)
                    tool=ctrl('cap fastener '+str(j),a.ring('Cap tool '+str(j),9,0,127.3,181,(x,z)))
                    test('cap drive '+str(j),tool,'carrier')
                    chase=a.ring('Cap shaft '+str(j),3,0,71,169,(x,z))
                    test('cap entry '+str(j),chase,'carrier')
                    test('cap exit '+str(j),chase,'cap')
                    tool=ctrl('cap socket '+str(j),a.ring('Cap socket '+str(j),9,0,53,84.9,(x,z)))
                    test('nut socket '+str(j),tool,'carrier')
                    test('socket vs cap '+str(j),tool,'cap')
                for x in (-29.45,29.45):
                    rod=a.ring('Drift '+str(x),2.5,0,124,161,(x,123))
                    test('outer race push '+str(x),rod,'carrier')
                for x in (-5,5):
                    for z in (88.75,137.75):
                        label=str((x,z))
                        # Bench only, before fitting adapter. Thin socket across hex corners.
                        tool=a.ring('Ear driver '+label,5.5,0,35.86,90,(x,z))
                        test('ear driver '+label,tool,'servo')
                        tool=a.ring('Ear nut socket '+label,7.5,0,0,24,(x,z))
                        test('ear nut rear access '+label,tool,'servo')
                        test('nut vs plate '+label,tool,'bridge')
                start('Chassis clamp tool access','spine carrier bridge cap servo opposite receiver capbolt')
                tools=[]
                for y in [17,78]:
                    for x in [-14,14]:
                        key=str((x,y))
                        driver=ctrl('underside '+key,cylinder_z(a,'Underbody tool '+key,10,0,51,x,y))
                        stem=cylinder_z(a,'Removal stem '+key,4,0,83.2,x,y)
                        # Slide a thin 7 mm open end spanner horizontally from the near edge,
                        # above the 69 mm side rail. Test filled head and handle envelope.
                        wrench=ctrl('spanner '+key,a.box('Spanner '+key,[-85 if x<0 else 8,y-6.25,72.85],[77,12.5,5.3]))
                        for s in ('L','R'):
                            test(s+' driver vs floor '+key,side(s,driver),'spine')
                            test(s+' shank vs floor '+key,side(s,stem),'spine')
                            k='bridge' if y==17 else 'carrier'
                            test(s+' withdraw through foot '+key,side(s,stem),side(s,k))
                            test(s+' wrench vs foot '+key,side(s,wrench),side(s,k))
                            test(s+' wrench vs floor '+key,side(s,wrench),'spine')
                            test(s+' wrench vs case '+key,side(s,wrench),'servo' if s=='L' else 'opposite')
                        tools.append(wrench)
                for j in [2,3]:
                    group('socket vs ties '+str(j),[tools[j]],around('capbolt',3))
            if 'skin' in jobs:
                start('Tire change and external driver approaches','wheel tread rim-ring hub')
                sleeve=a.ring('Full tire travel',246,242,111.65,185.15)
                a.repeats(sleeve,a.box('Guide through travel',[120.2,111.65,120],[1.1,73.5,6],math.pi/6),mode='join')
                ctrl('sleeve swept cover',sleeve)
                test('skin inside full travel','tread',sleeve,'cut')
                test('40 mm withdrawal and insertion',sleeve,'wheel')
                test('keys misclocked deliberately',a.pattern(sleeve,.04),'wheel',empty=False,control=True)
                for k,name in enumerate(['wheel nuts','rim nuts']):
                    radius=[37,111][k]
                    af=[7,5.5][k]
                    source=['hub','wheel'][k]
                    path=a.nut(name,af,radius,123,99,[136.2,143.5][k])
                    ctrl(name,path)
                    group(name,[path]+[a.pattern(path,i*math.pi/3) for i in range(1,6)],[source])
                for r0,rad,lo,s,name in [(0,6,142.9,'wheel','axle'),(37,4,147.5,'wheel','lugs'),(111,2.9,148.15,'rim-ring','trim')]:
                    path=a.ring(name+' driver',rad*2,0,lo,196,(r0,123))
                    ctrl(name+' driver',path)
                    test(name+' driver path',path,s)
                driver=a.ring('Axle underhead approach',12,0,138,196)
                test('washer and head down bore',driver,'wheel')
                thread=a.ring('M6 continuous shaft path',6,0,64,196)
                test('shaft in hub',thread,'hub')
                test('shaft in receiver',thread,ctrl('receiver',a.import_ref('Receiver',ROOT/files['receiver']['path'])))


            if 'rim' in jobs:
                start('Full printed wheel and screw paths','wheel tread rim-ring hub lug trim axle')
                clear('wheel/tread wheel/rim-ring tread/rim-ring hub/wheel axle/wheel')
                group('lug',around('lug',6),['wheel','hub'])
                group('trim',around('trim',6),['wheel','rim-ring'])
                start('Continuous rotation at fixed pedestal','carrier cap capbolt')
                rings=[('wheel bolts',78,70,128.7,147.5),('wheel face',102,26,138,145.3),
                   ('lug keys',67,44.9,132.5,138.2),('forks',239,92,130.3,145.3),('hub flange',86,8,130,138),
                   ('rim and tread',246,209,110,148.3),('shoulder',41,8,124,130)]
                for label,od,ide,lo,hi in rings:
                    env=ctrl(label,a.ring(label,od,ide,lo,hi))
                    for item in ['carrier','cap','capbolt']:
                        test(label+' vs '+item,env,item)
                env=a.ring('M4 reserve',78,70,127.7,147.5)
                test('extra inward millimetre',env,'carrier')
                test('extra 1.5 rejected',cp(env,[0,-.5,0]),'carrier',empty=False,control=True)
        assert sources()==r['protected'] and runtime_receipt()==r['runtime'] and files==catalog()
        for row in files.values():read(row)
        r['sources_preserved']=True
        r['findings']=[k for ctx in r['contexts'] for k,v in ctx['checks'].items() if not v['passed']]
        r['status']='findings' if r['findings'] else 'screen passed'
    except BaseException as e:
        r.update(status='interrupted',error=repr(e)[:1100])
        raise
    finally:commit()

if __name__=='__main__':run(HERE/sys.argv[1],sys.argv[2:])
