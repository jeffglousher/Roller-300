"""Build and re-slice an editable X2D project for one free band."""
from tire37 import D, T, k, stock
from plates28 import pack
from plate36 import layers, paths25
from audit36 import inertia
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED
from pathlib import Path
import hashlib
import json
import math
import tempfile
import sys

P = D/'plate'
PROJECT = P/'K37-Tire.3mf'
SETTINGS = dict(top_one_wall_type='not apply', wall_generator='arachne', wall_loops='4', brim_type='no_brim', brim_width='0',
                print_sequence='by layer', inner_wall_line_width='0.43', outer_wall_line_width='0.43')
REQUIRED = dict(printer_settings_id='Bambu Lab X2D 0.4 nozzle', curr_bed_type='Textured PEI Plate',
                filament_settings_id=['Bambu TPU for AMS @BBL X2D 0.4 nozzle'], filament_ids=['GFU02'],
                filament_map=['1'], filament_nozzle_map=['1'], physical_extruder_map=['1','0'],
                filament_map_mode='Manual', enable_support='0', enable_prime_tower='0',
                initial_layer_print_height='0.2', layer_height='0.2', enable_arc_fitting='0')


def compose(part, tmp, dst, settings):
    m = pack.print11
    layout = [('tread',128,128)]
    m.D = D
    m.JOBS = {dst.stem:layout}
    m.SLOTS = {'tread':4}
    m.stock = lambda: {'tread':part}
    seed = tmp/'draft.3mf'
    m.make(seed,layout,tmp)
    with ZipFile(seed) as a, ZipFile(dst,'x',ZIP_DEFLATED) as z:
        for n in a.namelist():
            raw = a.read(n)
            if n in (pack.XML,pack.META):
                raw = raw.replace(b'K11 draft', b'K37 Tire').replace(b'K11 tread', b'K37 Thin tire')
                raw = raw.replace(b' DS10 review HOLD',b' K37 trial')
            if n==pack.CONF:
                cfg = json.loads(raw)
                assert settings.keys() <= cfg.keys()
                cfg.update(settings)
                cfg['different_settings_to_system'][0] += ';'+';'.join(sorted(settings))
                raw = json.dumps(cfg).encode()
            z.writestr(n,raw)


def paths(code):
    blocks, heights = layers(code)
    assert heights == list(range(2,133,2))
    counts = []
    gaps = []
    for i,block in enumerate(blocks,1):
        # Split radial bands at midpoints between adjacent perimeter tracks.
        n = 3 if 6<=i<=59 else 4 if i in (1,60,61,62) else 5
        points = []
        for (x,y,u,v),role in paths25.lines(block):
            if role=='Custom':
                continue
            assert role in ('Inner wall','Outer wall'),role
            p,q = complex(x-128,y-128),complex(u-128,v-128)
            assert 121.45 < abs(p) < 123.5 and 121.45 < abs(q) < 123.5
            points.append((abs(p),p,q,role))
        loops = []
        for r,p,q,role in sorted(points,key=lambda row:row[0]):
            if not loops or r-loops[-1][-1][0]>.18:
                loops.append([])
            loops[-1].append((r,p,q,role))
        assert len(loops)==n,(i,[group[0][0] for group in loops])
        for j,loop in enumerate(loops):
            role = 'Outer wall' if j in (0,n-1) else 'Inner wall'
            assert all(line[-1]==role for line in loop)
            assert loop[-1][0]-loop[0][0]<.1
            # Unwrap each deposited arc. Count uncovered angle including the seam.
            arcs = []
            for r,p,q,_ in loop:
                t = math.atan2(p.imag,p.real)
                v = q/p
                a = math.atan2(v.imag,v.real)
                lo = min(t,t+a)%math.tau
                hi = lo+abs(a)
                arcs.append((lo,min(math.tau,hi)))
                if hi>math.tau:
                    arcs.append((0.,hi-math.tau))
            end = gap = 0.
            for a,b in sorted(arcs):
                gap += max(0.,a-end)
                end = max(end,b)
            gap = (gap+math.tau-end)*loop[-1][0]
            assert gap<.45,(i,j,gap)
            assert abs(sum(b-a for a,b in arcs)-math.tau)<.006
            gaps.append(gap)
        assert 123.17<loops[-1][0][0]<123.45
        if n==3:
            assert 122.5<loops[0][0][0]<122.7
        if i in (2,3,4,5,64,65,66):
            assert 121.53<loops[0][0][0]<121.68
        counts.append(n)
    return dict(layers=len(heights), checked_loops=sum(counts), tread_layers=counts.count(3),
                max_uncovered_arc_per_loop_mm=round(max(gaps),4), paths_per_layer=counts)


