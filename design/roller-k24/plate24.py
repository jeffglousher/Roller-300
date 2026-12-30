"""Build one editable X2D job per side, including its unused installed pin."""
from pathlib import Path
import sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'roller-k23'))
import plate23 as base

LAYOUT=[('key',51,38),('inner',204,41),('wheel-center',49,186),('lid',194,183)]
def run(build=False):
    assert __debug__
    name='K24-side'
    slots={k:1 for k,x,y in LAYOUT}
    orig=base.load(base.K15/'pack/verified.json')
    assert base.ams.digest(base.ams.EXE)==orig['exe'] and base.ams.digest(base.ams.EXE.parent/'BambuStudio.dll')==orig['engine']
    folder=D/'side'
    for helper in (base.print11,base.audit11):
        helper.D=D
        helper.JOBS={name:LAYOUT}
        helper.SLOTS=slots
        helper.stock=base.items
    project=folder/(name+'.3mf')
    out=folder/(name+'.gcode.3mf')
    if build:
        folder.mkdir()
        with base.tempfile.TemporaryDirectory(dir=D)as t:
            staging=Path(t)/'assembly.3mf'
            base.print11.make(staging,LAYOUT,Path(t))
            with base.ZipFile(staging)as src,base.ZipFile(project,'x',base.ZIP_DEFLATED)as dest:
                for n in src.namelist():
                    raw=src.read(n)
                    if n in (base.XML,base.META):
                        raw=raw.replace(b'K11 assembly',name.encode()).replace(b'K11 ',b'K24 ')
                    dest.writestr(n,raw)
            result=base.ams.slice(project,Path(t),out)
            base.save(folder/(name+'.json'),result)
            print(result['sliced_plates'][0]['warning_message'],flush=True)
            with base.ZipFile(out)as z:
                for k,j in [('plate',''),('top','-top')]:
                    (folder/(name+j+'.png')).write_bytes(z.read('Metadata/'+k+'_1.png'))
    rec=base.audit11.check(folder,name,LAYOUT)
    with base.ZipFile(project)as z:
        settings=base.json.loads(z.read(base.audit11.CONF))
        assert all(settings[k]==v for k,v in rec['settings'].items())
    data=dict(job=rec,script=base.ref(Path(__file__)),helpers=[base.ref(Path(m.__file__))for m in
              (base,base.print11,base.audit11,base.ams)]+[base.ref(base.K20/'plate20.py')],
              parent=base.ref(base.K15/'pack/verified.json'),bridges=base.bridges(rec))
    if build:base.save(folder/'verified.json',data)
    assert base.load(folder/'verified.json')==data
    print(name,rec['grams'],rec['seconds'],rec['estimated_USD'],rec['bed_bbox_mm'],flush=True)
    return data
if __name__=='__main__':
    assert sys.argv[1:] in ([],['--build'])
    run('--build' in sys.argv)
