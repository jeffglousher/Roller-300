"""Build or audit the new K12 X2D jobs. All slicing is local, no device commands."""
from k12 import *
import print11, audit11
from print11 import ams, tempfile, ZipFile, ZIP_DEFLATED, XML, META
JOBS={
    '03-6907-spacer-center':[('inner',57,60),('wheel-center',183,158)],
    '04-6907-caps-hub':[('keeper-out',69,47),('keeper-in',71,192),('receiver',205,133)],
    '05-6907-half-frame':[('frame-coupon',128,128)]}
SLOTS={k:(2 if k in ('inner','wheel-center') else 1)for job in JOBS.values()for k,_,_ in job}

def make(project,layout,tmp):
    # Keep project and object names aligned to this revision.
    staging=tmp/'assembly.3mf'
    files=print11.make(staging,layout,tmp)
    with ZipFile(staging)as src,ZipFile(project,'x',ZIP_DEFLATED)as dest:
        for n in src.namelist():
            raw=src.read(n)
            if n in (XML,META):
                raw=raw.replace(b'K11 assembly',('K12 '+project.stem).encode()).replace(b'K11 ',b'K12 ')
            dest.writestr(n,raw)
    return files

def main():
    assert __debug__
    for helper in (print11,audit11):
        helper.D=D
        helper.JOBS=JOBS
        helper.SLOTS=SLOTS
        helper.stock=parts
    folder=D/'plates'
    folder.mkdir(exist_ok=True)
    orig=load(K11/'plates/verified.json')
    assert ams.digest(ams.EXE)==orig['exe'] and ams.digest(ams.EXE.parent/'BambuStudio.dll')==orig['engine']
    if sys.argv[1:]:
        for job in (list(JOBS)[int(j)-3] for j in sys.argv[1:]):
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
              helpers=[ref(Path(h.__file__)) for h in (print11,audit11,ams)],
              previous=ref(K11/'plates/verified.json'))
    for k,layout in JOBS.items():
        data['plates'][k]=audit11.check(folder,k,layout)
    for key in ('grams','seconds','estimated_USD','changes'):
        total=sum(p[key] for p in data['plates'].values())
        data[key]=total
        data['with_servo_'+key]=total+sum(p[key]for p in list(orig['plates'].values())[:2])
        print(key,total,data['with_servo_'+key])
    path=folder/'verified.json'
    if sys.argv[1:]:
        assert not path.exists()
        save(path,data)
    else:assert load(path)==data

if __name__=='__main__':main()
