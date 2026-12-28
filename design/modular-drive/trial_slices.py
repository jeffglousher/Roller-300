"""Re-slice flagged parts with solid internal material. Inspect emitted toolpaths separately."""
from plates import *
from localize import radii
import inspect

# Same X2D path, geometry checks and support ban as the first screen.
# Change only the number of perimeters. Keep the project's returned settings consistent.
def slice_at_count(role,mesh,pose,n,folder):
    orig=slicer.create_project
    def project(*args):
        src,s,refs,bounds=orig(*args)
        s['wall_loops']=str(n)
        out=folder/'test.3mf'
        with zipfile.ZipFile(src) as z,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as w:
            for name in z.namelist():
                w.writestr(name,json.dumps(s).encode() if name=='Metadata/project_settings.config' else z.read(name))
        return out,s,refs,bounds
    slicer.create_project=project
    try:
        row=slicer.slice_one(role,mesh,pose,folder)
        assert row['status']=='zero-support slice'
        with zipfile.ZipFile(folder/'sliced.3mf') as z:
            assert json.loads(z.read('Metadata/project_settings.config'))['wall_loops']==str(n)
            row['extrusion_endpoints']=radii(z.read('Metadata/plate_1.gcode'))
        return row
    finally:
        slicer.create_project=orig

if __name__=='__main__':
    dest=HERE/sys.argv[1]
    dest.mkdir()
    slicer.WORK=dest
    counts=int(sys.argv[2])
    report=dict(release=False,script=ref(Path(__file__)),slicer=digest(slicer.INSTALL/'bambu-studio.exe'),plates={})
    for k,v in parts(sys.argv[3:]).items():
        if k in ('bridge',):continue
        with tempfile.TemporaryDirectory(dir=HERE,prefix='plate-') as tmp:
            row=slice_at_count(k,read(v['stl']),v['pose'],counts,Path(tmp))
            report['plates'][k]=row
            save(dest/'results.json',report)
            print(k,row['estimate_g'],str(row['extrusion_endpoints'])[:450],flush=True)
