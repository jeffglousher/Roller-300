"""Export X2D editable coupons. Reslice exact delivered files in disposable local folders."""
from base10 import *
from zipfile import ZipFile, ZIP_DEFLATED
from xml.etree import ElementTree as ET
from slices import zones
import tempfile,subprocess,os,re
from trace10 import paths
PR=D/'print'
CONF='Metadata/project_settings.config'
XML='3D/3dmodel.model'
META='Metadata/model_settings.config'
# Independent objects. Leave space between brim envelopes. One material per plate.
LAYOUTS={'01-release':[('key',128,104),('tool',95,139),('nut',146,139)],
         '02-stack':[('coupon',91,105),('wheel-center',158,105),('short-inner',126,163)]}
def source():
    rows=load(K7/'register.json')['printed']
    return parts10()|{k:rows[k]for k in ('liner','wheel-center','short-inner')}

def single(k,v,tmp,out):
    stl=tmp/'source.stl'
    stl.write_bytes(read(v['stl']))
    role='tread' if k=='liner' else k
    src,settings,refs,bounds=slicer.create_project(stl,tmp,role,v['pose'],False)
    label=('Roller K10 '+k).encode()
    ff='Bambu TPU for AMS' if k=='liner' else 'Bambu PETG HF'
    assert settings['filament_settings_id']==[ff+' @BBL X2D 0.4 nozzle']
    settings.update(filament_ids=['GFU02' if k=='liner' else 'GFG02'],wall_loops='4')
    if k in ('tool','key'):settings.update(brim_type='no_brim',brim_width='0')
    with ZipFile(src) as a,ZipFile(out,'x',ZIP_DEFLATED)as z:
        for n in a.namelist():
            raw=a.read(n)
            if n==CONF:raw=json.dumps(settings).encode()
            elif n.endswith(('.model','.config')):raw=raw.replace((role+' DS10 review HOLD').encode(),label)
            z.writestr(n,raw)
    return dict(stl=v['stl'],pose=v['pose'],bounds=bounds,presets=refs)

def combine(k,layout,out):
    core='{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'
    for i,(name,x,y) in enumerate(layout):
        with ZipFile(PR/(name+'.3mf'))as src:
            doc=ET.fromstring(src.read(XML))
            cfg=ET.fromstring(src.read(META))
            if i==0:
                with ZipFile(PR/'nut.3mf')as t:base={n:t.read(n)for n in t.namelist()}
                master=ET.fromstring(base[XML])
                for m in master.findall(core+'metadata'):
                    if m.get('name')=='Title':m.text='Roller K10 '+k
                master.find(core+'resources').clear()
                master.find(core+'build').clear()
                config=ET.fromstring(base[META])
                config.remove(config.find('object'))
                pl=config.find('plate')
                pl.remove(pl.find('model_instance'))
                for m in pl.findall('metadata'):
                    if m.get('key')=='plater_name':m.set('value','Roller K10 '+k)
            mesh,obj=doc.find(core+'resources')
            part,main=str(2*i+1),str(2*i+2)
            mesh.set('id',part)
            obj.set('id',main)
            obj.find('.//'+core+'component').set('objectid',part)
            master.find(core+'resources').extend([mesh,obj])
            item=doc.find(core+'build')[0]
            item.set('objectid',main)
            mat=list(map(float,item.get('transform').split()))
            mat[9]+=x-128
            mat[10]+=y-128
            item.set('transform',' '.join(map(str,mat)))
            master.find(core+'build').append(item)
            ob=cfg.find('object')
            ob.set('id',main)
            ob.find('part').set('id',part)
            if name in ('key','tool'):
                for j,val in [('brim_type','no_brim'),('brim_width','0')]:
                    ob.insert(1,ET.Element('metadata',key=j,value=val))
            config.insert(i,ob)
            inst=cfg.find('plate/model_instance')
            for e in inst:
                if e.get('key')=='object_id':e.set('value',main)
                if e.get('key')=='identify_id':e.set('value',str(8+i))
            pl.append(inst)
    base.update({n:ET.tostring(root,encoding='utf-8',xml_declaration=True)for n,root in [(XML,master),(META,config)]})
    with ZipFile(out,'x',ZIP_DEFLATED)as z:
        for n,raw in base.items():z.writestr(n,raw)

def check(k,project,tmp):
    exe=slicer.INSTALL/'bambu-studio.exe'
    output=tmp/'sliced.3mf'
    subprocess.run([str(exe),'--debug','2','--arrange','0','--slice','0','--export-3mf',
        str(output),str(project)],cwd=tmp,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT,
        env=dict(os.environ,TEMP=str(tmp),TMP=str(tmp)),timeout=180,creationflags=subprocess.CREATE_NO_WINDOW,check=True)
    geo=slicer.verify_sliced_geometry(project,output)
    with ZipFile(output)as z:
        data=z.read('Metadata/plate_1.gcode')
        plate,=ET.fromstring(z.read('Metadata/slice_info.config')).findall('plate')
        meta={v.get('key'):v.get('value')for v in plate.findall('metadata')}
        assert meta['outside']==meta['support_used']=='false'
        settings=json.loads(z.read(CONF))
        applied={i:settings[i]for i in ('wall_loops','sparse_infill_density','sparse_infill_pattern',
            'enable_support','top_shell_layers','bottom_shell_layers','layer_height','brim_width','brim_type',
            'printer_settings_id','filament_settings_id','filament_ids')}
        row=dict(estimate_g=float(meta['weight']),estimate_s=int(meta['prediction']),project=ref(project),
                 geometry=geo,applied=applied,toolpaths=slicer.inspect_gcode(data),path_sha256=sha(data),
                 warnings=[v.attrib for v in plate.findall('warning')],flags=zones(data))
        print(k,row['estimate_g'],row['estimate_s'],row['warnings'],{j:len(x)for j,x in row['flags'].items()},flush=True)
        assert not row['warnings'] and not row['toolpaths']['support_xy_moves']
        row['checks']=paths(k,data)
        return row

def run():
    assert __debug__
    PR.mkdir()
    r=receipt(__file__)|dict(inputs=[ref(D/n)for n in ('base10.py','trace10.py','lock/build.json','hub/build.json')],
            engine=digest(slicer.INSTALL/'BambuStudio.dll'),exe=digest(slicer.INSTALL/'bambu-studio.exe'),parts={},plates={})
    assert all(r[k]==load(K7/'print/plates.json')[k] for k in ('runtime','engine','exe'))
    try:
        for k,v in (source()|LAYOUTS).items():
            with tempfile.TemporaryDirectory(dir=D)as t:
                p=PR/(k+'.3mf')
                if k in LAYOUTS:combine(k,v,p)
                else:r['parts'][k]=single(k,v,Path(t),p)
                r['plates'][k]=check(k,p,Path(t))
                save(PR/'plates.json',r)
        finish(r)
        r['status']='sliced'
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:600])
        raise
    finally:save(PR/'plates.json',r)
if __name__=='__main__':run()
