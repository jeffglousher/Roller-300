"""Offline X2D plate checks, preserving the K20 profile. No printer commands."""
from core21 import *
from plate20 import bridges,print11,audit11,audit14,ams,tempfile,ZipFile,ZIP_DEFLATED,XML,META
q=math.sqrt(.5)
print11.slicer.create_project.__globals__['MATRICES']['diagonal']=[q,q,0,-q,q,0,0,0,1]
JOBS={'holder':[('lid',53,69),('frame-coupon',203,180)],'chassis':[('frame',128,128)],
      'shoe':[('shoe',128,128)],'cradle':[('cradle',128,128)]}
def items():
    v=load(K20/'joint/build.json')['parts']|load(D/'core/build.json')['parts']
    if (D/'lower/build.json').exists():v.update(load(D/'lower/build.json')['parts'])
    v['frame']['pose']='diagonal'
    return v

def run(key,build=False):
    orig=load(K15/'pack/verified.json')
    assert ams.digest(ams.EXE)==orig['exe'] and ams.digest(ams.EXE.parent/'BambuStudio.dll')==orig['engine']
    name='K21-'+key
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
                        raw=raw.replace(b'K11 assembly',name.encode()).replace(b'K11 ',b'K21 ')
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
