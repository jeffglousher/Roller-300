"""Side-laid A110B, rear mate. Replays K13 in a private Limo child. Millimetres."""
from pathlib import Path
import json, sys, tempfile, math
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'design/modular-drive'))
from common import Maker, NativeCadClient, ref, read, load, save, view, replay
from check_battery_corridors import occurrences, query

class Study(Maker):
    def call(self,method,args):
        return self.c.call(method,args)

def bounds(d,i,dx=0):
    return [[x+dx,y,z] for x,y,z in (d['poses'][str(i)][n] for n in ('bbox_min','bbox_max'))]

def gap(a,b):
    return math.sqrt(sum(max(0,u-q,p-v)**2 for u,v,p,q in zip(*a,*b)))

def nearest(a,others):
    d,n=min((gap(a,b),n) for n,b in others.items())
    return round(d,4),n

def run():
    assert __debug__
    target=HERE/'LowRear.limo'
    assert not target.exists()
    kp=ROOT/'design/roller-k13/review/views.json'
    hp=ROOT/'electronics/hub-r09/installed/assembly.json'
    k,h=load(kp),load(hp)
    for r in k['model'],k['files']['frame'],h['model']: read(r)
    drives={side+'.'+n:bounds(k,i) for side in ('left','right') for n,i in k[side].items()}
    hub={n:bounds(h,i,-33) for n,i in h['parts'].items()}
    info=dict(release=False,units='mm, mm3, degrees',test='static geometry only',original=k['model'],
              source=ref(kp),hub=ref(hp),script=ref(Path(__file__).resolve()),dims={},exact={},gaps={})
    dims,checks=info['dims'],info['exact']
    with NativeCadClient(timeout_seconds=225) as c, tempfile.TemporaryDirectory(dir=HERE) as tmp:
        m=Study(c)
        doc=replay(c,ROOT/k['model']['path'])
        m.ids={b['id'] for b in m.bodies()}
        frame=k['singles']['frame']
        drive=list(k['left'].values())+list(k['right'].values())
        assert set(drive+[frame])<=m.ids
        print('replayed K13',len(m.ids),flush=True)
        c.call('cad_set_document_name',dict(name='Roller 300 / K13 derivative / low battery and rear wall dock / fit only'))
        parts={}
        def tint(b,name,rgb):
            m.call('set_body_appearance',dict(body_id=b,color=dict(zip('rgba',(*rgb,255))),
                material_name='Fit volume',brand='Roller',color_name=name,filament_type='Reference',
                filament_id=None,density_g_cm3=None,diameter_mm=1.75))
        def block(name,a,s,rgb):
            b=m.box(name,a,s)
            parts[name]=b
            dims[name]=[a,[x+y for x,y in zip(a,s)]]
            tint(b,name,rgb)
            return b
        def check(name,a,b,expected='clear'):
            g={v['body_id']:v for v in occurrences(c,{a,b})}
            r=query(c,g[a],g[b])['pair']
            d,v=round(r['minimum_clearance_mm'],4),round(r['overlap_volume_mm3'],4)
            checks[name]=[d,v]
            print(name,d,v,flush=True)
            assert (v>0 if expected=='overlap' else (v==0 and (d==0 if expected=='seat' else d>0))),name
        graphite=(45,62,81); blue=(24,139,164);gold=(238,148,46); lime=(127,205,151)
        pack=block('A110B',[-73.5,-25,36],[147,50,44],gold)
        check('stock_frame_pack',frame,pack,'overlap')
        # A U bridge connects the outboard rails below the pack. Preserve the servo lands.
        for y in (-31,27):
            m.combine(frame,m.box('Return web '+str(y),[-19.7,y,30],[39.4,4,30]))
        m.combine(frame,m.box('Cross tie',[-19.7,-31,30],[39.4,62,4]))
        m.combine(frame,m.box('Battery passage',[-30,-27,34],[60,54,48]),'cut')
        check('revised_frame_pack',frame,pack)
        for side in ('left','right'):
            check('revised_frame_servo_'+side,frame,k[side]['servo'],'seat')
            check('pack_servo_'+side,pack,k[side]['servo'])
        print('derivative',flush=True)
        from common import mesh_review, find_base64, compact_native_stl
        _,raw=find_base64(m.call('solid_export_stl',dict(body_ids=[frame],scope='definition',linear_deflection=.03,angular_deflection=.15)))
        mesh=mesh_review(compact_native_stl(raw)[0])
        info['frame_mesh']={n:mesh[n] for n in ('connected_components','boundary_edge_count','nonmanifold_edge_count')}
        print(info['frame_mesh'],flush=True)
        assert list(info['frame_mesh'].values())==[1,0,0]
        boot=block('USB plug reserve',[73.5,-21,41],[36,42,34],(109,123,141))
        # A removable liner rides above the new cross tie. Only the end face is exposed.
        tray=block('Sled',[-70.5,-26.5,34],[141,53,2],blue)
        for y in (-26.5,25):
            block('Cheek '+str(y),[-70.5,y,36],[141,1.5,13],blue)
        check('tie_sled',frame,tray,'seat')
        check('battery_sled',tray,pack,'seat')
        check('battery_plug',pack,boot,'seat')
        stops=[]
        for side in (-1,1):
            y=53.5 if side==1 else -63.5
            stops.append(block('Bumper '+str(side),[-78.5,y,38],[35,10,17],blue))
            block('Shoulder '+str(side),[-43.5,26.5 if side==1 else -63.5,38],[12,37,11],blue)
        structure=list(parts.values())
        # Datums only. No change in the R09 or E04 assemblies.
        block('R09 envelope',[-40,-47,147.8],[102.3,94,82.2],(62,100,127))
        block('Depth',[62.3,-5,158.3],[.4,10,5],lime)
        block('Thermal',[62.3,6.5,199.5],[.4,13,13],lime)
        block('E04 envelope',[-71.395,-43,132],[16.6,86,56],(40,122,98))
        vehicle=list(parts.values())
        base=block('A1903',[-96.5,-51.5,6.5],[23,103,103],graphite)
        backing=block('Wall bracket',[-136.5,-39,19],[40,78,78],(106,123,147))
        for side,stop in zip((-1,1),stops):
            y=53.5 if side==1 else -63.5
            check('shoulder_'+str(side),stop,parts['Shoulder '+str(side)],'seat')
            post=block('Stop '+str(side),[-136.5,y,38],[58,10,17],lime)
            check('stop_'+str(side),post,stop,'seat')
            check('base_bumper_'+str(side),base,stop)
        check('base_battery',base,pack,'seat')
        check('base_sled',base,tray)
        check('base_frame',base,frame)
        check('base_bracket',base,backing,'seat')
        station=list(parts.values())[len(vehicle):]
        for name,b in parts.items():
            if b not in structure+station: continue
            a=dims[name]
            d=info['gaps'][name]=dict(drive=nearest(a,drives),hub=nearest(a,hub))
            if b in station:
                sweep=[[-310,*a[0][1:]],a[1]]
                d.update(sweep_drives=nearest(sweep,drives),sweep_hub=nearest(sweep,hub))
            assert min(p[0] for p in d.values())>0,d
        info['blocked']={}
        for n,a in hub.items():
            if n.startswith(('Floor lens','Down LED')):
                lo,hi=a
                col=[[*lo[:2],0],hi]
                if gap(col,dims['A110B'])==0: info['blocked'][n]=col
        assert len(info['blocked'])==5
        hidden={k[s][n] for s in ('left','right') for n in k[s] if n.startswith(('wheel','rim','trim','tread'))}
        full=drive+[frame]+vehicle+station
        core=[b for b in full if b not in hidden]
        views=[('Rear approach',full,[-379,-447,289],[-19,0,107],{i:[-66,0,0] for i in station}),
               ('Across axle',core,[0,-611,122],[-16,0,111],{}),
               ('Charging end',core,[-338,-404,171],[-36,0,102],{i:[-92,0,0] for i in station}),
               ('Sled passage',[frame]+structure+[k[s]['servo'] for s in ('left','right')],[310,-150,-65],[0,0,87],{}),
               ('Seated',full,[-373,327,238],[-23,0,113],{})]
        for title,ids,eye,at,ofs in views:view(c,'Side dock / '+title,ids,eye,at,ofs)
        c.call('recall_named_view',dict(name='Side dock / Rear approach'))
        model=json.loads(c.call('cad_project_model',{})['value'])
        c.call('project_set_visibility',dict(hidden_body_ids=sorted(m.ids-set(full)),hidden_sketch_names=[s['name'] for s in model['sketches']],hidden_datum_plane_ids=[]))
        path=Path(tmp)/target.name
        m.save(path)
        c.call('cad_new_project',{})
        replayed=replay(c,path)
        i=len(doc['views'])
        assert len(replayed['views'])==i+len(views) and {v['id'] for v in m.bodies()}==m.ids
        assert path.stat().st_size<3400000
        for r in k['model'],k['files']['frame'],h['model']: read(r)
        with target.open('xb') as dest:dest.write(path.read_bytes())
        info.update(model=ref(target),features=len(replayed['document']['history']['features']),parts=parts,
                    labels={i+1:'approach',i+2:'side',i+3:'core',i+4:'sled'},replayed=True)
        save(HERE/'study.json',info)
        print('saved',info['model'],flush=True)
if __name__=='__main__':run()

