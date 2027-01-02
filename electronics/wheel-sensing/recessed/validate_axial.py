"""Check the recessed wheel, matching coupon, two fixed readers and K23 service envelopes."""
from pathlib import Path
from zipfile import ZipFile
import json, math, sys, tempfile
import numpy as np
from optical_plates import D,p,ref,load,read,save,compose,CONF
from common import mesh_review
from track import SUPPORT,WHITE

def bounds(pts):
    """Rows of conservative radial bounds from X/Z bounding boxes, plus axial bounds."""
    x,y,z=pts.transpose(2,0,1)
    z=z-123
    delta=lambda a:np.maximum(0,np.maximum(a.min(1),-a.max(1)))
    inner=np.hypot(delta(x),delta(z))
    outer=np.hypot(abs(x).max(1),abs(z).max(1))
    return inner,outer,abs(y).min(1),abs(y).max(1)

def mesh(src):
    return np.frombuffer(read(src),dtype='3f,(3,3)f,u2',offset=84)['f1'].astype(float)

def audit():
    assert __debug__
    data=dict(physical_test=False,release=False,files=[],projects={})
    def register(path):
        data['files'].append(ref(path))
        return load(path) if path.suffix=='.json' else None
    for path in sorted(D.glob('*.py')):register(path)
    wc=register(D/'wheel/captures.json')
    assert wc['errors']==0
    for view in wc['images'].values():read(view)
    parts=p.items()
    for key,num in [('wheel',24),('coupon',3)]:
        native=register(D/key/'wheel.json')
        job=register(D/(key+'-slice.json'))
        register(D/(key+'-top.png'))
        if key=='wheel':
            assert wc['model']==native['model']
            assert parts['wheel']['step']==native['wheel'] and parts['wheel']['stl']==native['shape']
        for file in (native['code'],native['wheel'],native['model'],job['project'],job['parent']):read(file)
        for label,m in native['meshes'].items():
            reviewed=mesh_review(read(m['file']))
            assert reviewed==m['checks'] and not reviewed['boundary_edge_count'] and not reviewed['nonmanifold_edge_count']
            assert reviewed['connected_components']==(num if label=='marks' else 1)
        x,y,z=mesh(native['meshes']['marks']['file']).reshape(-1,3).T
        rr=np.hypot(x,z-123)
        assert np.allclose([rr.min(),rr.max(),y.min(),y.max()],[93,101,127.5,128.3],atol=.001)
        assert set(WHITE)=={(r,y) for r in (93,101) for y in (127.5,128.3)}
        assert all(93<=r<=101 and 127.5<=y<=140.3 for r,y in SUPPORT)
        with tempfile.TemporaryDirectory(dir=D)as td:
            f=Path(td)/'recompose.3mf'
            assert compose(key,f)==job['transform']
            with ZipFile(f)as z,ZipFile(D/('K23-'+key+'-axial.3mf'))as orig:
                assert orig.testzip()is None and set(z.namelist())==set(orig.namelist())
                assert all(z.read(n)==orig.read(n) and 'gcode' not in n for n in z.namelist())
                cfg=json.loads(z.read(CONF))
                assert cfg['enable_support']=='0' and cfg['layer_height']=='0.2'
                assert cfg['filament_type']==['PETG','PETG'] and cfg['filament_colour']==['#000000','#FFFFFF']
        m=job['measurements']
        assert m['layer_examined']==64 and m['samples']==30*num and m['white_layers']==[61,62,63,64]
        assert m['max_expected_distance_mm']<.36 and m['min_other_distance_mm']>1
        assert m['tower_to_bounded_print_mm']>2 and not job['summary']['warning_message']
        assert job['summary']['filament_change_times']==4
        data['projects'][key]=m
    # K23 loads AF7 nuts from the chassis side. Use the circumscribed circle
    # along the entire axial approach, independently of the nut orientation.
    service=register(p.D/'rim.json')
    text=read(service['script']).decode()
    assert "a.nut('Access AF7',7,111.1,123,85,132.9)" in text
    assert service['files']['wheel']==parts['wheel']['step'] and service['status']=='completed' and not service['findings']
    nut_margin=111.1-7/math.sqrt(3)-101
    assert nut_margin>6 and 111.1-3.5-101>6
    for name in ('rim-ring','tread'):
        s=parts[name]['stl']
        data['files'].append(s)
        assert bounds(mesh(s))[0].min()>101
    fit=register(D/'mount.json')
    read(fit['script'])
    scene=json.loads(read(fit['source']))
    assert len(fit['checks'])==26 and len(scene['parts'])==fit['base_poses']==352
    assert all(v[1]==0 for row in fit['checks'].values() for v in row['nearby'].values())
    cable=min(v[0]for k,row in fit['checks'].items()if 'lead' in k for v in row['nearby'].values())
    assert cable>=1
    # Added matter is enclosed in a filled 93..101 mm annulus at |Y|>=127.5.
    # Check both rotations and straight withdrawal, including 1 radial and 3 axial
    # allowances on the wheel. Use unbounded axial extent outboard.
    fixed={k:v for k,v in scene['poses'].items() if k.split(' ')[-1] not in ('tread_contact','rim-ring','wheel')}
    fixed.update({k:r['bounds'] for k,r in fit['checks'].items()})
    a,b,_,c=bounds(np.asarray(list(fixed.values())))
    assert np.all((a>102)|(b<92)|(c<124.5))
    # Test the actual derivative at all phases by revolving every triangle's
    # R/Y bounds. A lower bound on distance uses the larger of axial and radial
    # separation. Apply the same allowances to the wheel, not to the fixed parts.
    w=load(D/'wheel/wheel.json')
    tris=np.concatenate([mesh(f['file']) for f in w['meshes'].values()]+
                        [mesh(parts[i]['stl'])for i in ['tread','rim-ring']])
    r0,r1,y0,_=bounds(tris)
    distances={}
    for name,row in fit['checks'].items():
        i,o,_,y=bounds(np.asarray([row['bounds']]))
        gap=np.maximum(np.maximum(r0-1-o,i-r1-1),y0-3-y).min()
        assert gap>5.8,(name,gap)
        distances[name]=round(float(gap),3)
    assert math.hypot(65,fit['z']-123)==97
    for side in ('L','R'):
        lo,hi=fit['checks'][side+' head space']['bounds']
        assert abs(max(abs(lo[1]),abs(hi[1]))-114.1)<.001
    data.update(nut_AF7_approach_margin_mm=round(nut_margin,3),min_lead_clearance_mm=cable,
                route_chords_mm={n:round(sum(map(math.dist,v,v[1:])),2)for n,v in fit['routes'].items()},
                original_housing_poses=fit['base_poses'],radial_allowance_mm=1,axial_allowance_mm=3,
                swept_mesh_lower_bounds_mm=distances,reader_gap_range_mm=[10.4,16.4],sensor_axis='axle',
                pitch_mm=round(97*math.pi/24,3),full_cycles=24)
    return data
if __name__=='__main__':
    report=audit()
    if sys.argv[1:]==['--record']:save(D/'validation.json',report)
    assert report==load(D/'validation.json')
    print('Axial wheel and coupon passed.',report['nut_AF7_approach_margin_mm'],report['route_chords_mm'],min(report['swept_mesh_lower_bounds_mm'].values()))
