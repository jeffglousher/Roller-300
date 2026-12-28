"""Re-slice the issued K3 members locally. Retain receipts, never printer code."""
from package_kit import *
import os
import subprocess
import tempfile
import xml.etree.ElementTree as ET

REPORT=K/'material-check.json'

def run_plate(src,v):
    folder=src.parent
    output=folder/'sliced.3mf'
    cmd=[str(slicer.INSTALL/'bambu-studio.exe'),'--debug','2','--arrange','0',
         '--slice','0','--export-3mf',str(output),str(src)]
    with (folder/'slice.log').open('wb')as log:
        subprocess.run(cmd,cwd=folder,stdout=log,stderr=subprocess.STDOUT,check=True,
                       env=dict(os.environ,TEMP=str(folder),TMP=str(folder)),
                       timeout=140,creationflags=subprocess.CREATE_NO_WINDOW)
    with zipfile.ZipFile(output)as z:
        p,=ET.fromstring(z.read('Metadata/slice_info.config')).findall('plate')
        meta={x.get('key'):x.get('value') for x in p.findall('metadata')}
        filament,=p.findall('filament')
        nozzle,=p.findall('nozzle')
        obj,=p.findall('object')
        assert obj.get('skipped')=='false' and nozzle.get('extruder_id')=='1'
        config=json.loads(z.read(CONFIG))
        validate_filament(config,v)
        old=json.loads(read(v['slice']))['plates'][Path(v['project']['path']).stem]
        assert all(config[k]==x for k,x in old['applied'].items())
        paths=slicer.inspect_gcode(z.read('Metadata/plate_1.gcode'))
        assert paths['support_xy_moves']==0 and paths['layers']>0
        return dict(project_sha256=digest(src),preset=config['filament_settings_id'][0],
                    tray_info_idx=filament.attrib['tray_info_idx'],type=filament.attrib['type'],
                    used_for_object=filament.attrib['used_for_object'],used_for_support=filament.attrib['used_for_support'],
                    nozzle=nozzle.attrib['nozzle_diameter'],outside=meta['outside'],support_used=meta['support_used'],
                    warnings=[x.attrib for x in p.findall('warning')],support_xy_moves=paths['support_xy_moves'],
                    toolpaths=paths,grams=meta['weight'],seconds=int(meta['prediction']),
                    geometry=slicer.verify_sliced_geometry(src,output)['passed'])

def validate_row(row,v,raw):
    name,code,kind,_=FILAMENTS[v['material']]
    assert row['project_sha256']==sha(raw)
    assert row['preset']==name+' @BBL X2D 0.4 nozzle'
    assert (row['tray_info_idx'],row['type'])==(code,kind)
    assert row['nozzle']=='0.4' and row['used_for_object']=='true'
    assert row['outside']==row['used_for_support']==row['support_used']=='false'
    assert row['support_xy_moves']==0 and row['warnings']==[]
    assert row['geometry']
    # Repeat slices can differ in move count.
    # Check the actual print features and every flagged layer, retaining all counts.
    old=json.loads(read(v['slice']))['plates'][Path(v['project']['path']).stem]['toolpaths']
    paths=row['toolpaths']
    for key in ('layers','first_model_layer_features','flagged_layers','support_xy_moves'):
        assert paths[key]==old[key], (key,paths[key],old[key])
    before,after=(p['positive_xy_moves_by_feature'] for p in (old,paths))
    assert before.keys()==after.keys()
    for k,n in before.items():
        assert abs(after[k]-n)<=max(1,n*.001), (k,n,after[k])
    assert Decimal(row['grams'])==Decimal(v['grams']), (row['grams'],v['grams'])
    assert abs(row['seconds']-v['seconds'])<=1, (row['seconds'],v['seconds'])

def verify_materials(receipt):
    assert receipt['archive']==ref(ARCHIVE) and receipt['script']==ref(Path(__file__).resolve())
    sources=load(K/'rolling-b/plates.json')
    for key in ('engine','exe'):assert receipt[key]==sources[key]
    rows=groups()
    assert list(receipt['plates'])==list(rows)
    with zipfile.ZipFile(ARCHIVE)as z:
        for f,v in rows.items():validate_row(receipt['plates'][f],v,z.read(f))

def reslice():
    check(ARCHIVE)
    receipt=dict(archive=ref(ARCHIVE),script=ref(Path(__file__).resolve()),plates={},
                 exe=digest(slicer.INSTALL/'bambu-studio.exe'),engine=digest(slicer.INSTALL/'BambuStudio.dll'))
    profiles=slicer.INSTALL/'resources/profiles/BBL/filament'
    for name,code,_,_ in FILAMENTS.values():
        assert load(profiles/(name+' @base.json'))['filament_id']==code
        assert load(profiles/(name+' @BBL X2D 0.4 nozzle.json'))['inherits']==name+' @base'
    with zipfile.ZipFile(ARCHIVE)as z:
        for f,v in groups().items():
            print(f,flush=True)
            with tempfile.TemporaryDirectory(prefix='private-',dir=K)as t:
                src=Path(t)/'project.3mf'
                src.write_bytes(z.read(f))
                row=run_plate(src,v)
                print(row['grams'],row['seconds'],flush=True)
                validate_row(row,v,z.read(f))
                receipt['plates'][f]=row
    verify_materials(receipt)
    return receipt

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    if sys.argv[1:]==['--write']:
        assert not REPORT.exists()
        save(REPORT,reslice())
    elif sys.argv[1:]==['--reslice']:
        assert reslice()==load(REPORT)
    else:
        assert not sys.argv[1:]
        verify_materials(load(REPORT))
    print('K3 slice receipts match the issued projects.')
