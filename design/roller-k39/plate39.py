"""Make a single editable twin-drive transfer plate and audit one offline Bambu slice."""
from drive39 import D,BEAM,LID,PIN,k,h,Path,json,math
import tempfile
import re
from plate30 import pack, PROFILE, LAYOUT as PRIOR, ZipFile, ZIP_DEFLATED
from audit30 import SLICER, paths25, compare, ET
import paths38

LAYOUT=PRIOR+[('fresh-pin-L','key',110,15,0),('fresh-pin-R','key',146,241,180)]
PLATE=D/'plate'
PROJECT=PLATE/'K39-Drive.3mf'
STOCK=dict(frame=BEAM,lid=LID,key=PIN)
CFG=dict(enable_support='0',wall_loops='1',infill_direction='22.5',brim_type='no_brim',
         print_sequence='by layer',sparse_infill_density='5%',sparse_infill_pattern='gyroid',
         printer_model='Bambu Lab X2D',filament_type=['PETG'])


def profile():
    return '\n'.join(f'object_id={i}|0;0.2;3.19;0.2;3.2;0.12;3.79;0.12;3.8;0.2;20.39;0.2;20.4;0.1;20.79;0.1;20.8;0.2;{height};0.2'
                     for i,height in enumerate((41,34.2,34.2),1)).encode()


def make(tmp):
    pack.D=D
    pack.NAME=PROJECT.stem
    pack.LAYOUT=LAYOUT
    pack.STOCK.update(STOCK)
    stage=tmp/'draft.3mf'
    pack.compose(stage,tmp)
    with ZipFile(stage)as a, ZipFile(PROJECT,'x',ZIP_DEFLATED)as b:
        for n in a.namelist():
            raw=a.read(n)
            if n in (pack.XML,pack.META):
                raw=raw.replace(b'K25 ',b'K39 ').replace(b'K11 ',b'K39 ').replace(b' DS10 review HOLD',b' K39 fit')
                raw=raw.replace(b'key="brim_type" value="outer_only"',b'key="brim_type" value="no_brim"')
                raw=raw.replace(b'key="brim_width" value="2"',b'key="brim_width" value="0"')
            if n==pack.CONF:
                settings=json.loads(raw)
                settings['infill_direction']='22.5'
                settings['different_settings_to_system'][0]+=';infill_direction'
                raw=json.dumps(settings).encode()
            b.writestr(n,raw)
        b.writestr(PROFILE,profile())


def verify_meshes(geometry):
    meshes=SLICER.verify_sliced_geometry.__globals__['placed_normal_meshes'](PROJECT)
    for row,mesh,(name,role,x,y,a) in zip(geometry['normal_parts'],meshes,LAYOUT,strict=True):
        row['part']=name
        if role!='key':
            row.update(compare(STOCK[role],mesh,x,y,a,role))
            continue
        ref=PIN['stl']
        k.read(ref)
        tris=SLICER.create_project.__globals__['read_stl'](k.ROOT/ref['path'])
        sign=1 if a==0 else -1
        def placed(u,v,w):
            return x+sign*(u+1.2),y+sign*(w-123),145.6-v
        err=max(abs(i-j)for s,t in zip(tris,mesh,strict=True)
                for p,q in zip(s,t,strict=True) for i,j in zip(placed(*p),q,strict=True))
        assert err<.0001,(name,err)
        row.update(stl=ref,pose=PIN['pose'],source_error_mm=err)


