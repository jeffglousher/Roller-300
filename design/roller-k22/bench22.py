"""Offline X2D plate checks, preserving the K20 profile. No printer commands."""
from carrier22 import *
from plate20 import bridges,print11,audit11,audit14,ams,tempfile,ZipFile,ZIP_DEFLATED,XML,META
print11.slicer.create_project.__globals__['MATRICES']['quarter turn']=[0,1,0,-1,0,0,0,0,1]
JOBS={'bench':[('gate',28,128),('carrier',177,128)]}
def items():
    return {'gate':G['parts']['gate'],'carrier':parts()['carrier']|{'pose':'quarter turn'}}

def run(key,build=False):
    orig=load(K15/'pack/verified.json')
    assert ams.digest(ams.EXE)==orig['exe'] and ams.digest(ams.EXE.parent/'BambuStudio.dll')==orig['engine']
    name='K22-bench'
    layout=JOBS[key]
    slots={k:1 for k,_,_ in layout}
    folder=D/key
    for helper in (print11,audit11):
        helper.D=D
        helper.JOBS={name:layout}
        helper.SLOTS=slots
        helper.stock=items
    project=folder/(name+'.3mf')
    out=folder/(name+'.gcode.3mf')
    if build:
        folder.mkdir()
        with tempfile.TemporaryDirectory(dir=D)as t:
            staging=Path(t)/'assembly.3mf'
            print11.make(staging,layout,Path(t))
            with ZipFile(staging)as src,ZipFile(project,'x',ZIP_DEFLATED)as dest:
                for n in src.namelist():
                    raw=src.read(n)
                    if n in (XML,META):
                        raw=raw.replace(b'K11 assembly',name.encode()).replace(b'K11 ',b'K22 ')
                    dest.writestr(n,raw)
            result=ams.slice(project,Path(t),out)
            save(folder/(name+'.json'),result)
            with ZipFile(out)as z:
                for k,j in [('plate',''),('top','-top')]:
                    (folder/(name+j+'.png')).write_bytes(z.read('Metadata/'+k+'_1.png'))
            print(result['sliced_plates'][0]['warning_message'],flush=True)
    rec=audit14.check(folder,name,layout,items,slots)
    data=dict(job=rec,script=ref(Path(__file__)),helper=ref(K20/"plate20.py"),parent=ref(K15/'pack/verified.json'),bridges=bridges(rec))
    if build:save(folder/'verified.json',data)
    assert load(folder/'verified.json')==data
    print(key,rec['grams'],rec['seconds'],rec['estimated_USD'],[(k,list(v)) for k,v in data['bridges'].items()])
if __name__=='__main__':
    assert __debug__ and sys.argv[2:] in ([],['--build'])
    run(sys.argv[1],bool(sys.argv[2:]))
