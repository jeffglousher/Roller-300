"""Editable X2D projects. Slice locally in isolation and retain the audit, never a print job."""
from coupon38 import *
from audit30 import SLICER, paths25
from plate30 import pack, PROFILE, ZipFile, ZIP_DEFLATED
import re
from xml.etree import ElementTree as ET

LAYOUT={
    'sample':[('seat','bed',84,134,45),('cap','cover',172,134,45),
              ('pocket','socket',94,70,45),('key','toe',160,70,0)],
    'lower':[('lower','base',128,128,45)],
    'lids':[('left','top',78,128,0),('right','top',178,128,180)],
    'arches':[('left','arch',128,72,0),('right','arch',128,184,180)]
}
FILES=D/'plates'


def materials():
    all_parts=k.load(FRAME/'build.json')['parts']|k.load(C/'build.json')['parts']
    all_parts['top']=all_parts.pop('lid')
    return all_parts


def profile(tag):
    # Five 0.12 layers between 3.20 and 3.80 make a 3.44 skin possible
    # at the 3.46 nominal crown. The 20.50 servo step is a layer boundary.
    heights={'top':34.2,'base':94,'bed':41,'cover':34.2}
    return '\n'.join(f'object_id={i}|0;0.2;3.19;0.2;3.2;0.12;3.79;0.12;3.8;0.2;20.39;0.2;20.4;0.1;20.79;0.1;20.8;0.2;{heights[role]};0.2'
        for i,(_,role,*_) in enumerate(LAYOUT[tag],1) if role in heights).encode()


def audit(tag,project,job,report):
    for path in (project,job):
        with ZipFile(path) as z:
            assert z.testzip() is None
            cfg=json.loads(z.read(pack.CONF))
            for key,value in dict(enable_support='0',wall_loops='1',infill_direction='22.5',
                    print_sequence='by layer',sparse_infill_density='5%',sparse_infill_pattern='gyroid',
                    printer_model='Bambu Lab X2D',filament_type=['PETG']).items():
                assert cfg[key]==value,(key,cfg[key])
            if path==project:
                assert not any(n.endswith('.gcode')for n in z.namelist())
                if profile(tag):
                    assert z.read(PROFILE)==profile(tag)
            else:
                data=z.read('Metadata/plate_1.gcode')
                assert not re.search(rb'^; FEATURE: (Support|Prime tower|Inner wall)',data,re.M)
                bounds=json.loads(z.read('Metadata/plate_1.json'))['bbox_all']
                info,=ET.fromstring(z.read('Metadata/slice_info.config')).findall('plate')
                meta={m.get('key'):m.get('value') for m in info.findall('metadata')}
                assert meta['outside']==meta['support_used']=='false' and not info.findall('warning')
    rec=k.load(report)
    assert rec['return_code']==0
    plate,=rec['sliced_plates']
    assert not plate['warning_message']
    geometry=SLICER.verify_sliced_geometry(project,job)
    get=SLICER.verify_sliced_geometry.__globals__['placed_normal_meshes']
    stock=materials()
    for row,mesh,(name,role,x,y,angle) in zip(geometry['normal_parts'],get(project),LAYOUT[tag],strict=True):
        source=stock[role]['stl']
        k.read(source)
        tris=SLICER.create_project.__globals__['read_stl'](k.ROOT/source['path'])
        spin=complex(math.cos(math.radians(angle)),math.sin(math.radians(angle)))
        flat=role in ('toe','arch')
        xy=lambda u,v,w:spin*complex(u,w if flat else -v)
        coords=[xy(*p) for tri in tris for p in tri]
        mid=lambda a:(min(a)+max(a))/2
        center=complex(mid([p.real for p in coords]),mid([p.imag for p in coords]))
        top=stock[role]['mesh']['bbox_max_mm'][1 if flat else 2]
        def placed(u,v,w):
            loc=complex(x,y)+xy(u,v,w)-center
            return loc.real,loc.imag,top-(v if flat else w)
        error=max(abs(u-v)for s,t in zip(tris,mesh,strict=True)for p,q in zip(s,t,strict=True)
                  for u,v in zip(placed(*p),q,strict=True))
        assert error<.0001,(role,error)
        row.update(stl=source,role=role,pose_error_mm=error)
    mass=plate['filaments'][0]['total_used_g']
    a,b,c,d=bounds
    zs=[float(t)for t in re.findall(rb'^; Z_HEIGHT: ([0-9.]+)',data,re.M)]
    print(tag,'layers',zs[14:22],[z for z in zs if 20.3<z<20.9],flush=True)
    interval=[t for t in zs if 3.19<t<3.81]
    clamp=[t for t in zs if 20.39<t<20.81]
    return dict(project=k.ref(project),report=k.ref(report),job_sha256=k.sha(job.read_bytes()),
                gcode_sha256=k.sha(data),engine=pack.engine(),geometry=geometry,crown_layers=interval,
                clamp_layers=clamp,margin_mm=min(a,b,256-c,256-d),grams=mass,seconds=int(meta['prediction']),
                script=k.ref(Path(__file__)),support_paths=False,warnings=[])


def make(tag):
    assert __debug__ and pack.engine()==k.load(h.D/'slicing.json')['engine']
    folder=FILES/tag
    folder.mkdir(parents=True)
    pack.D=D
    pack.NAME='K38-'+tag
    pack.LAYOUT=LAYOUT[tag]
    pack.STOCK.update(materials())
    project=folder/(pack.NAME+'.3mf')
    report=folder/'result.json'
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        t=Path(tmp)
        draft=t/'draft.3mf'
        pack.compose(draft,t)
        with ZipFile(draft)as a, ZipFile(project,'x',ZIP_DEFLATED)as b:
            for name in a.namelist():
                raw=a.read(name)
                if name in (pack.XML,pack.META):
                    raw=raw.replace(b'K25 ',b'K38 ').replace(b'K11 ',b'K38 ').replace(b' DS10 review HOLD',b' K38 fit')
                if name==pack.CONF:
                    cfg=json.loads(raw)
                    cfg['infill_direction']='22.5'
                    cfg['different_settings_to_system'][0]+=';infill_direction'
                    raw=json.dumps(cfg).encode()
                b.writestr(name,raw)
            if profile(tag):
                b.writestr(PROFILE,profile(tag))
        job=t/'review.gcode.3mf'
        r=pack.slice_project(project,t,job)
        k.save(report,r)
        if r['return_code']!=0 or r['sliced_plates'][0]['warning_message']:
            print('rejected',tag,str(r.get('sliced_plates',[{}])[0].get('warning_message',''))[:200])
            return
        result=audit(tag,project,job,report)
        k.save(folder/'evidence.json',result)
        print(tag,result['grams'],result['seconds'],result['margin_mm'],flush=True)


if __name__=='__main__':
    for tag in sys.argv[1:]:
        make(tag)
