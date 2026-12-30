"""Export a geometry-only two-material 3MF and sample the native sector faces."""
from pathlib import Path
from collections import Counter
import xml.etree.ElementTree as ET
import json, math, struct, zipfile, sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from validate import identity,require,ROOT,load as read_review
D=HERE/'encoder'
CORE='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
rel=b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'
mime=b'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>'

def mesh(path,bed):
    raw=path.read_bytes()
    require(len(raw)==84+50*struct.unpack_from('<I',raw,80)[0],path)
    pts={}
    faces=[]
    surface=[]
    edges=Counter()
    for t in struct.iter_unpack('<12x9f2x',raw[84:]):
        xyz=[(round(x,5),round(z-123,5),round(bed-y,5)) for x,y,z in zip(*[iter(t)]*3)]
        face=[pts.setdefault(p,len(pts)) for p in xyz]
        for a,b in zip(face,face[1:]+face[:1]):
            edges[a,b]+=1
        if all(abs(p[2]-(bed-108.4))<.001 for p in xyz):
            surface.append(xyz)
        faces.append(face)
    require(all(a!=b and n==1 and edges[b,a]==1 for (a,b),n in edges.items()),'oriented closed mesh')
    return list(pts),faces,surface

def spans(x,y,tri):
    signs=[(x-a[0])*(b[1]-a[1])-(y-a[1])*(b[0]-a[0]) for a,b in zip(tri,tri[1:]+tri[:1])]
    return min(signs)>=-1e-5 or max(signs)<=1e-5

def export(write=False,coupon=False):
    D=HERE/('coupon' if coupon else 'encoder')
    count=6 if coupon else 48
    r=json.loads((D/'wheel.json').read_bytes())
    root=ET.Element('model',unit='millimeter',xmlns=CORE)
    res=ET.SubElement(root,'resources')
    mats=ET.SubElement(res,'basematerials',id='1')
    tracks=[]
    total=0
    for i,(name,part,color) in enumerate([('body','Dark PETG','#263440'),('marks','White PETG','#FFFFFF')]):
        ET.SubElement(mats,'base',name=part,displaycolor=color)
        entry=r['meshes'][name]
        total+=entry['checks']['absolute_signed_mesh_volume_mm3']
        path=D/(name+'.stl')
        require(identity(path)==entry['file'],name)
        points,triangles,face=mesh(path,110.9 if coupon else 143.7)
        tracks.append(face)
        obj=ET.SubElement(res,'object',id=str(i+2),type='model',name=part,pid='1',pindex=str(i))
        m=ET.SubElement(obj,'mesh')
        vs=ET.SubElement(m,'vertices')
        fs=ET.SubElement(m,'triangles')
        for x,y,z in points:
            ET.SubElement(vs,'vertex',x=str(x),y=str(y),z=str(z))
        for a,b,c in triangles:
            ET.SubElement(fs,'triangle',v1=str(a),v2=str(b),v3=str(c))
    obj=ET.SubElement(res,'object',id='4',type='model',name='M4 optical witness' if coupon else 'M4 two-colour wheel study')
    comp=ET.SubElement(obj,'components')
    for id in ('2','3'):
        ET.SubElement(comp,'component',objectid=id)
    ET.SubElement(ET.SubElement(root,'build'),'item',objectid='4',transform='1 0 0 0 1 0 0 0 1 26 171 0' if coupon else '1 0 0 0 1 0 0 0 1 128 128 0')
    model=ET.tostring(root,encoding='utf-8',xml_declaration=True)
    path=D/'M4-track.3mf'
    parts={'3D/3dmodel.model':model,'[Content_Types].xml':mime,'_rels/.rels':rel}
    if write:
        with zipfile.ZipFile(path,'x') as z:
            for k,v in parts.items():
                z.writestr(zipfile.ZipInfo(k),v,compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(path) as z:
        require(z.testzip() is None and set(z.namelist())==set(parts),'archive')
        for k,v in parts.items():
            require(z.read(k)==v,k)
            ET.fromstring(v)
    # At five positions per sector and three radii, require exactly one material.
    for radius in (116.5,119.1,121.7):
        bins=[]
        for i in range(count):
            samples=[]
            for f in (.02,.25,.5,.75,.98):
                theta=-math.radians(7.5*(i+f))
                x,y=radius*math.cos(theta),radius*math.sin(theta)
                hits=[any(spans(x,y,t) for t in tris) for tris in tracks]
                require(sum(hits)==1,(i,radius,hits))
                samples.append(hits[1])
            require(len(set(samples))==1, i)
            bins.append(samples[0])
        require(sum(bins)==count//2 and all(bins[i]!=bins[i-1] for i in range(count)),bins)
    if coupon:
        print('PASS: test coupon, three cycles, 90 samples')
        return
    baseline=read_review('../../design/modular-preload/wheel-d/build.json')['parts']['wheel']['mesh']['absolute_signed_mesh_volume_mm3']
    delta=100*(total/baseline-1)
    require(abs(delta)<.03,'tessellation difference')
    print(f'PASS: 2 oriented closed volumes, 720 samples, 24 light/dark cycles. Mesh volume difference {delta:.4f}%.')
if __name__=='__main__':
    export('--write' in sys.argv,coupon='--coupon' in sys.argv)