def audit_paths(code):
    assert not re.search(rb'^; FEATURE: (Support|Prime tower|Inner wall|Brim)',code,re.M)
    # K38 measures a lid from Y63.95. K30 places it from Y69.75.
    def local(name,role,x,y,a):
        if role=='lid':
            x-=5.80*math.sin(math.radians(a))
            y+=5.80*math.cos(math.radians(a))
        return name,dict(frame='base',lid='top',key='key')[role],x,y,a
    paths38.LAYOUT['twin']=[local(*row) for row in LAYOUT]
    sections=paths38.sections('twin',code)
    first,*layers=code.decode().split('; CHANGE_LAYER\n')
    last=first.rsplit('; FEATURE: ',1)[-1].splitlines()[0]
    pieces={}
    for block in layers:
        for i in re.findall(r'^; OBJECT_ID: (\d+)',block,re.M):
            prefix,tail=block.split('; start printing object, unique label id: '+i+'\n')
            role=prefix.rsplit('; FEATURE: ',1)[-1].splitlines()[0] if '; FEATURE: ' in prefix else last
            pieces.setdefault(int(i),[]).append('; FEATURE: '+role+'\n'+tail.split('; stop printing object,')[0])
        last=block.rsplit('; FEATURE: ',1)[-1].splitlines()[0]
    results={}
    for i,(name,role,x,y,a)in zip(sorted(pieces),LAYOUT,strict=True):
        blocks=pieces[i]
        result=dict(layers=len(blocks))
        if role=='key':
            result['slot_half_gap_centerline_mm']=paths25.split_pin(blocks,x,y,a)
        else:
            result['sections']=sections[name]
            result['bridges']=paths25.bridges(blocks)
        results[name]=result
        print(name,len(blocks),max((v['max_interval_mm']for v in result.get('bridges',[])),default=0),flush=True)
    return results


def verify_settings(path):
    with ZipFile(path)as z:
        assert z.testzip() is None
        cfg=json.loads(z.read(pack.CONF))
        for key,value in CFG.items():
            assert cfg[key]==value,(key,cfg[key])
        if path==PROJECT:
            assert z.read(PROFILE)==profile() and not any(n.endswith('.gcode')for n in z.namelist())
        return {key:cfg[key] for key in ('nozzle_diameter','filament_settings_id','top_shell_layers','bottom_shell_layers')}


def run():
    assert __debug__ and pack.engine()==k.load(h.D/'slicing.json')['engine']
    for part in STOCK.values():
        k.read(part['stl'])
    PLATE.mkdir()
    with tempfile.TemporaryDirectory(dir=PLATE)as t:
        tmp=Path(t)
        make(tmp)
        settings=verify_settings(PROJECT)
        job=tmp/'check.gcode.3mf'
        report=pack.slice_project(PROJECT,tmp,job)
        k.save(PLATE/'result.json',report)
        assert report['return_code']==0
        plate,=report['sliced_plates']
        mass=plate['filaments'][0]['total_used_g']
        print(plate['warning_message'],mass,plate['total_predication'],flush=True)
        assert not plate['warning_message']
        assert verify_settings(job)==settings
        with ZipFile(job)as z:
            code=z.read('Metadata/plate_1.gcode')
            bounds=json.loads(z.read('Metadata/plate_1.json'))['bbox_all']
            info,=ET.fromstring(z.read('Metadata/slice_info.config')).findall('plate')
            meta={m.get('key'):m.get('value') for m in info.findall('metadata')}
            assert meta['outside']==meta['support_used']=='false' and not info.findall('warning')
            (PLATE/'top.png').write_bytes(z.read('Metadata/top_1.png'))
        a,b,c,d=bounds
        assert min(a,b,256-c,256-d)>0
        geometry=SLICER.verify_sliced_geometry(PROJECT,job)
        verify_meshes(geometry)
        results=audit_paths(code)
        k.save(PLATE/'audit.json',dict(script=k.ref(Path(__file__)),project=k.ref(PROJECT),engine=pack.engine(),
            report=k.ref(PLATE/'result.json'),preview=k.ref(PLATE/'top.png'),settings=CFG|settings,
            geometry=geometry,paths=results,support_paths=False,warnings=[],bounds=bounds,grams=mass,
            seconds=int(meta['prediction']),gcode_sha256=k.sha(code),job_sha256=k.sha(job.read_bytes())))


if __name__=='__main__':
    run()
