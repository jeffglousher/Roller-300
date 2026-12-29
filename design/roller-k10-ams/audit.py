"""Check the saved project, Bambu Studio slice and emitted per-object paths. Offline only."""
from arrange import *
from itertools import groupby
import hashlib
sys.path.insert(0,str(ROOT/'tools'))
from slice_wheel_coprint import audit_slice

def pin_gap(data,ox,oy):
    x=y=None
    layers=[]
    for line in data.decode().splitlines():
        if line.startswith('; CHANGE_LAYER'):layers.append(dict(half_gap=99,upper=0,lower=0))
        if line.startswith('; FEATURE: '):feature=line[11:].strip()
        if not layers or not line.startswith(('G1 ','G0 ','G2 ','G3 ')):continue
        v={a:float(b) for a,b in re.findall(r'\b([XYE])([+-]?[\d.]+)',line.split(';')[0])}
        px,py=x,y
        x,y=v.get('X',x),v.get('Y',y)
        if v.get('E',0)<=0 or not {'X','Y'}&set(v):continue
        if min(y,py)>oy+7 or max(y,py)<oy-7 or min(px,x)>ox+8 or max(px,x)<ox-29:continue
        assert line.startswith('G1 ') and feature not in ('Brim','Bridge','Internal bridge'),line
        if abs(px-x)<1e-9:lo,hi=0,1
        else:
            a,b=sorted(((ox-29-px)/(x-px),(ox+8-px)/(x-px)))
            lo,hi=max(0,a),min(1,b)
        q=[py+t*(y-py)-oy for t in (lo,hi)]
        assert q[0]*q[1]>0, (len(layers),feature,line)
        layer=layers[-1]
        layer['half_gap']=min(layer['half_gap'],*map(abs,q))
        if feature=='Outer wall' and abs(x-px)>8 and max(abs(i)for i in q)<2.1:
            layer['upper' if q[0]>0 else 'lower']+=1
    assert all(q['half_gap']==99 for q in layers[16:])
    assert len(layers)==16 and all(i['upper'] and i['lower'] and 1.56<i['half_gap']<(1.92 if j==0 else 1.8) for j,i in enumerate(layers[:16])),layers[:16]
    return dict(leg_paths=layers[:16])

def sequence(data,layout,plate,slots):
    labels={int(x.get('identify_id')):x.get('name') for x in plate.findall('object')}
    assert len(labels)==len(layout)
    selected=None
    history=[]
    purge=[]
    temp=[]
    order=[]
    blocks={}
    for i,block in enumerate(data.split(b'; CHANGE_LAYER\n')):
        if i:
            label=re.findall(rb'^; OBJECT_ID: (\d+)',block,re.M)
            assert len(label)==1 if len(layout)>1 else len(label)<=1
            obj=int(label[0]) if label else 8
            assert obj in labels
            name=layout[obj-8][0]
            assert labels[obj].split()[1]==name
            order.append(name)
            assert slots[selected]==SLOTS[name],(name,selected)
            blocks.setdefault(name,[]).append(b'; CHANGE_LAYER\n'+block)
        for match in re.finditer(rb'^[ \t]*(?:M(140|190) S(\d+)|M620 S(\d+)A|T(\d+)\b|M620\.10 A1 .*? L([-\d.]+)\b)',block,re.M):
            if match[1]:temp.append(int(match[2]))
            if match[3]:history.append(int(match[3]))
            if match[4] and int(match[4])<len(slots):
                selected=int(match[4])
                assert selected==history[-1]
            if match[5]:purge.append(float(match[5]))
    assert [name for name,_ in groupby(order)]==[n for n,x,y in layout]
    assert [slots[v] for v,_ in groupby(history)]==([3,2,1]if len(slots)==3 else [4])
    bed=70 if len(slots)==3 else 35
    assert set(temp)=={0,bed} and temp[-1]==0 and 0 not in temp[:-1]
    assert len(purge)==len(slots)-1 and all(abs(v*math.pi*(1.75/2)**2-360)<.01 for v in purge)
    rows=[]
    for name,x,y in layout:
        part=b''.join(blocks[name])
        heights=[float(h)for h in re.findall(rb'^; Z_HEIGHT: ([\d.]+)',part,re.M)]
        assert len(heights)==len(blocks[name]) and all(abs(h-.2*j)<.001 for j,h in enumerate(heights,1))
        tool=slicer.inspect_gcode(part)
        assert tool['support_xy_moves']==0
        assert ('Brim' in tool['positive_xy_moves_by_feature'])==(name not in ('key','tool'))
        row=dict(name=name,slot=SLOTS[name],center_mm=[x,y],layers=len(heights),last_z_mm=heights[-1],
                 features=tool['positive_xy_moves_by_feature'],inspection_layers=tool['flagged_layers'])
        if name=='key':
            row['split']=pin_gap(part,x+1.2,y)
        rows.append(row)
    return dict(order=rows,bed_commands_C=temp,ams_logical_selection_zero_based=history,flush_lengths_mm=purge)

