"""Count toolpath crossings through the K7 pin used in both assemblies."""
from bearing_review import *
from flat7 import split
import subprocess, tempfile, re, os

def sections(raw):
    x=y=None
    rows=[]
    # The unrotated K7 pin has local X = print X - 128.55 and Z = print Y - 128.
    # Probe a long straight leg section, the latch, then the last 0.4 mm of the tip.
    cuts={'leg':-13.113,'latch':-21.437,'near_tip':-24.743}
    for line in raw.decode().splitlines():
        if line.startswith('; CHANGE_LAYER'):
            rows.append({n:[[],[]]for n in cuts})
        if not rows:continue
        if line.startswith('; FEATURE: '):kind=line[11:].strip()
        if not line.startswith(('G1 ','G0 ','G2 ','G3 ')):continue
        v={k:float(i)for k,i in re.findall(r'\b([XYE])([+-]?[\d.]+)',line.split(';')[0])}
        if not {'X','Y'}&set(v):continue
        a,b=x,y
        x,y=v.get('X',x),v.get('Y',y)
        if v.get('E',0)<=0:continue
        assert line.startswith('G1 ')
        for k,offset in cuts.items():
            t=128.55+offset
            if min(a,x)<=t<max(a,x):
                z=round(b+(t-a)*(y-b)/(x-a)-128,4)
                rows[-1][k][int(z>0)].append([z,kind])
    assert len(rows)==16
    return rows

def counts(rows):
    return {k:sorted({len(side)for row in rows for side in row[k]})for k in rows[0]}

def run(dest):
    assert __debug__ and not dest.exists()
    old=load(K7/'flat/slice.json')
    exe=slicer.INSTALL/'bambu-studio.exe'
    assert digest(exe)==old['exe'] and digest(slicer.INSTALL/'BambuStudio.dll')==old['engine']
    d=receipt(__file__)|dict(inputs=[ref(K7/'flat/slice.json'),ref(K7/'flat7.py'),old['project']])
    project=ROOT/old['project']['path']
    read(old['project'])
    with tempfile.TemporaryDirectory(dir=D)as t:
        output=Path(t)/'slice.3mf'
        subprocess.run([str(exe),'--debug','2','--arrange','0','--slice','0','--export-3mf',
            str(output),str(project)],cwd=t,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT,
            env=dict(os.environ,TEMP=t,TMP=t),timeout=140,creationflags=subprocess.CREATE_NO_WINDOW,check=True)
        assert slicer.verify_sliced_geometry(project,output)['passed']
        with zipfile.ZipFile(output)as z:
            raw=z.read('Metadata/plate_1.gcode')
            assert split(raw)==old['slot'] and slicer.inspect_gcode(raw)==old['toolpaths']
            d['path_sha256']=sha(raw)
            d['crossings']=sections(raw)
            d['counts']=counts(d['crossings'])
            print(d['counts'],d['crossings'][7],d['path_sha256']==old['path_sha256'])
    finish(d)
    d['status']='checked'
    save(dest,d)
if __name__=='__main__':run(D/'pin.json')
