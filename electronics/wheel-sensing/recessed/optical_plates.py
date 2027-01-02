"""Build offline two-material Prepare projects. The slicer receives only a private scratch path."""
from pathlib import Path
import json,sys,tempfile,xml.etree.ElementTree as ET,hashlib
from zipfile import ZipFile, ZIP_DEFLATED
import numpy as np
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[2]/'design/roller-k23'))
import plate23 as p
from plate23 import META,XML,ams,read,ref,load,save
CONF=ams.CONF
core='{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'
ET.register_namespace('',core[1:-1])
base=p.D/'wheel/K23-wheel.3mf'
def compose(name,dest):
    source=D/'wheel' if name=='wheel' else D/'coupon'
    data=load(source/'wheel.json')
    assert ref(base)==load(p.D/'wheel/verified.json')['job']['files'][0]
    with ZipFile(base)as z:raw={i:z.read(i) for i in z.namelist()}
    m=ET.fromstring(raw[XML])
    cfg=ET.fromstring(raw[META])
    ob=cfg.find('object')
    ob.remove(ob.find('part'))
    title='Roller K23 recessed axial '+name+' - review'
    ob.find("metadata[@key='name']").set('value',title)
    m.find(core+"metadata[@name='Title']").text=title
    res=m.find(core+'resources')
    res.clear()
    cfg.find("plate/metadata[@key='plater_name']").set('value',title)
    cfg.find("plate/metadata[@key='filament_maps']").set('value','1 1')
    pts=[]
    for i,(part,idx)in enumerate([('body','1'),('marks','3')],1):
        f=data['meshes'][part]['file']
        tri=np.frombuffer(read(f),dtype='3f,(3,3)f,u2',offset=84)['f1']
        v,inv=np.unique(tri.reshape(-1,3),axis=0,return_inverse=True)
        pts.append(v)
        label='Black wheel material' if i==1 else 'White sectors'
        obj=ET.SubElement(res,core+'object',id=idx,type='model',name=label)
        me=ET.SubElement(obj,core+'mesh')
        vv=ET.SubElement(me,core+'vertices')
        for row in v:ET.SubElement(vv,core+'vertex',dict(zip('xyz',map(str,map(float,row)))))
        ff=ET.SubElement(me,core+'triangles')
        for row in inv.reshape(-1,3):ET.SubElement(ff,core+'triangle',dict(zip(['v1','v2','v3'],map(str,row))))
        meta=ET.SubElement(ob,'part',id=idx,subtype='normal_part')
        for k,val in [('name',label),('extruder',str(i))]:ET.SubElement(meta,'metadata',key=k,value=val)
        ET.SubElement(meta,'mesh_stat',face_count=str(len(tri)),edges_fixed='0',degenerate_facets='0',facets_removed='0',facets_reversed='0',backwards_edges='0')
    sub=ET.SubElement(ET.SubElement(res,core+'object',id='2',type='model',name=title),core+'components')
    for idx in ['1','3']:ET.SubElement(sub,core+'component',objectid=idx)
    allv=np.vstack(pts).astype(float)
    x,y,z=((allv.max(0)+allv.min(0))/2).tolist()
    mat=[1,0,0,0,0,-1,0,1,0,128-x,128-z,float(allv[:,1].max())]
    m.find(core+'build')[0].set('transform',' '.join(map(str,mat)))
    c=json.loads(ams.settings(raw[CONF],[1,2]))
    c.update(filament_colour=['#000000','#FFFFFF'],print_sequence='by layer',
             enable_prime_tower='1',wipe_tower_x=['8'],wipe_tower_y=['8'],
             prime_tower_width='28',prime_tower_brim_width='3',prime_tower_rib_wall='0',
             flush_into_support='0')
    assert c['filament_type']==['PETG','PETG'] and c['enable_support']=='0'
    raw[CONF]=json.dumps(c).encode()
    for k,r in [(META,cfg),(XML,m)]:raw[k]=ET.tostring(r,encoding='utf-8',xml_declaration=True)
    with ZipFile(dest,'x',ZIP_DEFLATED)as z:
        for k,v in raw.items():z.writestr(k,v)
    return mat
def run(name):
    assert name in ['wheel','coupon'] and __debug__
    orig=load(p.K15/'pack/verified.json')
    assert ams.digest(ams.EXE)==orig['exe'] and ams.digest(ams.EXE.parent/'BambuStudio.dll')==orig['engine']
    with tempfile.TemporaryDirectory(dir=D)as tmp:
        t=Path(tmp)
        project=t/('K23-'+name+'-axial.3mf')
        mat=compose(name,project)
        out=t/'offline.gcode.3mf'
        q=ams.slice(project,t,out)['sliced_plates'][0]
        print(name,q['filaments'],q['total_predication'],q['filament_change_times'],q['warning_message'],flush=True)
        with ZipFile(out)as z:
            code=z.read('Metadata/plate_1.gcode')
            (D/(name+'-top.png')).write_bytes(z.read('Metadata/top_1.png'))
            from axial_paths import check
            result=check(name,mat,code,q)
        dest=D/project.name
        dest.write_bytes(project.read_bytes())
        save(D/(name+'-slice.json'),dict(project=ref(dest),parent=ref(base),engine=orig['engine'],exe=orig['exe'],transform=mat,measurements=result,sha256_toolpath=hashlib.sha256(code).hexdigest(),summary=q))
if __name__=='__main__':
    for key in sys.argv[1:]:run(key)





