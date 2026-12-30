"""Verify the delivered two-drive plate. Run py -B check25.py without arguments."""
from packed25 import *
import geometry25, paths25, cmath, hashlib, io, contextlib
from screen25 import metrics
F=D/'twin'
P=F/(NAME+'.3mf')
S=F/(NAME+'.gcode.3mf')
SETTINGS=dict(print_sequence='by layer', printer_settings_id='Bambu Lab X2D 0.4 nozzle',
    curr_bed_type='Textured PEI Plate', layer_height='0.2', wall_loops='1', enable_support='0',
    enable_prime_tower='0', sparse_infill_density='5%', sparse_infill_pattern='gyroid',
    bottom_shell_layers='3', top_shell_layers='5', brim_type='no_brim', brim_width='0',
    filament_settings_id=['Bambu PETG Basic @BBL X2D 0.4 nozzle'],enable_arc_fitting='0')

def settings(c,meta):
    assert {k:c[k]for k in SETTINGS}==SETTINGS
    expected={'K25 '+n:k for n,k,*_ in LAYOUT}
    for obj in meta.findall('object'):
        tag=obj.find("metadata[@key='name']").get('value')
        key=expected.pop(tag)
        part,=obj.findall('part')
        assert part.get('subtype')=='normal_part'
        assert obj.find("metadata[@key='extruder']").get('value')=='1'
        for m in obj.findall('.//metadata'):
            k=m.get('key')
            if k=='brim_type':assert m.get('value')==('outer_only' if key in ('receiver','frame')else 'no_brim')
            elif k=='brim_width':assert float(m.get('value'))=={'receiver':2.5,'frame':2}.get(key,0)
            elif k in SETTINGS:raise ValueError('Unexpected override '+k)
    assert not expected and len(meta.findall('plate'))==1

def pitch(layers,key,x,y):
    # First angular harmonic of inner or outer thread centerline, excluding lead-ins.
    # A full turn every 16 layers is a 3.2 mm pitch with the 0.20 mm process.
    start,end=(369,410)if key=='receiver'else (46,81)
    angles=[]
    for j in range(start,end+1):
        pts=[complex(u-x,v-y)for (u,v,_,_),feature in paths25.lines(layers[j-1])
             if feature in ('Outer wall','Overhang wall')and math.hypot(u-x,v-y)<14]
        assert len(pts)>70
        lo,hi=min(map(abs,pts)),max(map(abs,pts))
        assert 1.10<hi-lo<1.21
        wave=sum(p/abs(p)*(abs(p)-(lo+hi)/2)for p in pts)/len(pts)
        assert abs(wave)>.25
        angles.append(math.degrees(cmath.phase(wave)))
    def wrap(deg):return (deg+180)%360-180
    steps=[wrap(b-a) for a,b in zip(angles,angles[1:])]
    repeat=max(abs(wrap(a-b)) for a,b in zip(angles,angles[16:]))
    assert min(steps)>10 and max(steps)<35 and repeat<9,(key,min(steps),max(steps),repeat)
    return dict(layers=[start,end],turn_layers=16,pitch_mm=3.2,repeat_error_deg=round(repeat,3))

def temperature(raw,t):
    codes=list(map(int,re.findall(rb'^[ \t]*M1[49]0 S(\d+)',raw,re.M)))
    assert len(codes)>1 and codes[-1]==0 and set(codes[:-1])=={t}
    return codes

def controls():
    bed=load(D/'bed.json')
    assert bed['runtime']==engine() and bed['code']==0 and bed['changes']==1
    assert bed['first_layer']==bed['setpoints']==['70','35']
    assert set(bed['bed_commands_C'])=={70,0} and bed['sequence']=='by object'
    for item in [bed['script']]+bed['inputs']:read(item)
    r=D/'rejected'
    for f,p in [(F,P),(r,r/'plate'/(NAME+'.3mf.rejected'))]:
        t=load(f/'sequential.json')
        assert t['source']['sha256']==ref(p)['sha256'] and t['result']['return_code']==-63
        assert t['engine']==bed['runtime']['engine']
    assert load(r/'plate/slice.json')['return_code']==-101
    trials={}
    for f in sorted(D.glob('*-*.json')):
        trial=load(f)
        assert trial['source']==ref(P) and trial['script']==ref(D/'screen25.py')
        if 'unverified' not in trial:
            assert trial['applied']==['1',trial['pattern'],str(trial['density'])+'%']
            assert not trial['code'] and not trial['warning'] and set(trial['max_intervals'])==set(paths25.LABELS.values())
        trials[f.stem]=ref(f)
    assert len(trials)==7
    return dict(trials=trials,controls=[ref(p)for p in [D/'bed.json',F/'sequential.json',r/'sequential.json',r/'plate/slice.json']])

