"""Offline Bambu Studio X2D sequential plates, sourced only from the K10 meshes."""
from bearings import *
NAMES=['Bambu PETG Basic','Bambu PETG Basic','Bambu PETG Translucent','Bambu TPU for AMS']
SWATCH=['#000000','#FCE300','#DFE8EE','#5898DD']
SLOTS={'wheel-center':2,'nut':1,'tool':1,'key':2,'short-inner':2,'coupon':1,
       'bearing1':3,'bearing2':3,'liner':4}
# The two clear envelopes go first. Move light to dark, with the 61.9 mm hub last.
PETG=[('bearing1',38.1,138.9),('bearing2',217.9,117.1),
      ('key',31.9,246),('short-inner',26.6,26.6),('wheel-center',133.4,31.5),
      ('tool',238.4,13),('nut',131.5,201.6),('coupon',229.4,229.4)]
TPU=[('liner',128,128)]
JOBS={'01-K10-PETG':PETG,'02-K10-TPU':TPU}
EXE=slicer.INSTALL/'bambu-studio.exe'
def settings(seed,slots):
    c=json.loads(seed)
    sources={}
    ff=[NAMES[i-1]+' @BBL X2D 0.4 nozzle' for i in slots]
    env=slicer.create_project.__globals__['settings_for'].__globals__
    pp=[env['expanded_profile']('filament',n,sources)for n in ff]
    for key in set.union(*(set(p) for p in pp))&set(c):
        values=[p.get(key,c[key])for p in pp]
        if all(isinstance(v,list)for v in values):
            c[key]=sum(values,[])
    n=len(pp)
    flush=[[0,650,800,800],[360,0,580,800],[320,360,0,800],[800,800,800,0]]
    c.update(print_sequence='by object',filament_settings_id=ff,filament_ids=[p['filament_id'] for p in pp],
             filament_colour=[SWATCH[i-1]for i in slots],
             filament_self_index=[str(i) for i,p in enumerate(pp,1)for _ in p['filament_extruder_variant']],
             filament_volume_map=['0']*n,filament_map=['1']*n,filament_map_2=['1']*n,filament_nozzle_map=['1']*n,
             filament_map_mode='Manual',physical_extruder_map=['1','0'],master_extruder_id='1',
             inherits_group=['']*(n+2),
             different_settings_to_system=[c['different_settings_to_system'][0]+';print_sequence']+['']*(n+1),
             flush_volumes_matrix=[str(flush[i-1][j-1])for i in slots for j in slots]*2,
             flush_volumes_vector=['140']*(n*2),flush_multiplier=['1']*2,flush_multiplier_fast=['1.2']*2)
    return json.dumps(c).encode()

def combine(k,layout,out,folders):
    slots=sorted({SLOTS[key]for key,_,_ in layout})
    core='{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'
    for i,(name,x,y) in enumerate(layout):
        with ZipFile(folders[name])as src:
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
            ob.find("metadata[@key='extruder']").set("value",str(slots.index(SLOTS[name])+1))
            for e in ob.findall(".//metadata[@key='name']"):
                e.set('value','K10 '+name+(' static dummy' if name.startswith('bearing') else ''))
            config.insert(i,ob)
            inst=cfg.find('plate/model_instance')
            for e in inst:
                if e.get('key')=='object_id':e.set('value',main)
                if e.get('key')=='identify_id':e.set('value',str(8+i))
            pl.append(inst)
    pl.find("metadata[@key='filament_maps']").set("value",' '.join(['1']*len(slots)))
    base[CONF]=settings(base[CONF],slots)
    base.update({n:ET.tostring(root,encoding='utf-8',xml_declaration=True)for n,root in [(XML,master),(META,config)]})
    with ZipFile(out,'x',ZIP_DEFLATED)as z:
        for n,raw in base.items():z.writestr(n,raw)


def compose(k,layout,tmp,out):
    folders={}
    for name,x,y in layout:
        if name.startswith('bearing'):
            sd=tmp/name
            sd.mkdir()
            p=sd/(name+'.3mf')
            single(name,load(D/'rings/build.json')['parts'][name],sd,p)
        else:
            original=load(PR/'plates.json')['plates'][name]['project']
            read(original)
            p=ROOT/original['path']
            assert p==PR/(name+'.3mf')
        folders[name]=p
    combine(k,layout,out,folders)
def slice(project,tmp,output):
    p=subprocess.run([str(EXE),'--debug','2','--arrange','0','--slice','0','--export-3mf',
        str(output),str(project)],cwd=tmp,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
        env=dict(os.environ,TEMP=str(tmp),TMP=str(tmp)),timeout=200,creationflags=subprocess.CREATE_NO_WINDOW)
    if p.returncode:
        print(p.returncode,p.stdout.decode(errors='replace')[-1400:])
        if (tmp/'result.json').exists():print((tmp/'result.json').read_text()[:800])
        raise RuntimeError('Bambu rejected layout')
    return load(tmp/'result.json')

def build(folder):
    assert __debug__
    folder.mkdir()
    for k,layout in JOBS.items():
        project=folder/(k+'.3mf')
        output=folder/(k+'.gcode.3mf')
        with tempfile.TemporaryDirectory(dir=D)as t:
            compose(k,layout,Path(t),project)
            result=slice(project,Path(t),output)
            save(folder/(k+'.json'),result)
            with ZipFile(output)as z:
                if layout==PETG:(folder/'top.png').write_bytes(z.read('Metadata/top_1.png'))
                (folder/(k+'.png')).write_bytes(z.read('Metadata/plate_1.png'))
            r=result['sliced_plates'][0]
            print(k,r['filaments'],r['total_predication'],r['filament_change_times'],r.get('warning_message'),flush=True)
if __name__=='__main__':
    assert len(sys.argv)==2 and Path(sys.argv[1]).name==sys.argv[1]
    build(D/sys.argv[1])
