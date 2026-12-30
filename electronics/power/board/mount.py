"""E04-C rear carrier and connector study. Creates only a new, isolated Limo document.
KiCad X right, Y up, Z away from PCB. Chassis X forward, Z up. Millimetres.
"""
from pathlib import Path
import sys,math,csv,itertools,hashlib,json
here=Path(__file__).resolve().parent
root=here.parents[2]
sys.path.insert(0,str(root/'design/modular-drive'))
from common import Maker,NativeCadClient,ref,read,load,save,view,replay,find_base64,cylinder_z
from validate_added_material_drive_sweep import occurrence_map

def box(bounds):
    return [bounds['bbox_min'],bounds['bbox_max']]
def shift(b,d):
    return [[x+y for x,y in zip(pt,d)] for pt in b]
def envelope(bounds):
    return [[fn(t) for t in zip(*(b[i]for b in bounds))]for i,fn in enumerate((min,max))]
def clearance(a,b):
    return round(math.sqrt(sum(max(0,l-h,u-t)**2 for l,t,u,h in zip(*a,*b))),3)
def radius(a):
    return max(math.hypot(x,z-123)for x in [a[0][0],a[1][0]]for z in [a[0][2],a[1][2]])
def move(loc):return [-57-loc[2],43-loc[0],132+loc[1]]
def fixture():
    # One windowed frame, common four-post printed base. Both ear holes are provisional.
    plate=a.box('Back plate',[-2,-2,-10],[90,60,3.2])
    a.combine(plate,a.box('Ventilation',[9,8,-12],[68,40,8]),'cut')
    for i,x in enumerate((-7,82)):
        a.combine(plate,a.box('Ear '+str(i),[x,20,-10],[11,16,3.2]))
        a.combine(plate,cylinder_z(a,'Anchor '+str(i),3.6,-11,-6,(-3 if i==0 else 89),28),'cut')
    for i,(x,y) in enumerate(itertools.product((4,82),(4,52))):
        a.combine(plate,cylinder_z(a,'Post '+str(i),8,-7.05,0,x,y))
        a.combine(plate,cylinder_z(a,'Clearance '+str(i),3.45,-11,1,x,y),'cut')
        key='Nut '+str(i)
        corners=[(x+math.cos(j*math.pi/3)*5.9/math.sqrt(3),y+math.sin(j*math.pi/3)*5.9/math.sqrt(3)) for j in range(6)]
        a.rectangle(key,corners,'xy')
        a.call('solid_extrude',dict(sketch_name=key,profile_indices=[0],operation='new_body',
            extent=dict(type='symmetric',distance=3.4),taper_angle_deg=0,flip=False,target_body_ids=[]))
        nut=a.added()
        a.move(nut,[0,0,-9])
        a.combine(plate,nut,'cut')
    _,raw=find_base64(a.call('solid_export_step',dict(body_ids=[plate])))
    (dest/'Bracket.step').write_bytes(raw)
    return plate

def placed(name,body,rgb):
    a.call('solid_move_copy',dict(body_ids=[body],translation=dict(zip('xyz',move([0,0,0]))),
        rotation=[.5,-.5,-.5,.5],pivot=dict(x=0,y=0,z=0),copy=False))
    return color(name,body,rgb)
def color(name,body,rgb):
    ids[name]=body
    a.call('set_body_appearance',dict(body_id=body,color=dict(zip('rgba',(*rgb,255))),material_name='Review',
        brand='E04',color_name=name,filament_type='Reference',filament_id=None,density_g_cm3=None,diameter_mm=1.75))
    return body
def block(name,b,rgb):
    return color(name,a.box(name,b[0],[v-u for u,v in zip(*b)]),rgb)
def local_gauge(name,origin,size,rgb):
    return placed(name,a.box(name,origin,size),rgb)
