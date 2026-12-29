"""Verify the outside wall centerlines on both journal bands, before printing."""
from base8 import *
import subprocess, tempfile, re, os

def inspect_paths(data,base):
    layers=[]
    x=y=None
    kind=''
    for line in data.decode().splitlines():
        if line.startswith('; CHANGE_LAYER'):
            layers.append([])
        if not layers:continue
        if line.startswith('; FEATURE: '):kind=line[11:].strip()
        if not line.startswith(('G1 ','G0 ','G2 ','G3 ')):continue
        v={k:float(i)for k,i in re.findall(r'\b([XYE])([+-]?[\d.]+)',line.split(';')[0])}
        if not {'X','Y'}&set(v):continue
        before=(x,y)
        x,y=v.get('X',x),v.get('Y',y)
        if v.get('E',0)>0 and kind=='Outer wall':
            if 90<base+.2*(len(layers)-.5)<123:
                assert line.startswith('G1 '),line
                layers[-1].append((before,(x,y)))
    # Intersect every outer wall segment with rays at 15 degree increments.
    def radii(segs):
        hits=[]
        for j in range(2*N):
            t=j*math.pi/N
            s,c=math.sin(t),math.cos(t)
            vals=[]
            for (u,v),(w,z) in segs:
                i=(u-128)*s-(v-128)*c
                k=(w-128)*s-(z-128)*c
                if i*k>0 or i==k:continue
                h=i/(i-k)
                vals.append((u-128+(w-u)*h)*c+(v-128+(z-v)*h)*s)
            assert vals and max(vals)>16.5,(j,vals)
            hits.append(round(max(vals),4))
        return hits
    d={}
    for i,segments in enumerate(layers):
        y=round(base+.2*(i+.5),2)
        if 90.4<=y<=101.5 or 111.4<=y<=122.3:
            d[str(i+1)]=radii(segments)
    return d

def assess(rows,base):
    assert list(map(int,rows))==[i+1 for i in range(480) if 90.4<=round(base+.2*(i+.5),2)<=101.5 or 111.4<=round(base+.2*(i+.5),2)<=122.3]
    assert all(len(row)==2*N for row in rows.values())
    low=min(min(row[1::2])-max(row[::2])for row in rows.values())
    assert low>.14,low
    return dict(min_separation_mm=round(low,4),sections=len(rows),lands_per_section=N,
                min_crest_center_mm=min(min(row[1::2])for row in rows.values()),
                max_crest_center_mm=max(max(row[1::2])for row in rows.values()))

def run(dest):
    assert not dest.exists()
    src=load(D/'print/plates.json')
    exe=slicer.INSTALL/'bambu-studio.exe'
    assert digest(exe)==src['exe'] and digest(slicer.INSTALL/'BambuStudio.dll')==src['engine']
    d=receipt(__file__)|dict(inputs=[ref(D/'print/plates.json'),ref(D/'base8.py')],parts={})
    for name,base in [('gauge',86),('receiver',56.3)]:
        row=src['plates'][name]
        read(row['project'])
        project=ROOT/row['project']['path']
        with tempfile.TemporaryDirectory(dir=D)as t:
            output=Path(t)/'slice.3mf'
            subprocess.run([str(exe),'--debug','2','--arrange','0','--slice','0','--export-3mf',
                str(output),str(project)],cwd=t,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT,
                env=dict(os.environ,TEMP=t,TMP=t),timeout=140,creationflags=subprocess.CREATE_NO_WINDOW,check=True)
            geo=slicer.verify_sliced_geometry(project,output)
            assert geo['passed']
            with zipfile.ZipFile(output)as z:
                data=z.read('Metadata/plate_1.gcode')
                paths=slicer.inspect_gcode(data)
                assert not paths['support_xy_moves']
                rows=inspect_paths(data,base)
                result=assess(rows,base)
                print(name,result,flush=True)
                d['parts'][name]=dict(rows=rows,result=result,project=row['project'],geometry=geo,
                                toolpaths=paths,path_sha256=sha(data))
    finish(d)
    d['status']='paths checked'
    save(dest,d)
if __name__=='__main__':run(D/'trace.json')
