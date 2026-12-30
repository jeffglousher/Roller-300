"""Offline, fixed-model infill comparison. Retain only compact diagnostics for alternatives."""
from paths25 import *
import contextlib,io
F=D/'twin'
def change(target,pattern,density):
    with ZipFile(F/(NAME+'.3mf'))as a,ZipFile(target,'x',ZIP_DEFLATED)as b:
        for p in a.namelist():
            raw=a.read(p)
            if p==CONF:
                c=json.loads(raw)
                assert c['sparse_infill_pattern']=='gyroid' and c['wall_loops']=='1'
                c.update(sparse_infill_pattern=pattern,sparse_infill_density=str(density)+'%')
                raw=json.dumps(c).encode()
            b.writestr(p,raw)
def metrics(report):
    return {n:max((v['max_interval_mm']for v in a['bridges']),default=0)for n,a in report.items()}
def compare(pattern,density):
    assert __debug__
    engine()
    outfile=D/(pattern+'-'+str(density)+'.json')
    assert not outfile.exists()
    r=dict(script=ref(Path(__file__)),source=ref(F/(NAME+'.3mf')),pattern=pattern,density=density)
    with tempfile.TemporaryDirectory(dir=D)as t:
        folder=Path(t)
        project=folder/(NAME+'.3mf')
        out=folder/(NAME+'.gcode.3mf')
        change(project,pattern,density)
        data=slice_project(project,folder,out)
        r.update(code=data['return_code'],message=data['error_string'])
        if not data['return_code']:
            with ZipFile(out)as z:
                c=json.loads(z.read(CONF))
                r['applied']=[c['wall_loops'],c['sparse_infill_pattern'],c['sparse_infill_density']]
                if r['applied']!=['1',pattern,str(density)+'%']:
                    r['unverified']='profile mismatch'
                    save(outfile,r)
                    print(r,flush=True)
                    return
                g=z.read('Metadata/plate_1.gcode')
                p=data['sliced_plates'][0]
                r.update(warning=p['warning_message'],grams=p['filaments'][0]['total_used_g'],seconds=int(p['total_predication']),gcode=sha(g))
                try:
                    with contextlib.redirect_stdout(io.StringIO()):result=inspect(g)
                    r.update(max_intervals=metrics(result))
                except Exception as e:r['unverified']=repr(e)[:180]
        save(outfile,r)
        print(r,flush=True)
if __name__=='__main__':compare(sys.argv[1],int(sys.argv[2]))
