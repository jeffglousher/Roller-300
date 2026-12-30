"""Build or audit the new K14 X2D jobs. All slicing is local, no device commands."""
from k14 import *
import print11, audit11, audit14, flex13
def stock():
    return parts()
from print11 import ams, tempfile, ZipFile, ZIP_DEFLATED, XML, META
JOBS={
    '02-TPU-gyroid':[('cushion',62,75),('liner',190,176)],
    '03-6907-spacer-center':[('inner',57,60),('wheel-center',183,158)],
    '04-6907-caps-hub':[('keeper-out',69,47),('keeper-in',71,192),('receiver',205,133)],
    '05-6907-half-frame':[('frame-coupon',128,128)]}
SLOTS={k:(4 if k in ("cushion","liner") else 2 if k in ('inner','wheel-center') else 1)for job in JOBS.values()for k,_,_ in job}

def make(project,layout,tmp):
    # Keep project and object names aligned to this revision.
    staging=tmp/'assembly.3mf'
    files=print11.make(staging,layout,tmp)
    if project.stem.startswith('02-'):
        preset=tmp/'profile.3mf'
        flex13.modify(staging,preset,flex13.profile(2,35))
        staging=preset
    with ZipFile(staging)as src,ZipFile(project,'x',ZIP_DEFLATED)as dest:
        for n in src.namelist():
            raw=src.read(n)
            if n in (XML,META):
                raw=raw.replace(b'K11 assembly',('K14 '+project.stem).encode()).replace(b'K11 ',b'K14 ')
            if n==META and project.stem.startswith('02-'):
                tag=b'<object id="4">'
                assert raw.count(tag)==1
                raw=raw.replace(tag,tag+b'<metadata key="sparse_infill_density" value="45%" />')
            dest.writestr(n,raw)
    return files

def main():
    assert __debug__
    for helper in (print11,audit11):
        helper.D=D
        helper.JOBS=JOBS
        helper.SLOTS=SLOTS
        helper.stock=stock
    folder=D/'plates'
    folder.mkdir(exist_ok=True)
    orig=load(K11/'plates/verified.json')
    assert ams.digest(ams.EXE)==orig['exe'] and ams.digest(ams.EXE.parent/'BambuStudio.dll')==orig['engine']
    audit_only=sys.argv[1:]==['--reaudit']
    if sys.argv[1:] and not audit_only:
        assert all(s in ('2','3','4','5')for s in sys.argv[1:])
        for job in (list(JOBS)[int(j)-2] for j in sys.argv[1:]):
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
    if not all((folder/(job+'.json')).exists() for job in JOBS):return
    data=dict(plates={},script=ref(Path(__file__)),exe=orig['exe'],engine=orig['engine'],
              helpers=[ref(Path(h.__file__)) for h in (print11,audit11,audit14,ams,flex13)],
              previous=ref(K11/'plates/verified.json'))
    for k,layout in JOBS.items():
        data['plates'][k]=audit14.check(folder,k,layout,stock,SLOTS)
    for key in ('grams','seconds','estimated_USD','changes'):
        total=sum(p[key] for p in data['plates'].values())
        data[key]=total
        data['with_servo_'+key]=total+sum(p[key]for p in list(orig['plates'].values())[:1])
        print(key,total,data['with_servo_'+key])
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
