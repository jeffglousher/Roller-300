"""Build regular editable 3MF projects with a common by-layer process."""
from wheel26 import *
from packed25 import CONF, META, XML, CORE, ZipFile, ZIP_DEFLATED, ET, tempfile, print11
import copy
P=D/'plates'
NAME='Roller-K26-Prepare'
PAIR=[('bare-128-L','bare-128',75.,75.,0),('bare-128-R','bare-128',181.,181.,0)]
DRIVE=[row for row in pack.LAYOUT if row[1]!='wheel-center']
def project(path,layout,temp):
    sub=temp/path.stem
    sub.mkdir()
    pack.NAME=path.stem
    pack.LAYOUT=layout
    pack.D=D
    pack.STOCK['bare-128']=load(W/'wheel.json')['part']
    staging=sub/'draft.3mf'
    pack.compose(staging,sub)
    with ZipFile(staging)as a,ZipFile(path,'x',ZIP_DEFLATED)as b:
        for n in a.namelist():
            raw=a.read(n)
            if n==META:raw=raw.replace(b'K25 ',b'K26 ')
            if n==XML:raw=raw.replace(b' DS10 review HOLD',b' K26 bench')
            b.writestr(n,raw)
def both(path,left,right):
    with ZipFile(left)as a,ZipFile(right)as b,ZipFile(path,'x',ZIP_DEFLATED)as o:
        assert a.read(CONF)==b.read(CONF)
        for p in a.namelist():
            if p not in (XML,META):
                o.writestr(p,a.read(p))
                continue
            m,s=ET.fromstring(a.read(p)),ET.fromstring(b.read(p))
            count=len(DRIVE)
            if p==XML:
                m.find(CORE+"metadata[@name='Title']").text=NAME
                for obj in s.find(CORE+'resources'):
                    obj.set('id',str(int(obj.get('id'))+2*count))
                    for inst in obj.findall('.//'+CORE+'component'):
                        inst.set('objectid',str(int(inst.get('objectid'))+2*count))
                    m.find(CORE+'resources').append(obj)
                for it in s.find(CORE+'build'):
                    it.set('objectid',str(int(it.get('objectid'))+2*count))
                    t=it.get('transform').split()
                    t[9]=str(float(t[9])+307.2)
                    it.set('transform',' '.join(t))
                    m.find(CORE+'build').append(it)
            else:
                for j,obj in enumerate(s.findall('object')):
                    for node in (obj,obj.find('part')):node.set('id',str(int(node.get('id'))+2*count))
                    m.insert(count+j,obj)
                plate=s.find('plate')
                plate.find("metadata[@key='plater_id']").set('value','2')
                for entry in plate.findall('model_instance'):
                    for k,add in [('object_id',2*count),('identify_id',count)]:
                        n=entry.find("metadata[@key='"+k+"']")
                        n.set('value',str(int(n.get('value'))+add))
                m.insert(len(m)-1,plate)
            o.writestr(p,ET.tostring(m,encoding='utf-8',xml_declaration=True))
def slice_to(src,folder):
    folder.mkdir()
    print(src.name,flush=True)
    with tempfile.TemporaryDirectory(dir=D)as t:
        dst=folder/(src.stem+'.gcode.3mf')
        r=pack.slice_project(src,Path(t),dst)
        save(folder/'slice.json',r)
        assert not r['return_code']
        with ZipFile(dst)as z:
            for i,p in enumerate(r['sliced_plates'],1):
                data=json.loads(z.read(f'Metadata/plate_{i}.json'))
                print(i,p['id'],p['warning_message'],p['filaments'][0]['total_used_g'],p['total_predication'],data['bbox_all'],len(data['bbox_objects']),flush=True)
                (folder/f'top-{i}.png').write_bytes(z.read(f'Metadata/top_{i}.png'))
if __name__=='__main__':
    assert __debug__
    pack.engine()
    P.mkdir()
    a=P/'01-Frame-and-drives.3mf'
    b=P/'02-Bare-wheels.3mf'
    main=P/(NAME+'.3mf')
    with tempfile.TemporaryDirectory(dir=D)as t:
        project(a,DRIVE,Path(t))
        project(b,PAIR,Path(t))
        both(main,a,b)
    slice_to(main,P/'audit')
