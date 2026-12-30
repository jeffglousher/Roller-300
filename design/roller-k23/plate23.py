"""K23 production wheel, tire, ring and repeat drive. Offline Bambu jobs only."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'roller-k22'))
from carrier22 import *
from plate20 import bridges,print11,audit11,ams,tempfile,ZipFile,ZIP_DEFLATED,XML,META
D=Path(__file__).resolve().parent
KIT=D.parent/'roller-kit'
PRE=load(K20/'register.json')
JOBS={k:[(k,128,128)]for k in ['wheel','rim-ring','tread','lid']}
JOBS['repeat']=[('key',51,40),('donor-servo-adapter',210,42),('nut',47,181),('receiver',202,185)]
JOBS['spacer']=[('inner',128,128)]

def items():
    v=PRE['installed']|load(KIT/'rim-b/build.json')['parts']|load(D.parent/'roller-k12/shaft/build.json')['parts']
    v.update(PRE['installed'])
    v['lid']=load(K20/'joint/build.json')['parts']['lid']
    for k in ['wheel','rim-ring','tread','lid']:
        assert v[k]['step']==K['files']['cap' if k=='lid' else k]
    return v

def run(key,build=False):
    orig=load(K15/'pack/verified.json')
    assert ams.digest(ams.EXE)==orig['exe'] and ams.digest(ams.EXE.parent/'BambuStudio.dll')==orig['engine']
    name='K23-'+key
    layout=JOBS[key]
    slots={k:4 if k=='tread'else 1 for k,_,_ in layout}
    folder=D/key
    for helper in (print11,audit11):
        helper.D=D
        helper.JOBS={name:layout}
        helper.SLOTS=slots
        helper.stock=items
    project=folder/(name+'.3mf')
    out=folder/(name+'.gcode.3mf')
    print('Checking',name,flush=True)
    if build:
        folder.mkdir()
        with tempfile.TemporaryDirectory(dir=D)as t:
            staging=Path(t)/'assembly.3mf'
            print11.make(staging,layout,Path(t))
            with ZipFile(staging)as src,ZipFile(project,'x',ZIP_DEFLATED)as dest:
                for n in src.namelist():
                    raw=src.read(n)
                    if n in (XML,META):
                        raw=raw.replace(b'K11 assembly',name.encode()).replace(b'K11 ',b'K23 ')
                    dest.writestr(n,raw)
            result=ams.slice(project,Path(t),out)
            save(folder/(name+'.json'),result)
            with ZipFile(out)as z:
                for k,j in [('plate',''),('top','-top')]:
                    (folder/(name+j+'.png')).write_bytes(z.read('Metadata/'+k+'_1.png'))
            print(result['sliced_plates'][0]['warning_message'],flush=True)
    rec=audit11.check(folder,name,layout)
    with ZipFile(project)as z:
        settings=json.loads(z.read(audit11.CONF))
        for k,v in rec['settings'].items():assert settings[k]==v,k
    data=dict(job=rec,script=ref(Path(__file__)),helper=ref(K20/'plate20.py'),audit=ref(Path(audit11.__file__)),
              parent=ref(K15/'pack/verified.json'),bridges=bridges(rec))
    if build:save(folder/'verified.json',data)
    assert load(folder/'verified.json')==data
    print(key,rec['grams'],rec['seconds'],rec['estimated_USD'],rec['bed_bbox_mm'],flush=True)
if __name__=='__main__':
    assert __debug__
    for k in sys.argv[1:]:
        if k!='--build':run(k,'--build' in sys.argv)
