"""Both pairs on one TPU for AMS plate, retaining the qualified K14 free shapes."""
import plate24
from plate23 import *
import audit14,flex13
from audit14 import ET,CONF,slicer,audit_slice,hashlib
D=plate24.D
F=D/'flex'
NAME='K24-flex'
PLAN=[('cushion-L',56,55),('liner-L',192,55),('cushion-R',56,191),('liner-R',192,191)]
def setup(build):
    assert __debug__
    src,out,info,pic=[F/(NAME+ext)for ext in ('.3mf','.gcode.3mf','.json','.png')]
    helper=D.parent/'roller-k14/plates/verified.json'
    parent=load(helper)
    assert ams.digest(ams.EXE)==parent['exe'] and ams.digest(ams.EXE.parent/'BambuStudio.dll')==parent['engine']
    prior=parent['plates']['02-TPU-gyroid']
    template=ROOT/prior['files'][0]['path']
    for v in prior['files']:read(v)
    for h in (print11,audit11):
        h.D=D
        h.JOBS={NAME:PLAN}
        h.SLOTS={n:4 for n,x,y in PLAN}
        h.stock=lambda:{n:PRE['installed'][n[:-2]]for n,x,y in PLAN}
    if build:
        F.mkdir()
        with tempfile.TemporaryDirectory(dir=D) as t:
            staging=Path(t)/'assembly.3mf'
            preset=Path(t)/'preset.3mf'
            print11.make(staging,PLAN,Path(t))
            flex13.modify(staging,preset,flex13.profile(2,35))
            with ZipFile(preset)as a,ZipFile(src,'x',ZIP_DEFLATED)as b:
                for n in a.namelist():
                    raw=a.read(n)
                    if n in (XML,META):
                        raw=raw.replace(b'K11 assembly',NAME.encode()).replace(b'K11 ',b'K24 ')
                    if n==META:
                        cfg=ET.fromstring(raw)
                        for obj in cfg.findall('object'):
                            if obj.find("metadata[@key='name']").get('value').startswith('K24 liner-'):
                                obj.insert(0,ET.Element('metadata',key='sparse_infill_density',value='45%'))
                        raw=ET.tostring(cfg,encoding='utf-8',xml_declaration=True)
                    b.writestr(n,raw)
            result=ams.slice(src,Path(t),out)
            save(info,result)
            print(result['sliced_plates'][0]['warning_message'],flush=True)
            with ZipFile(out)as z:
                pic.write_bytes(z.read('Metadata/plate_1.png'))
                (F/(NAME+'-top.png')).write_bytes(z.read('Metadata/top_1.png'))
    assert load(info)['return_code']==0 and not load(info)['sliced_plates'][0]['warning_message']
    settings=prior['settings']
    assert settings['wall_loops']=='2' and settings['sparse_infill_density']=='35%'
    for path in [src,out]:
        with ZipFile(path)as z:
            assert z.testzip() is None
            c=json.loads(z.read(CONF))
            assert all(c[k]==v for k,v in settings.items())
            if path==src:
                cfg=ET.fromstring(z.read(META))
                for obj,(name,x,y)in zip(cfg.findall('object'),PLAN,strict=True):
                    assert obj.find("metadata[@key='name']").get('value')=='K24 '+name
                    assert [m.get('value')for m in obj.findall("metadata[@key='sparse_infill_density']")]==(['45%']if name.startswith('liner')else [])
    with ZipFile(out)as z:
        raw=z.read('Metadata/plate_1.gcode')
        assert hashlib.md5(raw).hexdigest()==z.read('Metadata/plate_1.gcode.md5').decode().strip().lower()
        plate,=ET.fromstring(z.read('Metadata/slice_info.config')).findall('plate')
        meta={m.get('key'):m.get('value')for m in plate.findall('metadata')}
        assert not plate.findall('warning') and meta['outside']==meta['support_used']=='false'
        bed=json.loads(z.read('Metadata/plate_1.json'))
        assert bed['is_seq_print'] and min(bed['bbox_all'][:2])>3 and max(bed['bbox_all'][2:])<253
        assert [o['name'].split()[1]for o in bed['bbox_objects']]==[n for n,x,y in PLAN]
        assert pic.read_bytes()==z.read('Metadata/plate_1.png')
        assert (F/(NAME+'-top.png')).read_bytes()==z.read('Metadata/top_1.png')
    paths=audit11.sequence(raw,PLAN,plate,[4])
    geo=slicer.verify_sliced_geometry(src,out)
    assert geo['passed']
    meshes=slicer.verify_sliced_geometry.__globals__['placed_normal_meshes']
    orig=meshes(template)
    for i,(row,part,mesh)in enumerate(zip(paths['order'],geo['normal_parts'],meshes(src),strict=True)):
        old=prior['paths']['order'][i%2]
        name,x,y=PLAN[i]
        stock=PRE['installed'][name[:-2]]
        assert row['name'][:-2]==old['name'] and old['stl']==stock['stl']
        assert stock['installed']==K['files'][stock['role']]
        read(stock['stl'])
        dx,dy=old['center_mm']
        offset=(x-dx,y-dy,0)
        err=max(abs(p[j]+offset[j]-q[j])for p,q in zip((v for t in orig[i%2] for v in t),(v for t in mesh for v in t),strict=True)for j in range(3))
        assert err+old['max_source_error_mm']<.0001
        assert row['features']['Sparse infill']>0 and row['layers']==old['layers']
        assert abs(part['placed_xyz_bounds_mm'][2][1]-row['last_z_mm'])<.101
        row.update(stl=stock['stl'],pose=old['pose'],max_source_error_mm=err+old['max_source_error_mm'],gyroid_pct=stock['gyroid_pct'])
    with tempfile.TemporaryDirectory(dir=D)as t:summary=audit_slice(Path(t),out,info)
    assert summary['slice_consumption_valid'] and not summary['material_changes']
    f,=summary['filaments']
    assert f['support_g']==f['prime_tower_g']==0 and f['material']=='TPU-AMS'
    job=dict(files=[ref(p)for p in (src,out,info,pic)],gcode_sha256=sha(raw),settings=settings,bed_bbox_mm=bed['bbox_all'],
        paths=paths,geometry=geo,seconds=int(meta['prediction']),filaments=[f],changes=0,
        grams=summary['total_filament_g'],estimated_USD=summary['filament_cost_USD'])
    rec=dict(script=ref(Path(__file__)),parent=ref(helper),job=job,helpers=[ref(Path(m.__file__))for m in (print11,audit11,ams,flex13)])
    if build:save(F/'verified.json',rec)
    assert rec==load(F/'verified.json')
    print(NAME,job['grams'],job['seconds'],job['estimated_USD'])
    return rec
if __name__=='__main__':
    assert sys.argv[1:] in ([],['--build'])
    setup(bool(sys.argv[1:]))