def connector(k,origin,size,rgb):
    # Each JR body mates over three square posts. Include cavities to measure
    # surrounding clearance, without treating the intended pin insertion as a collision.
    if k not in ('J5','J6','J7','J8'):return local_gauge(k,origin,size,rgb)
    x,y,z=[v+w/2 for v,w in zip(origin,size)]
    socket=a.box(k,origin,size)
    a.combine_many(socket,[a.box(k+' contact '+str(i),[x+2.54*i-.7,y-.7,4],[1.4,1.4,8])for i in [-1,0,1]],'cut')
    return placed(k,socket,rgb)

def dims():
    rows={r['Reference']:r for r in csv.DictReader((here/'placement.csv').open())}
    centers={k:[float(r['Center '+axis+' mm'])for axis in 'XY'] for k,r in rows.items() if k.startswith('J')}
    for k,v in centers.items():
        x,y=v
        if k=='J3':
            assert float(rows[k]['Anchor Y mm'])==43.01
            yield k,[x-8.25,56,-.5],[16.5,28,12],(35,147,170)
            continue
        w,h,start,end=({'J1':(11,6.4,7.8,23),'J2':(8,13,13.5,32),'J4':(9,14,14.6,34)}
                       .get(k,(8.4,4,4.25,21)))
        yield k,[x-w/2,y-h/2,start],[w,h,end-start],((210,125,42) if k in ('J2','J4') else
            (61,151,111) if k in ('J5','J6') else (35,147,170))

def footprint_check():
    # Full frame and both handed sets including wheels. Exclude loose study coupons.
    chassis={f'{side}.{k}':box(machine['poses'][str(i)]) for side in ('left','right','singles')
             for k,i in machine[side].items() if k not in ('frame-coupon','wheel-center')}
    hub={name:shift(box(rig['poses'][str(i)]),[-33,0,0]) for name,i in rig['parts'].items()}
    pack={r['label'][9:]:box(r['result_metrics'])for r in battery['groups'][0]['native_boolean_ledger']
          if r['label'] in ['positive battery envelope','positive cradle','positive hood','positive tray']}
    assert len(pack)==4
    return chassis,hub,pack

