"""One compact PETG bench plate. Reuse exact K24 meshes and print orientations."""
from pathlib import Path
import sys, os, subprocess, re, math, json, tempfile
from zipfile import ZipFile, ZIP_DEFLATED
import xml.etree.ElementTree as ET
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'roller-k24'))
import check24 as old
from check24 import K15,ROOT,STOCK,ams,read,ref,load,save,sha,print11,audit11,XML,META
CONF=audit11.CONF
PREV=load(old.D/'register.json')
NAME='K25-Twin-PETG'
CORE='{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'
ET.register_namespace('',CORE[1:-1])
# Name, base shape, x, y, rotation about bed Z. Spacer and adapter are independent objects.
CELL=[('lid',71.39,66.01,135),('wheel-center',28.7,130.48,0),('receiver',26.95,80.92,0),
      ('nut',132.51,37.31,0),('inner',91.87,25.68,0),('donor-servo-adapter',91.87,25.68,0),('key',146.62,9.83,180)]
LAYOUT=[('frame','frame',128.,128.,45)]
for hand in ('L','R'):
    for k,x,y,deg in CELL:
        if hand=='R':x,y,deg=256-x,256-y,(deg+180)%360
        LAYOUT.append((k+'-'+hand,k,x,y,deg))
LAYOUT.append(('tool','tool',17.5,13.06,180))

def engine():
    parent=load(K15/'pack/verified.json')
    info=dict(exe=ams.digest(ams.EXE),engine=ams.digest(ams.EXE.parent/'BambuStudio.dll'))
    assert all(parent[k]==v for k,v in info.items())
    return info

def compose(project,tmp,sequence='by layer',density=5):
    layout=[(n,x,y)for n,k,x,y,a in LAYOUT]
    stock={}
    matrices=print11.slicer.create_project.__globals__['MATRICES']
    for n,k,x,y,angle in LAYOUT:
        mesh=STOCK[k]
        basis=matrices[mesh['pose']]
        co,si=[round(f(math.radians(angle)),14)for f in (math.cos,math.sin)]
        mat=[]
        for i in range(0,9,3):
            u,v,w=basis[i:i+3]
            mat.extend([u*co-v*si,u*si+v*co,w])
        if k=='lid':
            pts=[(q[0]*mat[0]+q[1]*mat[3],q[0]*mat[1]+q[1]*mat[4])
                 for tri in print11.slicer.create_project.__globals__['read_stl'](ROOT/mesh['stl']['path'])for q in tri]
            shifts=[(min(d)+max(d))/2 for d in zip(*pts)]
            i=next(i for i,t in enumerate(layout)if t[0]==n)
            layout[i]=(n,x+shifts[0]-69.75*mat[3],y+shifts[1]-69.75*mat[4])
        matrices[n]=mat
        stock[n]=mesh|dict(pose=n)
    print11.D=D
    print11.JOBS={NAME:layout}
    print11.SLOTS={n:1 for n in stock}
    print11.stock=lambda:stock
    src=tmp/'assembly.3mf'
    print11.make(src,layout,tmp)
    with ZipFile(src)as source, ZipFile(project,'x',ZIP_DEFLATED)as dest:
        for p in source.namelist():
            raw=source.read(p)
            if p==XML:
                raw=raw.replace(b'K11 assembly',NAME.encode())
            elif p==CONF:
                c=json.loads(raw)
                changes=dict(print_sequence=sequence,wall_loops='1',sparse_infill_density=f'{density}%',
                             brim_type='no_brim',brim_width='0')
                c.update(changes)
                c['different_settings_to_system'][0]+=';'+';'.join(sorted(changes))
                raw=json.dumps(c).encode()
            elif p==META:
                cfg=ET.fromstring(raw)
                cfg.find("plate/metadata[@key='plater_name']").set('value',NAME)
                for obj,(n,k,x,y,deg)in zip(cfg.findall('object'),LAYOUT,strict=True):
                    for e in obj.findall(".//metadata[@key='name']"):e.set('value','K25 '+n)
                    if k in ('frame','receiver'):
                        for key,val in [('brim_type','outer_only'),('brim_width','2'if k=='frame'else'2.5')]:
                            obj.insert(1,ET.Element('metadata',key=key,value=val))
                raw=ET.tostring(cfg,encoding='utf-8',xml_declaration=True)
            dest.writestr(p,raw)

def slice_project(project,tmp,out):
    p=subprocess.run([str(ams.EXE),'--debug','2','--arrange','0','--slice','0','--export-3mf',str(out),str(project)],
        cwd=tmp,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=dict(os.environ,TEMP=str(tmp),TMP=str(tmp)),
        timeout=360,creationflags=subprocess.CREATE_NO_WINDOW)
    data=load(tmp/'result.json')
    if p.returncode:
        print('Slicer rejection',p.returncode,data.get('error_string','')[:450],flush=True)
    return data

def build(folder,sequence='by layer',density=5):
    assert __debug__ and folder.parent==D
    s=engine()
    folder.mkdir()
    name=folder/NAME
    with tempfile.TemporaryDirectory(dir=D)as t:
        tmp=Path(t)
        project=folder/(NAME+'.3mf')
        out=folder/(NAME+'.gcode.3mf')
        compose(project,tmp,sequence,density)
        print(sequence,density,ref(project)['bytes'],flush=True)
        result=slice_project(project,tmp,out)
        save(folder/'slice.json',result)
        assert result['return_code']==0
        with ZipFile(out)as z:
            for view in ['plate','top']:(folder/(view+'.png')).write_bytes(z.read('Metadata/'+view+'_1.png'))
            meta={m.get('key'):m.get('value')for m in ET.fromstring(z.read('Metadata/slice_info.config')).findall('plate/metadata')}
            print('meta',meta,flush=True)
            print('bounds',json.loads(z.read('Metadata/plate_1.json'))['bbox_all'],flush=True)
        plate,=result['sliced_plates']
        print('warnings',plate['warning_message'],flush=True)
        print('material',plate['filaments'],plate['total_predication'],flush=True)

def control():
    f=D/'twin'/'sequential.json'
    assert not f.exists()
    source=D/'twin'/(NAME+'.3mf')
    with tempfile.TemporaryDirectory(dir=D)as t:
        tmp=Path(t)
        project=tmp/'sequential.3mf'
        out=tmp/'result.3mf'
        with ZipFile(source)as src,ZipFile(project,'x',ZIP_DEFLATED)as dst:
            for n in src.namelist():
                raw=src.read(n)
                if n==CONF:
                    c=json.loads(raw)
                    assert c['print_sequence']=='by layer'
                    c['print_sequence']='by object'
                    raw=json.dumps(c).encode()
                dst.writestr(n,raw)
        r=slice_project(project,tmp,out)
        save(f,dict(**engine(),source=ref(source),changed='print_sequence to by object',result=r))
        assert r['return_code']==-63 and 'Object conflicts' in r['error_string']
if __name__=='__main__':
    assert __debug__
    if sys.argv[1:]==['--build']:build(D/'twin')
    elif sys.argv[1:]==['--control']:control()
    else:raise ValueError('Specify --build or --control in a fresh destination')
