"""Inspect actual bridge segments on the roofs of the rectangular ports."""
from plates10 import *
def roof(data,n,x0,y0):
    x=y=None
    kind=''
    layer=0
    spans=[]
    for line in data.decode().splitlines():
        if line.startswith('; CHANGE_LAYER'):layer+=1
        if layer>n:break
        if line.startswith('; FEATURE: '):kind=line[11:].strip()
        if not line.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
        p,q=x,y
        v={a:float(b)for a,b in re.findall(r'\b([XYE])([+-]?[\d.]+)',line.split(';')[0])}
        x,y=v.get('X',x),v.get('Y',y)
        if layer!=n or kind!='Bridge' or v.get('E',0)<=0 or not {'X','Y'}&set(v):continue
        if abs((x+p)/2-x0)>21 or abs((y+q)/2-y0)>7:continue
        assert line.startswith('G1 ')
        spans.append((round(p-x0,3),round(q-y0,3),round(x-x0,3),round(y-y0,3)))
    assert spans
    return dict(layer=n,lines=spans,longest=max(math.dist(v[:2],v[2:])for v in spans),
                crosses_center=sum(1 for p,q,x,y in spans if q*y<0),
                through_y=sum(1 for p,q,x,y in spans if q*y<0 and abs(x-p)<.1))

def run():
    sys.path.insert(0,str(K9))
    from trace9 import inspect_paths
    dest=D/'wall-paths.json'
    assert __debug__ and not dest.exists()
    r=receipt(__file__)|dict(inputs=[ref(PR/'plates.json'),ref(K9/'trace9.py')],rows={})
    orig=load(PR/'plates.json')
    exe=slicer.INSTALL/'bambu-studio.exe'
    assert digest(exe)==orig['exe'] and digest(slicer.INSTALL/'BambuStudio.dll')==orig['engine']
    for k,n,x,y in [('01-release',30,146,139),('02-stack',300,91,105),('receiver',449,128,128),('stub',128,128,128)]:
        with tempfile.TemporaryDirectory(dir=D)as t:
            p=orig['plates'][k]
            read(p['project'])
            project=ROOT/p['project']['path']
            out=Path(t)/'sliced.3mf'
            subprocess.run([str(exe),'--debug','2','--arrange','0','--slice','0','--export-3mf',
                str(out),str(project)],cwd=t,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT,
                env=dict(os.environ,TEMP=t,TMP=t),timeout=180,creationflags=subprocess.CREATE_NO_WINDOW,check=True)
            with ZipFile(out)as z:
                raw=z.read('Metadata/plate_1.gcode')
                paths=slicer.inspect_gcode(raw)
                assert not paths['support_xy_moves']
                row=roof(raw,n,x,y)
                print(k,len(row['lines']),row['longest'],row['crosses_center'],row['through_y'],row['lines'][:2],flush=True)
                diff={f:amount-p['toolpaths']['positive_xy_moves_by_feature'].get(f,0)
                      for f,amount in paths['positive_xy_moves_by_feature'].items()
                      if amount!=p['toolpaths']['positive_xy_moves_by_feature'].get(f,0)}
                assert set(paths['positive_xy_moves_by_feature'])==set(p['toolpaths']['positive_xy_moves_by_feature'])
                print('feature change',diff,flush=True)
                journal={}
                if k in ('receiver','02-stack'):
                    # The coupon is the only object at bearing height, except the
                    # edge of the wheel center. Retain the 40 mm journal region.
                    text=raw.decode().splitlines()
                    lines=[]
                    xx=yy=None
                    for line in text:
                        if line.startswith(('G0 ','G1 ','G2 ','G3 ')):
                            vals={a:float(b) for a,b in re.findall(r'\b([XY])([+-]?[\d.]+)',line.split(';')[0])}
                            xx=vals.get('X',xx)
                            yy=vals.get('Y',yy)
                            if not vals:continue
                            if None in (xx,yy):continue
                            if abs(xx-x)>20 or abs(yy-y)>20:continue
                            line=line.split(';')[0]
                            line=re.sub(r'\b([XY])[+-]?[\d.]+',lambda m:m[1]+str(round(vals[m[1]]+128-(x if m[1]=='X'else y),5)),line)
                            if 'X'not in vals:line+=' X'+str(xx+128-x)
                            if 'Y'not in vals:line+=' Y'+str(yy+128-y)
                        lines.append(line)
                    journal=inspect_paths(('\n'.join(lines)).encode(),86 if k=='02-stack'else 56.3)
                    print(len(journal),max(max(v)-min(v) for v in journal.values()),flush=True)
                r['rows'][k]=dict(project=p['project'],hash=sha(raw),roof=row,wall=journal,changes=diff,toolpaths=paths,
                          counts_match=paths==p['toolpaths'],geometry=slicer.verify_sliced_geometry(project,out))
    finish(r)
    save(dest,r)
if __name__=='__main__':run()
