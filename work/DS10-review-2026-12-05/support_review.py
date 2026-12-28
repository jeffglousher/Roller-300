"""Countercheck sliced support ingress into relevant DS10 fit spaces."""
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile
import sys

from slice_review import INSTALL, ROOT, STUDY, WORK, create_project, payload, sha
from audit_bambu_toolpaths import extrusion_segments, inspect_regions
from prepare_holder_projects import prepare, verify_sliced_geometry
from slice_review import SETTINGS_ENTRY


def round_bore_support(sliced, axis_y, orientation):
    zones = [('outboard 6906 seat', .35, 9.5, 23.6),
             ('interbearing through bore', 9.95, 24.95, 20.5),
             ('inboard 6906 seat', 25.55, 34.4, 23.6)]
    if orientation=='inboard down':
        zones=[(name,37.9-hi,37.9-lo,radius) for name,lo,hi,radius in zones]
    counts=[dict(zone=name,z_range_mm=[lo,hi],nominal_radius_mm=r,segments=0,nearest_support_radius_mm=None) for name,lo,hi,r in zones]
    guard=.05
    for segment in extrusion_segments(sliced):
        if not segment['feature'].startswith('Support'):
            continue
        a,b=segment['a'],segment['b']
        dz=b[2]-a[2]
        for item,(_,lo,hi,radius) in zip(counts,zones):
            if max(a[2],b[2])<lo or min(a[2],b[2])>hi:
                continue
            start,end=(0.,1.) if not dz else sorted(((lo-a[2])/dz,(hi-a[2])/dz))
            start,end=max(0.,start),min(1.,end)
            x,y=a[0]-128,a[1]-axis_y
            dx,dy=b[0]-a[0],b[1]-a[1]
            denom=dx*dx+dy*dy
            t=max(start,min(end,-(x*dx+y*dy)/denom)) if denom else start
            nearest=math.hypot(x+t*dx,y+t*dy)
            if nearest+segment['arc_chord_error_bound_mm']>=radius-guard:
                continue
            item['segments']+=1
            old=item['nearest_support_radius_mm']
            item['nearest_support_radius_mm']=nearest if old is None else min(nearest,old)
    return {'axis_xy_mm':[128,axis_y],'centerline_inside_wall_guard_mm':guard,'regions':counts,
            'scope':'Positive support centerlines in full circular, axially inset nominal seat and passage regions. Numerical arc error excluded from positive findings. No bead-width or print result inferred.'}


def run_trial(role, orientation, support, protected, folder, block_bore=False):
    exports=json.loads((STUDY/'DS10-export-register.json').read_text())
    row=next(r for r in exports['rows'] if r['role']==role and r['side']=='left')
    source=folder/'exact.stl'
    source.write_bytes(payload(next(f for f in row['files'] if f['format']=='STL')))
    project,settings,_,bounds=create_project(source,folder,role,orientation,support)
    if block_bore:
        from zipfile import ZipFile
        geometry_only=folder/'native-placement.3mf'
        with ZipFile(project) as original, ZipFile(geometry_only,'w') as bare:
            for name in original.namelist():
                if name not in (SETTINGS_ENTRY,'Metadata/model_settings.config'):
                    bare.writestr(name,original.read(name))
        modified=folder/'protected-placement.3mf'
        prepare(geometry_only,project,modified,'DS10 housing bore protected review',support=True,
                blocker_regions=[{'name':'Keep bearing seats and through bore clear of support',
                                  'build_index':0,'min':[-23.7,90.,99.3],'max':[23.7,129.,146.7]}])
        project=modified
    sliced=folder/'sliced.3mf'
    cmd=[str(INSTALL/'bambu-studio.exe'),'--debug','2','--arrange','0','--slice','0','--export-3mf',str(sliced),str(project)]
    env=dict(os.environ,TEMP=str(folder),TMP=str(folder))
    with (folder/'slice.log').open('wb') as log:
        process=subprocess.run(cmd,cwd=folder,env=env,stdout=log,stderr=subprocess.STDOUT,
                               timeout=150,creationflags=subprocess.CREATE_NO_WINDOW)
    assert process.returncode==0 and sliced.exists()
    verify_sliced_geometry(project,sliced)
    if role=='bearing-housing':
        from slice_review import read_stl
        native=read_stl(source)
        z_vertices=[p[2] for triangle in native for p in triangle]
        axis_y=128+(123-(min(z_vertices)+max(z_vertices))/2)*(1 if orientation=='outboard down' else -1)
        assert all(128-14 <= v['min'][0] < v['max'][0] <= 128+14 for v in protected)
        protected=[dict(v,min=[v['min'][0],axis_y-14,v['min'][2]],max=[v['max'][0],axis_y+14,v['max'][2]]) for v in protected]
    results=inspect_regions(sliced,protected)
    if role=='bearing-housing':
        results['full_radius_bore_audit']=round_bore_support(sliced,axis_y,orientation)
    from zipfile import ZipFile
    import xml.etree.ElementTree as ET
    with ZipFile(sliced) as z:
        plate,=ET.fromstring(z.read('Metadata/slice_info.config')).findall('plate')
        results['plate_metadata']={el.get('key'):el.get('value') for el in plate.findall('metadata')}
        results['plate_warnings']=[el.attrib for el in plate.findall('warning')]
        assert results['plate_metadata']['outside']=='false'
        assert all(el.get('extruder_id')=='1' for el in plate.findall('nozzle'))
        thumb=z.read('Metadata/plate_1.png')
        tag='bore-blocked' if block_bore else ('auto-supports' if support else 'no-supports')
        (WORK/(role+'-'+orientation.replace(' ','-')+'-'+tag+'.png')).write_bytes(thumb)
    results['slicer_only_bore_blocker']=block_bore
    if block_bore:
        assert all(not r['segments'] for r in results['full_radius_bore_audit']['regions'])
        assert results['plate_metadata']['support_used']=='true'
        retained=WORK/'housing-bore-protected-HOLD-unsliced.3mf'
        with retained.open('xb') as f:
            f.write(project.read_bytes())
        results['unsliced_manufacturing_placement']={'file':retained.name,'sha256':sha(retained.read_bytes())}
    return dict(results,role=role,orientation=orientation,support_enabled=support,
                print_bounds_mm=bounds,project_sha256=sha(sliced.read_bytes()))


