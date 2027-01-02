"""Reuse the axial 3MF recipe on the new native meshes. Offline only."""
from make import D,Path,sys
import tempfile,hashlib
from zipfile import ZipFile
import optical_plates as job
from optical_plates import compose,base,ams,p,load,ref,read,save,CONF
job.D=D
def run(name):
    assert name in ['wheel','coupon'] and __debug__
    orig=load(p.K15/'pack/verified.json')
    assert ams.digest(ams.EXE)==orig['exe'] and ams.digest(ams.EXE.parent/'BambuStudio.dll')==orig['engine']
    with tempfile.TemporaryDirectory(dir=D)as tmp:
        t=Path(tmp)
        project=t/('K23-'+name+'-coded.3mf')
        mat=compose(name,project)
        out=t/'offline.gcode.3mf'
        q=ams.slice(project,t,out)['sliced_plates'][0]
        print(name,q['filaments'],q['total_predication'],q['filament_change_times'],q['warning_message'],flush=True)
        with ZipFile(out)as z:
            code=z.read('Metadata/plate_1.gcode')
            (D/(name+'-top.png')).write_bytes(z.read('Metadata/top_1.png'))
            from coded_paths import check
            result=check(name,mat,code,q)
        dest=D/project.name
        dest.write_bytes(project.read_bytes())
        save(D/(name+'-slice.json'),dict(project=ref(dest),parent=ref(base),engine=orig['engine'],exe=orig['exe'],transform=mat,measurements=result,sha256_toolpath=hashlib.sha256(code).hexdigest(),summary=q))
if __name__=='__main__':
    for key in sys.argv[1:]:run(key)
