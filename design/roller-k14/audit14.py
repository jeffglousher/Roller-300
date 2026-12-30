"""Revalidate by-object X2D jobs with a dedicated two-wall TPU preset."""
from k14 import *
from audit11 import hashlib, ET, CONF, ZipFile, NAMES, SWATCH, tempfile, audit_slice, sequence
from flex13 import profile
def check(folder,k,layout,stock,slots_by_name):
    assert __debug__
    slots=sorted({slots_by_name[key]for key,x,y in layout})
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
    if slots==[4]:
        settings_expected.update(profile(2,35))
        assert [item[0]for item in layout]==['cushion','liner']
    with ZipFile(src)as z:
        editable=json.loads(z.read(CONF))
        if slots==[4]:
            ob=ET.fromstring(z.read('Metadata/model_settings.config')).findall('object')
            assert [[m.get('value')for m in obj.findall('metadata')if m.get('key')=='sparse_infill_density']for obj in ob]==[[],['45%']]
            assert [obj.find("metadata[@key='name']").get('value')for obj in ob]==['K14 cushion','K14 liner']
    for key,val in settings_expected.items():assert editable[key]==val,(key,editable[key],val)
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
