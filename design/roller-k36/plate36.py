"""Editable 246 mm wheel and repeatable, temporary X2D slicing trials."""
from wheel36 import *
from slice35 import pack,PROFILE
from zipfile import ZipFile,ZIP_DEFLATED
from xml.etree import ElementTree as ET
import tempfile
import paths25
import check25
import re
import hashlib

PLATE=D/'plate'
PROJECT=PLATE/'K36-Wheel-246.3mf'
NAME='Wheel 246'
# Keep the full socket height and shoulder transitions on layer boundaries.
HEIGHTS=b'object_id=1|0;0.2;10.19;0.2;10.2;0.1;10.49;0.1;10.5;0.2;14.49;0.2;14.5;0.1;14.79;0.1;14.8;0.2;16.09;0.2;16.1;0.1;16.3;0.1'
EXPECTED=[*range(2,103,2),103,104,105,*range(107,146,2),146,147,148,*range(150,161,2),162,163]


def options(density,top=3,bottom=3,angle=22.5,width=.48):
    return dict(top_shell_layers=str(top),bottom_shell_layers=str(bottom),top_shell_thickness=str(round(top*.2,2)),
                sparse_infill_density=str(density)+'%',sparse_infill_pattern='gyroid',
                outer_wall_line_width=str(width),infill_direction=str(angle))


MODIFIER=W/'modifier.stl'


def socket_region(raw,n,percent):
    # Native Ø58 cylinder is only a process modifier. Both volumes share
    # the parent build transform and the same Y stations in assembly space.
    root=ET.fromstring(raw)
    if n==pack.META:
        tag=ET.SubElement(root.find('object'),'part',id='3',subtype='modifier_part')
        ET.SubElement(tag,'metadata',key='name',value='Socket gyroid '+str(percent)+'%')
        ET.SubElement(tag,'metadata',key='sparse_infill_density',value=str(percent)+'%')
        ET.SubElement(tag,'mesh_stat',face_count='388',edges_fixed='0',degenerate_facets='0',
                      facets_removed='0',facets_reversed='0',backwards_edges='0')
    else:
        assert k.ref(MODIFIER)['sha256']=='46c037d1e0959b2aafceb170257dc75b36972262839d6c10ca1e49dd7bc9a62e'
        ns=pack.CORE
        res=root.find(ns+'resources')
        item=ET.Element(ns+'object',id='3',type='model')
        res.insert(1,item)
        mesh=ET.SubElement(item,ns+'mesh')
        pts,faces=ET.SubElement(mesh,ns+'vertices'),ET.SubElement(mesh,ns+'triangles')
        idx={}
        for tri in pack.print11.slicer.create_project.__globals__['read_stl'](MODIFIER):
            for v in tri:
                if tuple(v) not in idx:
                    idx[tuple(v)]=len(idx)
                    ET.SubElement(pts,ns+'vertex',dict(zip('xyz',map(str,v))))
            ET.SubElement(faces,ns+'triangle',{'v'+str(j):str(idx[tuple(p)]) for j,p in enumerate(tri)})
        ET.SubElement(res.find(ns+"object[@id='2']/"+ns+'components'),ns+'component',objectid='3')
    return ET.tostring(root,encoding='utf-8',xml_declaration=True)


def project(path,tmp,part,settings,local=0):
    pack.NAME='K36 Full diameter'
    pack.LAYOUT=[(NAME,'wheel',128.,128.,0)]
    pack.D=D
    pack.STOCK['wheel']=part
    src=tmp/'draft.3mf'
    pack.compose(src,tmp)
    with ZipFile(src)as a,ZipFile(path,'x',ZIP_DEFLATED)as b:
        for n in a.namelist():
            raw=a.read(n)
            if n in (pack.META,pack.XML):
                raw=raw.replace(b'K25 ',b'K36 ').replace(b' DS10 review HOLD',b' K36 bench')
                if local:
                    raw=socket_region(raw,n,local)
            if n==pack.CONF:
                cfg=json.loads(raw)
                cfg.update(settings)
                cfg['different_settings_to_system'][0]+=';'+';'.join(sorted(settings))
                raw=json.dumps(cfg).encode()
            b.writestr(n,raw)
        b.writestr(PROFILE,HEIGHTS)


