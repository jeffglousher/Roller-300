"""Build or audit the new K15 X2D jobs. All slicing is local, no device commands."""
from selected15 import *
import print11, audit11, audit14, flex13
def stock():
    return parts()
from print11 import ams, tempfile, ZipFile, ZIP_DEFLATED, XML, META
JOBS={
    '04-6907-cover-hub':[('cap',63,65),('receiver',192,186)],
    '05-6907-half-frame':[('frame-coupon',128,128)]}
SLOTS={k:1 for job in JOBS.values()for k,_,_ in job}

def make(project,layout,tmp):
    # Keep project and object names aligned to this revision.
    staging=tmp/'assembly.3mf'
    files=print11.make(staging,layout,tmp)
    with ZipFile(staging)as src,ZipFile(project,'x',ZIP_DEFLATED)as dest:
        for n in src.namelist():
            raw=src.read(n)
            if n in (XML,META):
                raw=raw.replace(b'K11 assembly',('K15 '+project.stem).encode()).replace(b'K11 ',b'K15 ')
            dest.writestr(n,raw)
    return files

def main():
    assert __debug__
    for helper in (print11,audit11):
        helper.D=D
        helper.JOBS=JOBS
        helper.SLOTS=SLOTS
        helper.stock=stock
    folder=D/'jobs'
    folder.mkdir(exist_ok=True)
    orig=load(K11/'plates/verified.json')
    assert ams.digest(ams.EXE)==orig['exe'] and ams.digest(ams.EXE.parent/'BambuStudio.dll')==orig['engine']
    audit_only=sys.argv[1:]==['--reaudit']
    if sys.argv[1:] and not audit_only:
        assert all(s in ('4',)for s in sys.argv[1:])
        for job in (list(JOBS)[int(j)-4] for j in sys.argv[1:]):
            project=folder/(job+'.3mf')
            out=folder/(job+'.gcode.3mf')
            assert not any((folder/(job+suffix)).exists() for suffix in ('.3mf','.gcode.3mf','.json','.png','-top.png'))
            with tempfile.TemporaryDirectory(dir=D)as t:
                make(project,JOBS[job],Path(t))
                result=ams.slice(project,Path(t),out)
                save(folder/(job+'.json'),result)
                with ZipFile(out)as z:
                    for k,j in [('plate',''),('top','-top')]:
                        (folder/(job+j+'.png')).write_bytes(z.read('Metadata/'+k+'_1.png'))
                plate,=result['sliced_plates']
                print(job,plate['total_predication'],plate['warning_message'],flush=True)
    # Reuse the verified K15 lower plate exactly. The inverted upper plate stays excluded.
    lower=D/'plates'
    prior=load(lower/'verified.json')['plates']['05-6907-half-frame']
    data=dict(plates={},script=ref(Path(__file__)),exe=orig['exe'],engine=orig['engine'],
              helpers=[ref(Path(h.__file__)) for h in (print11,audit11,audit14,ams,flex13)],
              previous=ref(K11/'plates/verified.json'))
    for k,layout in JOBS.items():
        data['plates'][k]=audit14.check(folder if k.startswith('04')else lower,k,layout,stock,SLOTS)
    assert data['plates']['05-6907-half-frame']==prior
    for key in ('grams','seconds','estimated_USD','changes'):
        total=sum(p[key] for p in data['plates'].values())
        data[key]=total
        data['all_'+key]=total+next(iter(orig['plates'].values()))[key]+sum(p[key]for p in list(load(K14/'plates/verified.json')['plates'].values())[:2])
        print(key,total,data['all_'+key])
    path=folder/'verified.json'
    if audit_only:
        # Refresh the audit's code references only after a fresh, identical full reconstruction.
        old=load(path)
        assert old.keys()==data.keys()
        assert all(data[k]==old[k] for k in data if k not in ('script','helpers'))
        assert [h['path']for h in old['helpers']]==[h['path']for h in data['helpers']]
        save(path,data)
    elif sys.argv[1:]:
        assert not path.exists()
        save(path,data)
    else:assert load(path)==data

if __name__=='__main__':main()
