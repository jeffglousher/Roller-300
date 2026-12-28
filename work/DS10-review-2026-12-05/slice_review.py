"""Bounded local X2D preflight of hash-bound DS10 exports. No device communication."""
from collections import Counter
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[2]
WORK = Path(__file__).resolve().parent
STUDY = ROOT / 'design/drive-stack-redesign-2026-10-18'
sys.path.insert(0, str(ROOT / 'tools'))
from slice_indoor_wheel import INSTALL, CORE, SEED, placement, read_stl, settings_for
from prepare_holder_projects import verify_sliced_geometry

MODEL_HASH = '1a82cbb972b730393d4010527867216b4d319435084667a838ba9de9508b7e22'
SETTINGS_ENTRY = 'Metadata/project_settings.config'
MODEL_ENTRY = '3D/3dmodel.model'
MATRICES = {
    'outboard down': [1,0,0, 0,0,-1, 0,1,0],
    'inboard down': [1,0,0, 0,0,1, 0,-1,0],
    'assembly Z down': [1,0,0, 0,1,0, 0,0,1],
    'assembly Z up': [1,0,0, 0,-1,0, 0,0,-1],
}
PLANS = {
    'wheel-core': ('outboard down', True),
    'tread': ('inboard down', False),
    'tread-ring': ('inboard down', False),
    'rotating-hub': ('outboard down', True),
    'bearing-housing': ('outboard down', True),
    'inner-spacer': ('inboard down', False),
    'inboard-housing-cap': ('inboard down', False),
    'right-inboard-housing-cap': ('outboard down', False),
    'outboard-housing-cap': ('outboard down', False),
    'positive-rail': ('assembly Z down', True),
    'negative-rail': ('assembly Z down', True),
    'candidate-frame': ('assembly Z down', True),
    'wheel-pulley': ('inboard down', True),
    'input-24T-pulley': ('inboard down', True),
    'input-carrier': ('assembly Z down', True),
    'input-inboard-input-retainer': ('inboard down', False),
    'input-outboard-input-retainer': ('inboard down', False),
    'input-horn-REX-adapter': ('inboard down', True),
    'input-servo-bridge': ('assembly Z up', False),
}
THUMBNAILS = {'wheel-core', 'tread', 'bearing-housing', 'candidate-frame', 'rotating-hub', 'input-carrier'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_ref(ref):
    path = ROOT / ref['path']
    raw = path.read_bytes()
    assert len(raw) == ref['bytes'] and sha(raw) == ref['sha256'], path
    return raw


def payload(ref):
    if 'archive' not in ref:
        return read_ref(ref)
    from io import BytesIO
    with zipfile.ZipFile(BytesIO(read_ref(ref['archive']))) as archive:
        raw = archive.read(ref['member'])
    assert len(raw) == ref['bytes'] and sha(raw) == ref['sha256'], ref['member']
    return raw


def create_project(stl, folder, role, orientation, support):
    material_part = 'tread' if role == 'tread' else 'wheel-core'
    settings, refs, overrides, _ = settings_for(material_part)
    settings['enable_support'] = overrides['enable_support'] = str(int(support))
    settings['different_settings_to_system'][0] = ';'.join(overrides)
    parser_template = folder / 'template.3mf'
    # Reuse the existing project's mesh serializer, then replace the rigid bed pose.
    placement(stl, parser_template, role + ' DS10 review HOLD', settings, material_part)
    matrix = MATRICES[orientation]
    triangles = read_stl(stl)
    coords = [[sum(point[j] * matrix[3*j+i] for j in range(3)) for i in range(3)]
              for triangle in triangles for point in triangle]
    low = [min(point[i] for point in coords) for i in range(3)]
    high = [max(point[i] for point in coords) for i in range(3)]
    translation = [128-(low[0]+high[0])/2, 128-(low[1]+high[1])/2, -low[2]]
    bounds = [[a+t,b+t] for a,b,t in zip(low,high,translation)]
    final = folder / 'placement.3mf'
    with zipfile.ZipFile(parser_template) as incoming, zipfile.ZipFile(final,'w',zipfile.ZIP_DEFLATED) as outgoing:
        for member in incoming.infolist():
            raw = incoming.read(member)
            if member.filename == MODEL_ENTRY:
                model = ET.fromstring(raw)
                item = model.find(f'{{{CORE}}}build/{{{CORE}}}item')
                item.set('transform', ' '.join(map(str, matrix+translation)))
                raw = ET.tostring(model, encoding='utf-8', xml_declaration=True)
            outgoing.writestr(member, raw)
    return final, settings, refs, bounds


def inspect_toolpath(gcode):
    features = Counter()
    feature = 'unknown'
    layers = 0
    for line in gcode.splitlines():
        if line.startswith(b'; FEATURE: '):
            feature = line[11:].decode('ascii', 'replace')
        elif line.startswith(b'; CHANGE_LAYER'):
            layers += 1
        elif line.startswith((b'G1 ', b'G2 ', b'G3 ')) and re.search(rb'\b[XY][-\d.]',line) and re.search(rb'\bE(?:\+)?(?:[1-9]\d*(?:\.\d+)?|0?\.\d*[1-9]\d*)(?:\s|$)',line):
            features[feature] += 1
    return {'layer_markers': layers, 'positive_extrusion_moves_by_feature': dict(features)}


def run_one(role, ref, folder, exe):
    orientation, support = PLANS[role]
    stl = folder / (role+'.stl')
    stl.write_bytes(payload(ref))
    project, settings, sources, bounds = create_project(stl, folder, role, orientation, support)
    sliced = folder / 'sliced.3mf'
    log = folder / 'slice.log'
    row = {'role':role,'source':ref,'orientation':orientation,'requested_support':support,
           'xy_z_bounds_mm':bounds,'profile_sources':sources,
           'material':settings['filament_settings_id'][0], 'plate':'Textured PEI',
           'process':{k:settings[k] for k in ('wall_loops','layer_height','sparse_infill_density','sparse_infill_pattern','brim_type','brim_width','enable_support','support_on_build_plate_only','support_type','physical_extruder_map')}}
    command = [str(exe),'--debug','2','--arrange','0','--slice','0','--export-3mf',str(sliced),str(project)]
    env = os.environ.copy()
    env.update(TMP=str(folder), TEMP=str(folder))
    with log.open('wb') as out:
        result = subprocess.run(command,cwd=folder,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=150,creationflags=subprocess.CREATE_NO_WINDOW)
    rows = log.read_text(encoding='utf-8',errors='replace').splitlines()
    row.update(returncode=result.returncode, slicer_log_tail=rows[-12:],
               warnings=[line[:600] for line in rows if re.search(r'warn|error|floating|outside|empty',line,re.I)][-28:])
    if result.returncode or not sliced.is_file():
        row['status'] = 'slice rejected'
        return row
    geometry = verify_sliced_geometry(project,sliced)
    with zipfile.ZipFile(sliced) as archive:
        plate, = ET.fromstring(archive.read('Metadata/slice_info.config')).findall('plate')
        metadata = {el.get('key'):el.get('value') for el in plate.findall('metadata')}
        nozzles = [el.attrib for el in plate.findall('nozzle')]
        assert metadata['outside']=='false' and nozzles and all(n['extruder_id']=='1' for n in nozzles), (metadata,nozzles)
        assert float(metadata['weight'])>0 and float(metadata['prediction'])>0
        actual_settings = json.loads(archive.read(SETTINGS_ENTRY))
        assert actual_settings['filament_settings_id']==settings['filament_settings_id']
        gcode = archive.read('Metadata/plate_1.gcode')
        paths = inspect_toolpath(gcode)
        assert paths['layer_markers'] and sum(paths['positive_extrusion_moves_by_feature'].values()) > 0
        errors = [el.attrib for el in plate.findall('warning')]
        if role in THUMBNAILS and 'Metadata/plate_1.png' in archive.namelist():
            thumbnail = WORK / (role+'-plate.png')
            thumbnail.write_bytes(archive.read('Metadata/plate_1.png'))
            row['thumbnail'] = thumbnail.name
    row.update(status='sliced', applied_nozzles=nozzles, plate_metadata=metadata,
               toolpaths=paths, geometry_audit=geometry, plate_warnings=errors,
               sliced_project_sha256=sha(sliced.read_bytes()))
    return row


def main():
    output = WORK/'slicer-review.json'
    assert not output.exists()
    registry = STUDY/'DS10-export-register.json'
    manifest = json.loads(registry.read_text(encoding='utf-8'))
    assert manifest['selected_native']['sha256']==MODEL_HASH
    read_ref(manifest['selected_native'])
    sources = {}
    for row in manifest['rows']:
        role = row['role']
        if role.startswith('bearing-reference-'):
            continue
        if row['side']=='right':
            role = 'right-' + role
        sources[role] = next(f for f in row['files'] if f['format']=='STL')
    assert sources.keys()==PLANS.keys()
    exe = INSTALL/'bambu-studio.exe'
    engine = INSTALL/'BambuStudio.dll'
    review = {'owner':'Roller-300 DS10 review','physical_release':False,'printer_submission':False,
              'model_sha256':MODEL_HASH,'export_registry_sha256':sha(registry.read_bytes()),
              'slicer_exe_sha256':sha(exe.read_bytes()),'slicer_engine_sha256':sha(engine.read_bytes()) if engine.exists() else None,
              'settings_seed_sha256':sha(SEED.read_bytes()),'rows':[],'complete':False,
              'scope':'19 unique selected print definitions and handed cap. Independent one-part CLI plates, main nozzle only. Per-case temporary toolpaths removed after audit; verified metrics and selected preview PNGs retained.'}
    for role in PLANS:
        with tempfile.TemporaryDirectory(prefix=role+'-',dir=WORK) as temp:
            folder = Path(temp).resolve()
            assert folder.parent == WORK.resolve()
            try:
                row = run_one(role,sources[role],folder,exe)
            except Exception as e:
                row = {'role':role,'source':sources[role],'status':'inspection error','error':repr(e)}
                log = folder/'slice.log'
                if log.exists(): row['slicer_log_tail'] = log.read_text(encoding='utf-8',errors='replace').splitlines()[-16:]
            print(role,row['status'],row.get('error'),row.get('plate_warnings'),flush=True)
            review['rows'].append(row)
        output.write_text(json.dumps(review,indent=2)+'\n',encoding='utf-8')
    review['complete'] = True
    output.write_text(json.dumps(review,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
