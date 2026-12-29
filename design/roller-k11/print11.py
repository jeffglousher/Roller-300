"""Offline Bambu Studio on the received X2D configuration. No printer actions."""
from k11 import *
import tempfile,zipfile,os
sys.path.insert(0,str(K10.parent/'roller-k10-ams'))
import arrange as ams
from plates10 import CONF,XML,META,ET,ZipFile,ZIP_DEFLATED

JOBS={
 '01-Servo-and-fit':[('key',55,40),('strap-end',182,45),('servo-keeper',60,152),
                      ('nut-slot',202,155),('donor-servo-adapter',126,227)],
 '02-Input-TPU':[('cushion',128,128)],
 '03-Hub-and-caps':[('keeper-out',69,47),('keeper-in',71,192),('receiver',205,133)],
 '04-Integrated-frame':[('frame-coupon',128,128)]}
SLOTS={k:2 if k=='key' else 4 if k=='cushion' else 1 for j in JOBS.values() for k,_,_ in j}
def stock():
    registry=load(K10/'register.json')
    return registry['printed']|registry['gauges']|parts()

def make(project,layout,tmp):
    files={}
    items=stock()
    for key,x,y in layout:
        v=items[key]
        work=tmp/key
        work.mkdir()
        stl=work/'source.stl'
        stl.write_bytes(read(v['stl']))
        src,_,_,_=slicer.create_project(stl,work,'tread' if key=='cushion' else key,v['pose'],False)
        files[key]=src
    ams.SLOTS.update(SLOTS)
    mid=tmp/'intermediate.3mf'
    ams.combine(project.stem,layout,mid,files)
    with ZipFile(mid)as a,ZipFile(project,'x',ZIP_DEFLATED)as z:
        for n in a.namelist():
            raw=a.read(n)
            if n in (XML,META):raw=raw.replace(b'K10 ',b'K11 ')
            z.writestr(n,raw)
    return files

def run(folder,names):
    assert __debug__ and folder.parent==D
    orig=load(K10/'print/plates.json')
    assert orig['exe']==ams.digest(ams.EXE) and orig['engine']==ams.digest(ams.EXE.parent/'BambuStudio.dll')
    folder.mkdir(exist_ok=True)
    for n in names:
        job=list(JOBS)[int(n)-1]
        project=folder/(job+'.3mf')
        output=folder/(job+'.gcode.3mf')
        assert not project.exists()and not output.exists()
        print(job,flush=True)
        with tempfile.TemporaryDirectory(dir=D)as t:
            tmp=Path(t)
            make(project,JOBS[job],tmp)
            result=ams.slice(project,tmp,output)
            save(folder/(job+'.json'),result)
            with ZipFile(output)as z:
                (folder/(job+'.png')).write_bytes(z.read('Metadata/plate_1.png'))
                (folder/(job+'-top.png')).write_bytes(z.read('Metadata/top_1.png'))
            p=result['sliced_plates'][0]
            print(p['filaments'],p['total_predication'],p['warning_message'],flush=True)
if __name__=='__main__':run(D/sys.argv[1],sys.argv[2:])