def main():
    prior=ROOT/'first-prints/current-holder-fit-2026-10-12/carrier-roof-protected-pocket-audit.json'
    previous=json.loads(prior.read_text())
    protected=[{'name':r['name'],'min':r['box_min_mm'],'max':r['box_max_mm']} for r in previous['regions']]
    carrier=ROOT/previous['source_project']
    hips=[{'name':'inboard D47.2 seat free central square', 'min':[114,114,25.35],'max':[142,142,34.40]},
          {'name':'outboard D47.2 seat free central square','min':[114,114,.4],'max':[142,142,9.1]},
          {'name':'internal through bore central square','min':[114,114,9.8],'max':[142,142,24.5]}]
    # X'=X+128. Derive bed Y of the bearing axis from the actual STL
    # extrema and chosen orientation. Z'=128.4-Y for outboard down.
    result={'scope':'Support centerlines in declared protected interiors. Housing bed axis from exact export and selected rigid transform. Arc chords sampled at <=2 degrees. Zero in an inscribed square clears that square only.','physical_fit':False,
            'prior_carrier_protected_slice':inspect_regions(carrier,protected),'trials':[]}
    result['prior_carrier_protected_slice']['project_sha256']=sha(carrier.read_bytes())
    alternatives='--housing-options' in sys.argv
    blocker='--bore-blocker' in sys.argv
    output=WORK/('housing-bore-blocker-verified-placement.json' if blocker else 'housing-support-full-radius.json' if alternatives else 'support-review.json')
    assert not output.exists()
    options=[('input-carrier','assembly Z down',True,protected),('bearing-housing','outboard down',True,hips)]
    if alternatives:
        reflected=[dict(r,min=[*r['min'][:2],37.9-r['max'][2]],max=[*r['max'][:2],37.9-r['min'][2]]) for r in hips]
        options=[('bearing-housing','outboard down',True,hips),('bearing-housing','inboard down',True,reflected),('bearing-housing','outboard down',False,hips)]
    if blocker:
        options=[('bearing-housing','outboard down',True,hips)]
    for role,orientation,support,regions in options:
        with tempfile.TemporaryDirectory(prefix='pocket-'+role+'-',dir=WORK) as temp:
            folder=Path(temp).resolve()
            assert folder.parent==WORK.resolve()
            try:
                trial=run_trial(role,orientation,support,regions,folder,block_bore=blocker)
            except Exception as exc:
                trial={'role':role,'error':repr(exc)}
            print(role,[(r['name'],r['support_segments']) for r in trial.get('regions',[])],trial.get('error'),flush=True)
            if 'full_radius_bore_audit' in trial:
                print('full radius',[(r['zone'],r['segments']) for r in trial['full_radius_bore_audit']['regions']],flush=True)
            result['trials'].append(trial)
        output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
