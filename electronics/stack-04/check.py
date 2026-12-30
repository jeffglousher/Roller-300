"""Offline package checks. Never write or open a live CAD/board session."""
from package04 import *
import hashlib,re,subprocess

def main():
    assert __debug__
    check_sources()
    a=load(D4/'assembly.json')
    assert a['runtime']==runtime_receipt() and not a['release']
    assert a['inputs']==inputs()
    for row in [*a['sources'],*a['inputs'].values(),*load(S3/'assembly.json')['sources']]:read(row)
    doc=native(a['model'])
    fs=doc['document']['history']['features']
    assert all(f['status']['state']=='ok' for f in fs)
    assert len(fs)==a['features']==1588
    assert a['views']==[v['name'] for v in doc['views']]
    assert read(a['slot']['file']).count(b'MANIFOLD_SOLID_BREP(')==1
    assert list(a['slot']['mesh'].values())==[1,0,0]
    src=ref(D4/'assembly.json')
    c=load(D4/'clearance.json')
    assert c['source']==src and c['model']==a['model']
    assert len(c['exact'])==100 and not c['overlap'] and all(v[2]<=1e-5 for v in c['exact'].values())
    for k,d in [('Pack sweep / frame',2),('Pack sweep / Arm 1',3),('Pack sweep / Arm -1',3),
                ('Slot frame / A1903',1.5),('A110B / A1903',0),('Band -91 / A1903',32),
                ('Plug release / RUN 2',.321725)]:
        assert abs(c['exact'][k][1]-d)<1e-5
    g=load(D4/'gauges.json')
    read(g['script'])
    assert g['source']==src and len(g['tests'])==13
    for t in g['tests'].values(): assert t['expect_interference']==(t['volume_mm3']>1e-5)
    assert g['tests']['USB stop plus 0.1']['expect_interference']
    assert not g['tests']['Rearward motion 1']['expect_interference']
    assert 'sled' not in a['groups'] and len(a['groups']['straps'])==2
    before=load(S3/'assembly.json')
    assert before['routes']==a['routes'] and not load(S3/'clearance.json')['overlap']
    shared=before['poses'].keys() & a['poses'].keys()
    assert len(shared)==a['identical_bounds']==342
    for n in shared:
        assert all(math.dist(x,y)<.002 for x,y in zip(before['poses'][n],a['poses'][n])),n
    assert a['poses']['A110B']==[[-128,-25,36],[19,25,80]]
    assert a['poses']['Pack sweep']==[[-298,-25,36],[19,25,80]]
    cap=load(D4/'captures.json')
    assert cap['model']==a['model'] and cap['features']==len(fs) and cap['views']==len(a['views'])==11 and not cap['errors']
    media={row['path'].split('/')[-1] for row in cap['images'].values()}
    for row in cap['images'].values(): assert read(row).startswith(b'\x89PNG')
    assert media==set(re.findall('<img src="([^"]+)"',(D4/'review.html').read_text(encoding='utf8'))) and len(media)==6
    slices=load(D4/'slices.json')
    assert slices['model']==a['model']
    read(slices['script']);read(slices['template'])
    assert slices['bed_transform']==[1,0,0,0,1,0,0,0,1,181,128,-30]
    assert slices['profile']['enable_support']=='0'
    assert len(slices['grams'])==2 and all(not p['warnings'] for p in slices['grams'].values())
    assert not list(D4.glob('Roller-electronics-mass-*'))
    sense=load(D4/'sense.json')
    for file,sha in sense['sha256'].items():
        assert hashlib.sha256((D4.parent/'power/rev-g'/file).read_bytes()).hexdigest()==sha
    assert sense['checked_pins']==47 and sense['current_A_per_V']==4 and abs(sense['voltage_multiplier']-10.27273)<1e-5
    subprocess.run([sys.executable,'-B','-m','unittest','-q','test_monitor'],cwd=D4,check=True)
    print('S04 verified. 1588 features, 11 views, 6 captures, 342 retained bounds, 100 exact checks, 13 gauges, 47 monitor pins. Physical validation pending.')
if __name__=='__main__':main()