if __name__=='__main__':
    assert __debug__
    dest=here/(sys.argv[1] if len(sys.argv)>1 else 'mount')
    assert dest.resolve().parent==here
    dest.mkdir()
    inputs=[root/'design/roller-k9/review/views.json',here.parents[1]/'hub-r09/installed/assembly.json',
        root/'design/roller-kit/revision.json',here/'placement.csv',here/'Power.step',here/'Power.kicad_pcb',here/'mount.py']
    machine,rig,battery=[load(p) for p in inputs[:3]]
    for d in [machine,rig]:read(d['model'])
    read(machine['files']['frame'])
    assert load(here/'mechanical.json')['step_sha256']==ref(here/'Power.step')['sha256']
    chassis,hub,pack=footprint_check()
    check={'sources':list(map(ref,inputs)),'release':False,'units':'mm','chassis_mount_confirmed':False,
       'mapping':'STEP (x,y,z) -> chassis (-57-z,43-x,132+y)','old_battery':pack['battery envelope'],
       'bounds_checked':dict(K9=len(chassis),R09=len(hub),battery=2),'plugs':'rigid allowance boxes, no flexible cables'}
    ids={}
    with NativeCadClient(timeout_seconds=150) as c:
        a=Maker(c)
        placed('Tray',fixture(),(62,86,119))
        print('Tray exported',flush=True)
        for i,(x,y) in enumerate(itertools.product((4,82),(4,52))):
            placed('Head'+str(i),cylinder_z(a,'Head '+str(i),7,1.61,5.25,x,y),(212,218,225))
        for k,origin,size,rgb in dims():connector(k,origin,size,rgb)
        module=list(ids.values())
        color('K9 frame',a.import_ref('K9 frame',root/machine['files']['frame']['path']),(128,141,155))
        block('R09 perimeter',envelope(list(hub.values())),(108,131,160))
        block('Pack',pack['battery envelope'],(198,156,93))
        block('Battery cradle',pack['cradle'],(130,134,141))
        module.append(placed('E04',a.import_ref('E04',here/'Power.step'),(155,181,160)))
        view(c,'01 Rear service',module,[-232,54,215],[-62,0,160])
        view(c,'02 Installed',ids.values(),[-285,-211,278],[-20,0,151])
        view(c,'03 Two mounting ears',[ids['Tray']],[-215,-72,248],[-50,0,160])
        view(c,'04 Unplugged',[ids[k] for k in ids if not k.startswith('J')],[-316,126,261],[-32,0,157])
        c.call('recall_named_view',dict(name='01 Rear service'))
        c.call('project_set_visibility',dict(hidden_body_ids=[i for i in ids.values() if i not in module],
            hidden_sketch_names=[s['name'] for s in json.loads(c.call('cad_project_model',{})['value'])['sketches']],hidden_datum_plane_ids=[]))
        path=dest/'Rear.limo'
        doc=json.loads(a.save(path))
        check.update(features=len(doc['document']['history']['features']),model=ref(path),mount=ref(dest/'Bracket.step'),parts=ids)
        print('Saved',check['features'],flush=True)
        c.call('cad_new_project',{})
        replay(c,path)
        poses={p['id']:box(p)for p in a.bodies()}
        assert set(poses)==set(ids.values())
        occ=occurrence_map(c)
        bounds={k:poses[i] for k,i in ids.items() if i in module}
        check['module_boxes']=bounds
        assert max(abs(x-y) for x,y in zip(sum(bounds['E04'],[]),[-71.395,-43,132,-54.799,43,188]))<.08
        check['native_near_pairs']=[]
        for k,j in itertools.combinations(bounds,2):
            if clearance(bounds[k],bounds[j])>1:continue
            r=c.call('assembly_interference_check',dict(occurrence_ids=[occ[ids[k]],occ[ids[j]]],clearance_threshold_mm=1000))
            assert r['exact'] and len(r['pairs'])==1
            pair=r['pairs'][0]
            check['native_near_pairs'].append([k,j,round(pair['minimum_clearance_mm'],3),pair['interfering']])
        print('Contacts',check['native_near_pairs'],flush=True)
    check['screen']={}
    for label,parts in [('frame_and_drive',chassis),('brain',hub),('pack_and_cradle',{k:pack[k]for k in ('cradle','battery envelope')})]:
        check['screen'][label]=min((clearance(u,v),k,j) for k,u in bounds.items() for j,v in parts.items())
    check['tire_radius_margin']=round(123-max(radius(b)for b in bounds.values()),2)
    check['plug_gap']=min((clearance(bounds[k],bounds[j]),k,j) for k,j in itertools.combinations([k for k in bounds if k.startswith('J')],2))
    check['release_travel']={}
    for k,v in bounds.items():
        if not k.startswith('J'):continue
        delta=[0,0,15] if k=='J3' else [-15,0,0]
        sweep=envelope([v,shift(v,delta)])
        others={**chassis,**hub,'pack':pack['battery envelope'],'cradle':pack['cradle'],
               **{n:b for n,b in bounds.items() if n!=k and n!='E04'}}
        if k=='J3':
            # A full tray AABB includes the empty space between the posts.
            # Split it into the continuous back web and all four post bounds.
            del others['Tray']
            others['Web']=[[-50.2,-50,130],[-47,50,190]]
            for x,y in itertools.product((4,82),(4,52)):
                others[f'post {x},{y}']=[move([x+4,y-4,0]),move([x-4,y+4,-7.05])]
        gap=min((clearance(sweep,b),j) for j,b in others.items())
        check['release_travel'][k]=dict(delta=delta,min_gap=gap,tire_margin=round(123-radius(sweep),2))
    print(check['screen'],check['tire_radius_margin'],check['plug_gap'],check['release_travel'])
    save(dest/'fit.json',check)
    assert len(check['native_near_pairs'])>=14
    assert not any(hit for *_,hit in check['native_near_pairs'])
    assert all(d>0 for d,_,_ in check['screen'].values()) and check['tire_radius_margin']>0
    assert all(r['min_gap'][0]>0 for r in check['release_travel'].values())