def check(folder,k,layout):
    slots=sorted({SLOTS[key]for key,x,y in layout})
    src,out,result,preview=[folder/(k+ext)for ext in ('.3mf','.gcode.3mf','.json','.png')]
    r=load(result)
    native,=r['sliced_plates']
    assert r['return_code']==0 and not native['warning_message']
    with ZipFile(out)as z:
        assert z.testzip() is None and preview.read_bytes()==z.read('Metadata/plate_1.png')
        data=z.read('Metadata/plate_1.gcode')
        assert hashlib.md5(data).hexdigest().lower()==z.read('Metadata/plate_1.gcode.md5').decode().strip().lower()
        c=json.loads(z.read(CONF))
        plate,=ET.fromstring(z.read('Metadata/slice_info.config')).findall('plate')
        meta={m.get('key'):m.get('value')for m in plate.findall('metadata')}
        assert not plate.findall('warning') and meta['outside']==meta['support_used']=='false'
        bed=json.loads(z.read('Metadata/plate_1.json'))
        assert bed['is_seq_print'] and min(bed['bbox_all'][:2])>3 and max(bed['bbox_all'][2:])<253
        assert len(bed['bbox_objects'])==len(layout)
        assert [o['name'].split()[1]for o in bed['bbox_objects']]==[n for n,x,y in layout]
        if layout==PETG:assert (folder/'top.png').read_bytes()==z.read('Metadata/top_1.png')
    settings_expected=dict(print_sequence='by object',printer_settings_id='Bambu Lab X2D 0.4 nozzle',
        curr_bed_type='Textured PEI Plate',layer_height='0.2',wall_loops='4',enable_support='0',
        enable_prime_tower='0',sparse_infill_density='15%',sparse_infill_pattern='gyroid',
        bottom_shell_layers='3',top_shell_layers='5',brim_type='outer_only',brim_width='3',
        filament_settings_id=[NAMES[i-1]+' @BBL X2D 0.4 nozzle'for i in slots],
        filament_ids=[['GFG00','GFG00','GFG01','GFU02'][i-1]for i in slots],
        filament_colour=[SWATCH[i-1]for i in slots],filament_map=['1']*len(slots),
        filament_nozzle_map=['1']*len(slots),physical_extruder_map=['1','0'])
    for key,val in settings_expected.items():assert c[key]==val,(key,c[key],val)
    seq=sequence(data,layout,plate,slots)
    geo=slicer.verify_sliced_geometry(src,out)
    for (name,x,y),row,part in zip(layout,seq['order'],geo['normal_parts'],strict=True):
        (x0,x1),(y0,y1),(z0,z1)=part['placed_xyz_bounds_mm']
        assert max(abs((x0+x1)/2-x),abs((y0+y1)/2-y),abs(z0))<.001
        assert abs(z1-row['last_z_mm'])<.101
        if name.startswith('bearing'):
            assert abs(x1-x0-62)<.02 and abs(y1-y0-62)<.02 and abs(z1-14)<.001
    with tempfile.TemporaryDirectory(dir=D)as t:
        audit=audit_slice(Path(t),out,result)
    assert audit['slice_consumption_valid'] and audit['material_changes']==len(slots)-1
    for slot,item,rate in zip(slots,audit['filaments'],c['filament_cost'],strict=True):
        item['slot']=slot
        item['profile_price_per_kg']=float(rate)
        assert item['support_g']==item['prime_tower_g']==0
    return dict(files=[ref(p)for p in (src,out,result,preview)],gcode_sha256=sha(data),
                settings=settings_expected,bed_bbox_mm=bed['bbox_all'],paths=seq,geometry=geo,
                seconds=int(meta['prediction']),filaments=audit['filaments'],changes=audit['material_changes'],
                grams=audit['total_filament_g'],estimated_USD=audit['filament_cost_USD'])

def run(folder):
    assert __debug__
    orig=load(PR/'plates.json')
    rings=load(D/'rings/build.json')
    assert rings['status']=='replayed'
    for p in rings['inputs']+[rings['model']]:read(p)
    files=[ref(folder/'top.png'),ref(PR/'plates.json'),ref(D/'rings/build.json'),ref(D/'arrange.py'),ref(D/'audit.py')]
    for name in SLOTS:
        if name in rings['parts']:
            files.append(rings['parts'][name]['stl'])
        else:files.append(orig['plates'][name]['project'])
    for f in files:read(f)
    assert orig['exe']==digest(EXE) and orig['engine']==digest(slicer.INSTALL/'BambuStudio.dll')
    jobs={k:check(folder,k,layout)for k,layout in JOBS.items()}
    for f in files:read(f)
    sums={v:sum(j[v]for j in jobs.values())for v in ('seconds','grams','estimated_USD','changes')}
    sums['brims_g']=sum(m['brim_g']for j in jobs.values()for m in j['filaments'])
    sums['total_minus_main_g']=sum(m['total_used_g']-m['main_used_g']for j in jobs.values()for m in j['filaments'])
    print(sums)
    return dict(inputs=files,studio_exe=orig['exe'],studio_engine=orig['engine'],plates=jobs,total=sums,
                submission=False,physical_test=False)
if __name__=='__main__':
    assert len(sys.argv)==2
    report=run(Path(sys.argv[1]).resolve())
    file=Path(sys.argv[1])/'verification.json'
    if file.exists():assert load(file)==report
    else:save(file,report)