def audit(build):
    assert __debug__
    part = stock()['print_part']
    with tempfile.TemporaryDirectory(dir=D) as t:
        tmp = Path(t)
        job = tmp/'tire.gcode.3mf'
        if build:
            P.mkdir()
            compose(part,tmp,PROJECT,SETTINGS)
        report = pack.slice_project(PROJECT,tmp,job)
        assert report['return_code']==0
        row, = report['sliced_plates']
        assert not row['warning_message'] and not row['filament_change_times']
        material, = row['filaments']
        mass = material['total_used_g']
        assert material['filament_id']=='GFU02' and mass==material['main_used_g']
        for path in (PROJECT,job):
            with ZipFile(path) as z:
                assert z.testzip() is None
                if path==PROJECT:
                    assert not any(n.endswith('.gcode') for n in z.namelist())
                obj, = ET.fromstring(z.read(pack.META)).findall('object')
                body, = obj.findall('part')
                assert body.get('subtype')=='normal_part'
                cfg = json.loads(z.read(pack.CONF))
                for key,val in (SETTINGS|REQUIRED).items():
                    assert cfg[key]==val,(key,cfg[key])
                    assert obj.find(f".//metadata[@key='{key}']") is None
        engine = pack.print11.slicer
        geometry = engine.verify_sliced_geometry(PROJECT,job)
        mesh, = engine.verify_sliced_geometry.__globals__['placed_normal_meshes'](PROJECT)
        original = engine.create_project.__globals__['read_stl'](k.ROOT/part['stl']['path'])
        err = max(abs(actual-ideal) for a,b in zip(original,mesh,strict=True)
                  for (x,y,z),p in zip(a,b,strict=True)
                  for actual,ideal in zip(p,(128+x,251-z,y-128.75),strict=True))
        assert err<.0001 and geometry['passed'],err
        with ZipFile(job) as z:
            plate, = ET.fromstring(z.read('Metadata/slice_info.config')).findall('plate')
            meta = {j.get('key'):j.get('value') for j in plate.findall('metadata')}
            assert meta['support_used']==meta['outside']=='false' and not plate.findall('warning')
            inst, = plate.findall('object')
            assert inst.get('skipped')=='false' and inst.get('name')=='K37 Thin tire'
            bbox = json.loads(z.read('Metadata/plate_1.json'))['bbox_all']
            margin = min(*bbox[:2],256-bbox[2],256-bbox[3])
            assert margin>4.39 and abs(float(meta['weight'])-mass)<.01
            assert abs(int(meta['prediction'])-row['total_predication'])<1
            code=z.read('Metadata/plate_1.gcode')
            assert hashlib.md5(code).hexdigest()==z.read('Metadata/plate_1.gcode.md5').decode().strip().lower()
            assert set(row['feature_type_times'])=={'Custom','Flush','Outer wall','Inner wall','Travel','Undefined'}
            moment = inertia(code,cfg,mass)
            rings = paths(code)
            photo = z.read('Metadata/top_1.png')
        print('Verified',mass,meta['prediction'],k.sha(code),rings['checked_loops'],moment,flush=True)
        if build:
            k.save(P/'slice.json',report)
            (P/'top.png').write_bytes(photo)
        assert photo==(P/'top.png').read_bytes()
        files = [D/'plate37.py',T/'build.json',PROJECT,P/'top.png',P/'slice.json']
        evidence = dict(files=[k.ref(p) for p in files], source=part['stl'], engine=pack.engine(),
                        sha256=k.sha(code), settings=SETTINGS|REQUIRED, geometry=geometry, source_error_mm=err,
                        paths=rings, inertia=moment, margin_mm=margin, grams=mass, seconds=int(meta['prediction']),
                        cost_USD=mass*float(cfg['filament_cost'][0])/1000)
        if build:
            k.save(P/'audit.json',evidence)
        assert k.load(P/'audit.json')==evidence


if __name__=='__main__':
    assert sys.argv[1:] in ([],['--build'])
    audit(bool(sys.argv[1:]))
