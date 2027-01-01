"""Offline support-free printability screen for the two new shapes."""
from chassis31 import *
from integrate31 import P
from audit30 import SLICER
from plate30 import pack, PROFILE, ZipFile, ZIP_DEFLATED
import hashlib
import tempfile
import re
from xml.etree import ElementTree as ET

PROJECTS={
    'lower':[('base','base',128,128,45)],
    'arches':[('left','arch',128,72,0),('right','arch',128,184,180)]
}


def audit(tag,project,job,report):
    cfgs=[]
    for path in (project,job):
        with ZipFile(path) as z:
            assert z.testzip() is None
            cfg=json.loads(z.read(pack.CONF))
            for n,t in dict(enable_support='0',wall_loops='1',infill_direction='22.5',
                print_sequence='by layer',sparse_infill_density='5%',sparse_infill_pattern='gyroid',
                printer_model='Bambu Lab X2D',filament_type=['PETG']).items():
                assert cfg[n]==t
            if path==project:
                assert not any(n.endswith('.gcode')for n in z.namelist())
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
    stock=k.load(P/'build.json')['parts']
    for row,mesh,(name,role,x,y,angle) in zip(geometry['normal_parts'],get(project),PROJECTS[tag],strict=True):
        source=stock[role]['stl']
        k.read(source)
        tris=SLICER.create_project.__globals__['read_stl'](k.ROOT/source['path'])
        spin=complex(math.cos(math.radians(angle)),math.sin(math.radians(angle)))
        def placed(p):
            u,v,w=p
            if role=='base':
                uv,z=complex(u,-v),123-w
            else:
                uv,z=complex(u,w-170),82.5-v
            loc=complex(x,y)+spin*uv
            return loc.real,loc.imag,z
        error=max(abs(u-v)for s,t in zip(tris,mesh,strict=True)for p,q in zip(s,t,strict=True)
                  for u,v in zip(placed(p),q,strict=True))
        assert error<.0001,(role,error)
        row.update(stl=source,role=role,pose_error_mm=error)
    mass=plate['filaments'][0]['total_used_g']
    a,b,c,d=bounds
    return dict(project=k.ref(project),report=k.ref(report),job_sha256=k.sha(job.read_bytes()),
                gcode_sha256=hashlib.sha256(data).hexdigest(),engine=pack.engine(),geometry=geometry,
                margin_mm=min(a,b,256-c,256-d),grams=mass,seconds=int(meta['prediction']),
                script=k.ref(Path(__file__)),support_paths=False,warnings=[])


def make(tag):
    assert __debug__ and pack.engine()==k.load(h.D/'slicing.json')['engine']
    folder=D/'slices'/tag
    folder.mkdir(parents=True)
    pack.D=D
    pack.NAME='K31-'+tag
    pack.LAYOUT=PROJECTS[tag]
    pack.STOCK.update(k.load(P/'build.json')['parts'])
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
                    raw=raw.replace(b'K25 ',b'K31 ').replace(b'K11 ',b'K31 ').replace(b' DS10 review HOLD',b' K31 study')
                if name==pack.CONF:
                    cfg=json.loads(raw)
                    cfg['infill_direction']='22.5'
                    cfg['different_settings_to_system'][0]+=';infill_direction'
                    raw=json.dumps(cfg).encode()
                b.writestr(name,raw)
            if tag=='lower':
                b.writestr(PROFILE,b'object_id=1|0;0.2;20.39;0.2;20.4;0.1;20.79;0.1;20.8;0.2;94;0.2')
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
