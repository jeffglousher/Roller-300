"""Recheck K11 sequential X2D paths including the selected AMS profiles."""
from print11 import *
from itertools import groupby
import re,hashlib,math
sys.path.insert(0,str(ROOT/'tools'))
from slice_wheel_coprint import audit_slice
from audit import pin_gap
NAMES,SWATCH=ams.NAMES,ams.SWATCH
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
    assert [slots[v] for v,_ in groupby(history)]==[i for i,_ in groupby(SLOTS[n] for n,x,y in layout)]
    bed=35 if slots==[4] else 70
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
        assert (folder/(k+'-top.png')).read_bytes()==z.read('Metadata/top_1.png')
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
    meshes=slicer.verify_sliced_geometry.__globals__['placed_normal_meshes'](src)
    for (name,x,y),row,part,mesh in zip(layout,seq['order'],geo['normal_parts'],meshes,strict=True):
        v=stock()[name]
        read(v['stl'])
        row.update(stl=v['stl'],pose=v['pose'])
        globals_=slicer.create_project.__globals__
        raw=globals_['read_stl'](ROOT/v['stl']['path'])
        mat=globals_['MATRICES'][v['pose']]
        pts=[[sum(p[j]*mat[3*j+i] for j in range(3))for i in range(3)]for t in raw for p in t]
        lo=[min(p[i]for p in pts)for i in range(3)]
        hi=[max(p[i]for p in pts)for i in range(3)]
        offset=[x-(lo[0]+hi[0])/2,y-(lo[1]+hi[1])/2,-lo[2]]
        err=max(abs(p[i]+offset[i]-q[i]) for p,q in zip(pts,(v for t in mesh for v in t),strict=True)for i in range(3))
        assert err<1e-4,(name,err)
        row.update(max_source_error_mm=err)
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


def run():
    r=dict(plates={},script=ref(Path(__file__)),source=ref(D/'print11.py'),exe=ams.digest(ams.EXE),
           engine=ams.digest(ams.EXE.parent/'BambuStudio.dll'),helper=ref(ams.D/'arrange.py'))
    for job,layout in JOBS.items():
        print(job,flush=True)
        r['plates'][job]=check(D/'plates',job,layout)
    for key in ['grams','seconds','estimated_USD','changes']:
        r[key]=sum(p[key] for p in r['plates'].values())
        print(key,r[key])
    return r

if __name__=='__main__':
    assert __debug__
    result=run()
    path=D/'plates/verified.json'
    if sys.argv[1:]==['--record']:
        assert not path.exists()
        save(path,result)
    else:assert load(path)==result
