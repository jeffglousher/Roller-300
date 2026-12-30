"""Standalone close-ups of the free prints. Offsets are display-only."""
from k14 import *
sys.path.insert(0,str(K10.parent/'roller-k10-review'))
from cameras import capture

def run():
    folder=D/'survey'
    folder.mkdir()
    src=load(D/'review/views.json')
    assert __debug__ and src['runtime']==runtime_receipt() and src['files']==selected()
    r=dict(model=None,runtime=src['runtime'],script=ref(Path(__file__)),prior=src['model'],ids={},files={})
    colors={'cushion':(237,92,120),'liner':(165,120,226),'frame-coupon':(102,163,197),'receiver':(247,179,75)}
    with NativeCadClient(timeout_seconds=200)as c:
        a=Maker(c)
        c.call('cad_new_project',{})
        for k,rgb in colors.items():
            v=parts()[k]['step']
            read(v)
            r['files'][k]=v
            b=a.import_ref(k,ROOT/v['path'])
            r['ids'][k]=b
            kind='TPU' if k in ('cushion','liner') else 'PETG'
            a.call('set_body_appearance',dict(body_id=b,color=dict(zip('rgba',(*rgb,255))),material_name=kind,
                brand='K14',color_name=k,filament_type=kind,filament_id=None,density_g_cm3=None,diameter_mm=1.75))
        cup,liner,frame,hub=r['ids'].values()
        view(c,'01 Two wear parts',[cup,liner],[32,-148,213],[3,62,120],{cup:[-21,0,0],liner:[19,-65,0]})
        view(c,'02 Socket entry',[cup,hub],[147,-180,252],[0,78,118],{cup:[0,-19,0]})
        view(c,'03 Production cut',[frame],[389,327,299],[0,72,86])
        view(c,'04 Bearing arch',[frame],[325,174,116],[0,95,90])
        view(c,'05 Rounded pockets',[cup],[27,-51,154],[0,61,121])
        c.call('recall_named_view',dict(name='01 Two wear parts'))
        dest=folder/'K14-free-parts.limo'
        d=json.loads(a.save(dest))
        c.call('cad_new_project',{})
        replay(c,dest)
        assert set(r['ids'].values())=={v['id']for v in a.bodies()if v['triangle_count']}
        r.update(model=ref(dest),views=[v['name']for v in d['views']],features=len(d['document']['history']['features']))
        save(folder/'views.json',r)
    capture(folder,[(0,'wear'),(1,'input'),(2,'frame'),(3,'arch'),(4,'relief')])
if __name__=='__main__':run()