def layers(code):
    first,*rows=code.decode().split('; CHANGE_LAYER\n')
    last=first.rsplit('; FEATURE: ',1)[-1].splitlines()[0]
    blocks=[]
    for row in rows:
        # Single-object jobs have no cancellation boundaries.
        blocks.append('; FEATURE: '+last+'\n'+row.split('; FEATURE: Custom\n; filament end')[0])
        last=row.rsplit('; FEATURE: ',1)[-1].splitlines()[0]
    heights=[round(10*float(re.search(r'^; Z_HEIGHT: ([.0-9]+)',row,re.M)[1]),4)for row in rows]
    return blocks,heights


def inspect(job,report,part,cfg):
    assert report['return_code']==0
    row,=report['sliced_plates']
    assert not row['warning_message'] and not row['filament_change_times']
    with ZipFile(job)as z:
        plate,=ET.fromstring(z.read('Metadata/slice_info.config')).findall('plate')
        meta={i.get('key'):i.get('value')for i in plate.findall('metadata')}
        assert meta['support_used']==meta['outside']=='false' and not plate.findall('warning')
        obj,=plate.findall('object')
        assert obj.get('skipped')=='false' and obj.get('name')=='K36 '+NAME
        bed=json.loads(z.read('Metadata/plate_1.json'))
        a,b,c,d=bed['bbox_all']
        margin=min(a,b,256-c,256-d)
        assert margin>4 and not bed['is_seq_print']
        code=z.read('Metadata/plate_1.gcode')
        assert hashlib.md5(code).hexdigest()==z.read('Metadata/plate_1.gcode.md5').decode().strip().lower()
        check25.temperature(code,70)
        assert not re.search(rb'^; FEATURE: (Inner wall|Support|Prime tower)',code,re.M)
        conf=json.loads(z.read(pack.CONF))
        for key,v in (check25.SETTINGS|cfg).items():
            assert conf[key]==v,(key,conf[key],v)
        mass=row['filaments'][0]['total_used_g']
        assert abs(float(meta['weight'])-mass)<.01
    blocks,heights=layers(code)
    bridges=paths25.bridges(blocks)
    return dict(grams=mass,seconds=int(meta['prediction']),cost_USD=mass*float(conf['filament_cost'][0])/1000,
                settings=cfg,engine=pack.engine(),stl=part['stl'],sha256=k.sha(code),margin_mm=margin,
                bridges=bridges,peak_mm=max(x['max_interval_mm']for x in bridges),tenths=heights)


def trial(name,cfg,local=0):
    assert __debug__
    part=wheel()
    out=D/'trials'/(name+'.json')
    out.parent.mkdir(exist_ok=True)
    assert not out.exists()
    with tempfile.TemporaryDirectory(dir=D)as t:
        tmp=Path(t)
        path,job=tmp/PROJECT.name,tmp/'trial.gcode.3mf'
        project(path,tmp,part,cfg,local)
        report=pack.slice_project(path,tmp,job)
        a=inspect(job,report,part,cfg)
        if local:
            with ZipFile(job)as z:
                items=ET.fromstring(z.read(pack.META)).findall('object/part')
                print([x.get('subtype')for x in items],flush=True)
                assert [x.get('subtype')for x in items]==['normal_part','modifier_part']
                assert items[1].find("metadata[@key='sparse_infill_density']").get('value')==str(local)+'%'
            a.update(modifier=k.ref(MODIFIER),local_percent=local)
        k.save(out,a)
        print(name,a['grams'],a['seconds'],a['peak_mm'],a['margin_mm'],a['tenths'][48:],flush=True)


if __name__=='__main__':
    for d in sys.argv[1:]:
        trial(d,options(int(d)))
