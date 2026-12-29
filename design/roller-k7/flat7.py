"""Keep the slot out of the brim and check the actual deposited centerlines, layer by layer."""
from base7 import *
from slices import zones
from zipfile import ZipFile, ZIP_DEFLATED
import tempfile
import subprocess
import re
import os

def split(raw):
    # Local X maps to bed X+128.55, local Z to bed Y+128.
    # Test the straight gap from 0.55 mm short of its radius through the tip.
    result=[]
    x=y=None
    feature=''
    count=0
    for line in raw.decode().splitlines():
        if line.startswith('; CHANGE_LAYER'):
            result.append(dict(min_half_gap=100,upper=0,lower=0))
            continue
        if not result:continue
        if line.startswith('; FEATURE: '):feature=line[11:]
        if not line.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
        v={a:float(b) for a,b in re.findall(r'\b([XYE])([+-]?[\d.]+)',line.split(';')[0])}
        if not {'X','Y'}&set(v):continue
        px,py=x,y
        x,y=v.get('X',x),v.get('Y',y)
        if v.get('E',0)<=0:continue
        assert line.startswith('G1 ') and None not in (x,y,px,py)
        count+=1
        if feature=='Brim':continue
        # Clip the whole line segment to the slit span, including both ends.
        if min(px,x)>123 or max(px,x)<103:continue
        if abs(px-x)<1e-9:
            lo,hi=0,1
        else:
            a,b=sorted(((103-px)/(x-px),(123-px)/(x-px)))
            lo,hi=max(0,a),min(1,b)
        assert lo<=hi
        q=[py+t*(y-py)-128 for t in (lo,hi)]
        assert q[0]*q[1]>0, (len(result),feature,line)
        layer=result[-1]
        layer['min_half_gap']=min(layer['min_half_gap'],*map(abs,q))
        if feature=='Outer wall' and abs(x-px)>10 and max(abs(i)for i in q)<1.5:
            layer['upper' if q[0]>0 else 'lower']+=1
    assert len(result)==16
    assert all(i['upper'] and i['lower'] and i['min_half_gap']>=1.05 for i in result),result
    return dict(all_extruding_xy_moves=count,layers=result)

def run(folder):
    dest=D/folder
    dest.mkdir()
    src=load(D/'print/plates.json')
    orig=D/'print/key.3mf'
    assert src['plates']['key']['project']==ref(orig)
    exe=slicer.INSTALL/'bambu-studio.exe'
    assert digest(exe)==src['exe'] and digest(slicer.INSTALL/'BambuStudio.dll')==src['engine']
    d=receipt(__file__)|dict(inputs=[ref(orig),ref(D/'print/plates.json'),ref(D/'pin/build.json')],
                             exe=src['exe'],engine=src['engine'])
    project=dest/'split-pin.3mf'
    with ZipFile(orig)as old, ZipFile(project,'x',ZIP_DEFLATED)as z:
        for k in old.namelist():
            body=old.read(k)
            if k=='Metadata/project_settings.config':
                conf=json.loads(body)
                conf.update(brim_type='no_brim',brim_width='0')
                body=json.dumps(conf).encode()
            elif k.endswith(('.model','.config')):
                body=body.replace(b'Roller-300 K7 key',b'Roller-300 K7 split pin')
            z.writestr(k,body)
    d['project']=ref(project)
    with tempfile.TemporaryDirectory(dir=D)as t:
        output=Path(t)/'slice.3mf'
        subprocess.run([str(exe),'--debug','2','--arrange','0','--slice','0','--export-3mf',
            str(output),str(project)],cwd=t,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT,
            env=dict(os.environ,TEMP=t,TMP=t),timeout=140,creationflags=subprocess.CREATE_NO_WINDOW,check=True)
        d['geometry']=slicer.verify_sliced_geometry(project,output)
        assert d['geometry']['passed']
        with ZipFile(output)as z:
            data=z.read('Metadata/plate_1.gcode')
            plate,=slicer.ET.fromstring(z.read('Metadata/slice_info.config')).findall('plate')
            metadata={v.get('key'):v.get('value')for v in plate.findall('metadata')}
            assert metadata['outside']==metadata['support_used']=='false'
            settings=json.loads(z.read('Metadata/project_settings.config'))
            expected=src['plates']['key']['applied']|dict(brim_type='no_brim',brim_width='0')
            d['applied']={k:settings[k]for k in expected}
            assert d['applied']==expected
            d.update(estimate_g=float(metadata['weight']),estimate_s=int(metadata['prediction']),
                     toolpaths=slicer.inspect_gcode(data),path_sha256=sha(data),
                     warnings=[v.attrib for v in plate.findall('warning')],flags=zones(data))
            assert not d['warnings'] and not d['toolpaths']['support_xy_moves']
            assert not {'Brim','Bridge','Internal bridge'}&set(d['toolpaths']['positive_xy_moves_by_feature'])
            d['slot']=split(data)
            assert sum(d['toolpaths']['positive_xy_moves_by_feature'].values())==d['slot']['all_extruding_xy_moves']
    finish(d)
    d['status']='zero-support slice'
    save(dest/'slice.json',d)
    print(d['estimate_g'],d['estimate_s'],d['flags'],min(q['min_half_gap']for q in d['slot']['layers']))

if __name__=='__main__':
    assert __debug__
    run(sys.argv[1])
