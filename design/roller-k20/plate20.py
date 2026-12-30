"""Support-free X2D offline comparison using K20 production cut and same profile."""
from joint20 import *
from slice_flush15 import print11,audit11,audit14,ams,tempfile,ZipFile,ZIP_DEFLATED,XML,META
import re
JOBS={'holder':[('lid',53,69),('frame-coupon',203,180)],
      'fit':[('journal',56,50),('test-base',194,47),('donor-servo-adapter',60,179),('test-lid',196,179)],
      'lock':[('key',51,40),('tool',210,42),('nut',47,181),('receiver',202,185)]}

def items():
    prev=load(K19/'register.json')
    return prev['installed']|prev['bench_tool']|load(D/'trial/build.json')['parts']|stock()


def bridges(job):
    with ZipFile(ROOT/job['files'][1]['path']) as z:
        raw=z.read('Metadata/plate_1.gcode')
    assert sha(raw)==job['gcode_sha256']
    blocks=raw.decode().split('; CHANGE_LAYER\n')[1:]
    report={}
    for obj,rec in enumerate(job['paths']['order'],8):
        layers={}
        for n,part in enumerate(blocks[:rec['layers']],1):
            assert re.findall(r'^; OBJECT_ID: (\d+)',part,re.M) in ([[str(obj)],[]] if len(job['paths']['order'])==1 else [[str(obj)]])
            if '; FEATURE: Bridge' not in part:continue
            role=None
            p={}
            lines=[]
            for line in part.splitlines():
                if line.startswith('; FEATURE: '):role=line[11:].strip()
                if not re.match('^G[0123] ',line):continue
                prev=p.copy()
                v={k:float(x)for k,x in re.findall(r'\b([XYE])([-.0-9]+)',line.split(';')[0])}
                p.update(v)
                if role=='Bridge' and v.get('E',0)>0 and ('X'in v or 'Y'in v):
                    assert line.startswith('G1 ') and 'X'in prev and 'Y'in prev
                    lines.append(math.hypot(p['X']-prev['X'],p['Y']-prev['Y']))
            if lines:layers[str(n)]=dict(count=len(lines),longest_move_mm=round(max(lines),3))
        assert [int(n)for n in layers]==rec['inspection_layers'].get('Bridge',[])
        assert sum(v['count']for v in layers.values())==rec['features'].get('Bridge',0)
        blocks=blocks[rec['layers']:]
        report[rec['name']]=layers
    assert not blocks
    return report

def run(key,build=False):
    orig=load(K15/'pack/verified.json')
    assert ams.digest(ams.EXE)==orig['exe'] and ams.digest(ams.EXE.parent/'BambuStudio.dll')==orig['engine']
    name='K20-'+key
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
                        raw=raw.replace(b'K11 assembly',name.encode()).replace(b'K11 ',b'K20 ')
                    dest.writestr(n,raw)
            result=ams.slice(project,Path(t),out)
            save(folder/(name+'.json'),result)
            with ZipFile(out)as z:
                for k,j in [('plate',''),('top','-top')]:
                    (folder/(name+j+'.png')).write_bytes(z.read('Metadata/'+k+'_1.png'))
            print(result['sliced_plates'][0]['warning_message'],flush=True)
    rec=audit14.check(folder,name,layout,items,slots)
    data=dict(job=rec,script=ref(Path(__file__)),parent=ref(K15/'pack/verified.json'),bridges=bridges(rec))
    if build:save(folder/'verified.json',data)
    assert load(folder/'verified.json')==data
    print(key,rec['grams'],rec['seconds'],rec['estimated_USD'],[(k,list(v)) for k,v in data['bridges'].items()])
if __name__=='__main__':
    assert __debug__ and sys.argv[2:] in ([],['--build'])
    run(sys.argv[1],bool(sys.argv[2:]))
