"""Offline package checks. Never write or open a live CAD/board session."""
from package05 import *
import re

def main():
    assert __debug__
    check_sources()
    a=load(D5/'assembly.json')
    assert a['runtime']==runtime_receipt() and not a['release']
    assert a['inputs']==inputs()
    for row in [*a['sources'],*a['inputs'].values(),*load(D4/'assembly.json')['sources']]:read(row)
    doc=native(a['model'])
    fs=doc['document']['history']['features']
    assert all(f['status']['state']=='ok' for f in fs)
    assert len(fs)==a['features']==1568
    assert a['views']==[v['name'] for v in doc['views']]
    assert read(a['slot']['file']).count(b'MANIFOLD_SOLID_BREP(')==1
    assert list(a['slot']['mesh'].values())==[1,0,0]
    src=ref(D5/'assembly.json')
    c=load(D5/'clearance.json')
    assert c['source']==src and c['model']==a['model']
    assert len(c['exact'])==100 and not c['overlap'] and all(v[2]<=1e-5 for v in c['exact'].values())
    for k,d in [('Pack sweep / frame',2),('Pack sweep / Arm 1',3),('Pack sweep / Arm -1',3),
                ('Slot frame / A1903',1.5),('A110B / A1903',0),('Band -91 / A1903',32),
                ('Plug release / RUN 2',.321725)]:
        assert abs(c['exact'][k][1]-d)<1e-5
    g=load(D5/'gauges.json')
    read(g['script'])
    assert g['source']==src and len(g['tests'])==38
    for t in g['tests'].values(): assert t['expect_interference']==(t['volume_mm3']>1e-5)
    assert g['tests']['USB stop plus 0.1']['expect_interference']
    assert not g['tests']['Rearward motion 1']['expect_interference']
    assert 'sled' not in a['groups'] and len(a['groups']['straps'])==2
    before=load(D4/'assembly.json')
    assert before['routes']==a['routes'] and not load(D4/'clearance.json')['overlap']
    shared=before['poses'].keys() & a['poses'].keys()
    assert len(shared)==a['identical_bounds']==352
    for n in shared:
        assert all(math.dist(x,y)<.002 for x,y in zip(before['poses'][n],a['poses'][n])),n
    assert a['poses']['A110B']==[[-128,-25,36],[19,25,80]]
    assert a['poses']['Pack sweep']==[[-298,-25,36],[19,25,80]]
    cap=load(D5/'captures.json')
    assert cap['model']==a['model'] and cap['features']==len(fs) and cap['views']==len(a['views'])==11 and not cap['errors']
    media={row['path'].split('/')[-1] for row in cap['images'].values()}
    for row in cap['images'].values(): assert read(row).startswith(b'\x89PNG')
    assert media==set(re.findall('<img src="([^"]+)"',(D5/'review.html').read_text(encoding='utf8'))) and len(media)==6
    slices=load(D5/'slices.json')
    f=load(D5/'frame.json')
    assert slices['model']==f['model'] and not f['release']
    assert f['runtime']==a['runtime']
    for row in f['sources']:read(row)
    assert f['frame']['step']==a['slot']['file']
    m=native(f['model'])
    hist=m['document']['history']['features']
    assert len(hist)==f['features']==147 and all(v['status']['state']=='ok' for v in hist)
    assert all(v['kind']!='import_step' for v in hist)
    read(f['frame']['stl'])
    assert abs(f['frame']['mesh']['absolute_signed_mesh_volume_mm3']-a['slot']['volume_cm3']*1000)<1
    prior=load(D4/'slices.json')
    read(slices['baseline'])
    assert slices['engine']==prior['engine'] and slices['profile']==prior['profile']
    read(slices['script']);read(slices['template'])
    assert slices['bed_transform']==[1,0,0,0,1,0,0,0,1,181,128,-30]
    assert slices['profile']['enable_support']=='0'
    assert len(slices['grams'])==1 and all(not p['warnings'] for p in slices['grams'].values())
    assert not list(D4.glob('Roller-electronics-mass-*'))
    assert len(shared)==len(a['poses'])==len(before['poses'])
    for s in (-1,1):
        assert c['exact']['Slot frame / Dock stop '+str(s)][1]==0
        assert abs(g['tests']['Stop advance '+str(s)]['volume_mm3']-14)<.001
        assert g['tests']['Side shift '+str(.71*s)]['expect_interference']
        assert not g['tests']['Side shift '+str(.69*s)]['expect_interference']
    summary=load(D5/'balance.json')
    for row in summary['sources']:read(row)
    assert summary['material_g']==35.67 and summary['seconds_saved']==3842
    assert summary['estimated_dock_shift_mm']==4.22
    assert g['solid_volume_reduction_pct']==41.93
    data=load(D5/'meshes.json')
    for v in data['sources']:read(v)
    assert (D5/'review.html').read_text(encoding='utf8')==make_review(data)
    assert sum(p.stat().st_size for p in D5.rglob('*') if p.is_file())<16*1024**2
    print('S05 verified. Independent native frame and assembly, 352 bounding boxes, 100 interference checks, 38 fit gauges, six CAD captures, matched slicer settings and pitch estimate.')

def make_review(data):
    template=(D5/'review.template.html').read_text(encoding='utf8')
    return template.replace('__MESHES__',json.dumps(data['geometry'],separators=(',',':')))

if __name__=='__main__':
    if '--refresh-review' in sys.argv:
        (D5/'review.html').write_bytes(make_review(load(D5/'meshes.json')).encode('utf8'))
    main()
