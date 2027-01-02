"""Validate the native inputs, both editable projects, the S05 gauges and isolated digital timing."""
from pathlib import Path
import sys,math,tempfile,base64
import signals
from optical_plates import D,ref,read,load,save,compose,ZipFile,p
from common import mesh_review
import numpy as np
def test():
    assert __debug__
    record=dict(physical_test=False,released=False,hardware_changed=False,inputs=[],prints={})
    for path in [*sorted(D.glob('*.py')),D/'review.html',D/'mount.json',D.parent/'power/rev-g/guard.py',
                 D.parent/'installed-s05/compare.py',D.parent/'installed-s05/port-fit.json',
                 D.parent/'installed-s05/hub-r10/Hub.kicad_pcb',D.parent/'installed-s05/hub-r10/Hub.kicad_sch',
                 p.D/'wheel/verified.json']:
        record['inputs'].append(ref(path))
    k23=p.items()['wheel']
    for name,count in [('wheel',24),('coupon',3)]:
        model=D/name/'wheel.json'
        data=load(model)
        job=D/(name+'-slice.json')
        sliced=load(job)
        for path in [model,job,D/(name+'-top.png')]:record['inputs'].append(ref(path))
        for r in [data['model'],data['code'],data['wheel'],sliced['parent'],sliced['project']]:read(r)
        volume=0
        for part,m in data['meshes'].items():
            raw=read(m['file'])
            c=mesh_review(raw)
            assert c==m['checks'] and c['boundary_edge_count']==c['nonmanifold_edge_count']==0
            assert c['connected_components']==(1 if part=='body' else count)
            volume+=c['absolute_signed_mesh_volume_mm3']
            if part=='marks':
                v=np.frombuffer(raw,dtype='3f,(3,3)f,u2',offset=84)['f1'].reshape(-1,3)
                x,y,z=v.T
                assert np.isclose(min(y),108.4) and np.isclose(max(y),109.1 if count==24 else 109.2)
                radius=np.hypot(x,z-123)
                assert np.isclose(min(radius),116) and np.isclose(max(radius),122.2)
        if name=='wheel':
            assert k23['step']==data['wheel'] and k23['stl']==data['shape']
            read(data['shape'])
            delta=100*(volume/k23['mesh']['absolute_signed_mesh_volume_mm3']-1)
            assert abs(delta)<.05
            record['mesh_volume_delta_percent']=round(delta,5)
            assert base64.b64encode((D/'wheel-top.png').read_bytes()) in (D/'review.html').read_bytes()
        with tempfile.TemporaryDirectory(dir=D)as td:
            path=Path(td)/'check.3mf'
            assert compose(name,path)==sliced['transform']
            with ZipFile(path)as z,ZipFile(D/('K23-'+name+'-optical.3mf'))as orig:
                assert orig.testzip()is None and set(z.namelist())==set(orig.namelist())
                assert all(z.read(k)==orig.read(k)for k in z.namelist())
                assert not any('gcode'in k.lower()for k in orig.namelist())
        r=sliced['measurements']
        assert r['samples']==30*count and r['white_layers']==list(range(r['layers']-3,r['layers']+1))
        assert sliced['summary']['filament_change_times']==4 and not sliced['summary']['warning_message']
        assert r['tower_to_bounded_print_mm']>2 and r['max_expected_distance_mm']<.36 and r['min_other_distance_mm']>1
        record['prints'][name]=r
    mount=load(D/'mount.json')
    assembly=load(D.parent/'stack-05/assembly.json')
    read(mount['script']);read(mount['source'])
    s=assembly['poses']
    # Material occupies the existing annulus. Screen a 1 mm radial and 3 mm axial
    # displacement as design allowances only. No physical wobble or endplay measured.
    rmax=max(math.hypot(x,z-123)for name in ['frame','left cap','right cap']for x,_,_ in s[name] for _,_,z in s[name])
    assert 116-1-rmax>50
    for name in ('left wheel','right wheel'):
        assert abs(min(abs(v[1])for v in s[name])-108.4)<.001
    probes=mount['checks']
    assert len(probes)==23
    for name,r in probes.items():
        assert max(abs(t[1]) for t in r['bounds'])<=95.001
        assert all(v[1]==0 and (name.endswith('corridor')or v[0]>=1)for v in r['nearby'].values())
    assert math.isclose(math.hypot(80,mount['z']-123),119.1)
    record['mount']=dict(remaining_radial_margin_mm=round(116-1-rmax,3),assumed_axial_mm=3,
        travel_gap_range_mm=[10.4,16.4],min_wire_clearance_mm=min(v[0]for k,r in probes.items()if 'lead' in k for v in r['nearby'].values()),
        route_chords_mm={k:round(sum(map(math.dist,r,r[1:])),2)for k,r in mount['routes'].items()})
    record['signals']=signals.run()
    return record
if __name__=='__main__':
    report=test()
    if sys.argv[1:]==['--record']:save(D/'validation.json',report)
    assert report==load(D/'validation.json')
    print('K23 and coupon OK',report['mesh_volume_delta_percent'],report['mount'],report['signals']['synthetic_only']['cases'])