def check():
    assert __debug__
    assert PREV['review']==old.assembly()
    flex=PREV['plates']['flex']
    for k in ('project','slice','report'):read(flex[k])
    with ZipFile(ROOT/flex['slice']['path'])as z:temperature(z.read('Metadata/plate_1.gcode'),35)
    for path in [P,S]:
        with ZipFile(path)as z:
            assert z.testzip() is None
            settings(json.loads(z.read(CONF)),ET.fromstring(z.read(META)))
    with ZipFile(S)as z:
        g=z.read('Metadata/plate_1.gcode')
        assert hashlib.md5(g).hexdigest().upper()==z.read('Metadata/plate_1.gcode.md5').decode()
        for view in ('plate','top'):assert (F/(view+'.png')).read_bytes()==z.read('Metadata/'+view+'_1.png')
        info=ET.fromstring(z.read('Metadata/slice_info.config'))
        assert [(int(o.get('identify_id')),o.get('name'),o.get('skipped'))for o in info.findall('plate/object')]==[
            (i,'K25 '+name,'false')for i,name in paths25.LABELS.items()]
        codes=temperature(g,70)
    result=load(F/'slice.json')
    assert result['return_code']==0 and len(result['sliced_plates'])==1
    assert result['wall_loops']==1 and result['sparse_infill_density']==5
    with tempfile.TemporaryDirectory(dir=D)as t:
        stats=audit11.audit_slice(Path(t),S,F/'slice.json')
    f,=stats['filaments']
    assert f['material']=='PETG' and f['support_g']==f['prime_tower_g']==0 and f['brim_g']>0
    assert stats['total_layer_count']==452 and stats['slice_consumption_valid']
    assert not stats['material_changes'] and not stats['warning_message']
    bed=stats['bed_layout']
    assert not bed['is_seq_print'] and [o['name']for o in bed['bbox_objects']]==['K25 '+v for v in paths25.LABELS.values()]
    a,b,c,d=bed['bbox_all']
    margin=min(a,b,256-c,256-d)
    assert margin>3.7
    print('Bed and settings verified',margin,f['brim_g'],flush=True)
    layers=paths25.separate(g)
    threads={n:pitch(layers[n],key,x,y)for n,key,x,y,_ in LAYOUT if key in ('receiver','nut')}
    print('Thread paths',threads,flush=True)
    with contextlib.redirect_stdout(io.StringIO()):paths25.run()
    paths=load(F/'paths.json')
    assert paths['gcode']==sha(g)
    alt=controls()
    grams=stats['total_filament_g']
    seconds=int(stats['saved_slice_metadata']['prediction'])
    subtotal=dict(grams=grams,seconds=seconds,cost_USD=stats['filament_cost_USD'])
    total={k:v+flex[k]for k,v in subtotal.items()}
    baseline=PREV['totals']['full_queue']
    saved={k:baseline[k]-v for k,v in total.items()}
    print('PETG, combined and saved',subtotal,total,saved,flush=True)
    geo=geometry25.trace(P,S)
    return dict(runtime=engine(),scripts=[ref(D/k)for k in ['packed25.py','geometry25.py','check25.py','paths25.py']],
                k24=ref(old.D/'register.json'),files=[ref(p)for p in [P,S,F/'slice.json',F/'paths.json',F/'top.png',F/'plate.png']],
                geometry=geo,settings=SETTINGS,bed_C=codes,margin_mm=margin,thread_paths=threads,
                bridge_interval_mm=metrics(paths['parts']),filament=f,PETG=subtotal,TPU=flex,total=total,saved_vs_full_k24=saved,
                scope='Offline one-wall fit screen only. No physical print or powered approval.',**alt)

if __name__=='__main__':
    assert sys.argv[1:]in ([],['--record'])
    path=D/'verified.json'
    result=check()
    if sys.argv[1:]:
        assert not path.exists()
        save(path,result)
    assert result==load(path)
    print('Verified both drives, 16 parts on one PETG plate, 4 separate TPU inserts.')
