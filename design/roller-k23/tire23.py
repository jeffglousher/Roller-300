"""Full-size K23 TPU tire. Retain the original 3 mm brim rejection and test a smaller brim."""
from plate23 import *
from audit11 import CONF,ET,hashlib
old=D/'rejected'/'tread'
name='K23-tread'
layout=JOBS['tread']

def paths(folder):
    return [folder/(name+ext)for ext in ('.3mf','.gcode.3mf','.json','.png')]

def inspect(folder,width,accepted):
    src,out,result,preview=paths(folder)
    r=load(result)
    native,=r['sliced_plates']
    assert r['return_code']==0 and not native['warning_message']
    with ZipFile(out)as z:
        assert z.testzip() is None and preview.read_bytes()==z.read('Metadata/plate_1.png')
        assert (folder/(name+'-top.png')).read_bytes()==z.read('Metadata/top_1.png')
        data=z.read('Metadata/plate_1.gcode')
        assert hashlib.md5(data).hexdigest().lower()==z.read('Metadata/plate_1.gcode.md5').decode().strip().lower()
        c=json.loads(z.read(CONF))
        plate,=ET.fromstring(z.read('Metadata/slice_info.config')).findall('plate')
        meta={m.get('key'):m.get('value')for m in plate.findall('metadata')}
        assert not plate.findall('warning') and meta['outside']==meta['support_used']=='false'
        bed=json.loads(z.read('Metadata/plate_1.json'))
        assert bed['is_seq_print'] and len(bed['bbox_objects'])==1
        assert bed['bbox_objects'][0]['name'].split()[1]=='tread'
        margin=min(*bed['bbox_all'][:2],*(256-x for x in bed['bbox_all'][2:]))
        assert (margin>3)==accepted
    with ZipFile(src)as z:editable=json.loads(z.read(CONF))
    settings=dict(print_sequence='by object',printer_settings_id='Bambu Lab X2D 0.4 nozzle',
        curr_bed_type='Textured PEI Plate',layer_height='0.2',wall_loops='4',enable_support='0',
        enable_prime_tower='0',sparse_infill_density='15%',sparse_infill_pattern='gyroid',
        bottom_shell_layers='3',top_shell_layers='5',brim_type='outer_only',brim_width=width,
        filament_settings_id=['Bambu TPU for AMS @BBL X2D 0.4 nozzle'],filament_ids=['GFU02'],
        filament_colour=[audit11.SWATCH[3]],filament_map=['1'],filament_nozzle_map=['1'],physical_extruder_map=['1','0'])
    for k,v in settings.items():assert c[k]==editable[k]==v,(k,c[k],editable[k],v)
    audit11.SLOTS={'tread':4}
    seq=audit11.sequence(data,layout,plate,[4])
    geo=audit11.slicer.verify_sliced_geometry(src,out)
    mesh,=audit11.slicer.verify_sliced_geometry.__globals__['placed_normal_meshes'](src)
    v=items()['tread']
    read(v['stl'])
    raw=print11.slicer.create_project.__globals__['read_stl'](ROOT/v['stl']['path'])
    pts=[(x,-z,y)for t in raw for x,y,z in t]
    lo=list(map(min,zip(*pts)))
    hi=list(map(max,zip(*pts)))
    offset=[128-(lo[0]+hi[0])/2,128-(lo[1]+hi[1])/2,-lo[2]]
    err=max(abs(p[i]+offset[i]-q[i]) for p,q in zip(pts,(p for t in mesh for p in t),strict=True)for i in range(3))
    assert err<1e-4 and geo['passed'] and abs(seq['order'][0]['last_z_mm']-30.10)<.101
    seq['order'][0].update(stl=v['stl'],pose=v['pose'],max_source_error_mm=err)
    with tempfile.TemporaryDirectory(dir=D)as t:audit=audit11.audit_slice(Path(t),out,result)
    assert audit['slice_consumption_valid'] and audit['material_changes']==0
    item,=audit['filaments']
    assert item['support_g']==item['prime_tower_g']==0
    return dict(files=[ref(p)for p in (src,out,result,preview)],gcode_sha256=sha(data),settings=settings,
                bed_bbox_mm=bed['bbox_all'],margin_mm=margin,margin_pass=accepted,paths=seq,geometry=geo,
                seconds=int(meta['prediction']),filaments=audit['filaments'],changes=0,
                grams=audit['total_filament_g'],estimated_USD=audit['filament_cost_USD'])

def main(build):
    folder=D/'tire'
    orig=load(K15/'pack/verified.json')
    assert ams.digest(ams.EXE)==orig['exe'] and ams.digest(ams.EXE.parent/'BambuStudio.dll')==orig['engine']
    rejected=inspect(old,'3',False)
    src,out,result,preview=paths(folder)
    if build:
        folder.mkdir()
        with ZipFile(paths(old)[0])as z,ZipFile(src,'x',ZIP_DEFLATED)as f:
            for n in z.namelist():
                raw=z.read(n)
                if n==CONF:
                    cfg=json.loads(raw)
                    cfg['brim_width']='1.5'
                    raw=json.dumps(cfg).encode()
                f.writestr(n,raw)
        with tempfile.TemporaryDirectory(dir=D)as t:save(result,ams.slice(src,Path(t),out))
        with ZipFile(out)as z:
            preview.write_bytes(z.read('Metadata/plate_1.png'))
            (folder/(name+'-top.png')).write_bytes(z.read('Metadata/top_1.png'))
    job=inspect(folder,'1.5',True)
    record=dict(job=job,rejected=rejected,script=ref(Path(__file__)),parent=ref(K15/'pack/verified.json'),bridges=bridges(job))
    if build:save(folder/'verified.json',record)
    assert load(folder/'verified.json')==record
    print(job['grams'],job['seconds'],job['margin_mm'])
if __name__=='__main__':
    assert __debug__ and sys.argv[1:]in ([],['--build'])
    main(bool(sys.argv[1:]))
