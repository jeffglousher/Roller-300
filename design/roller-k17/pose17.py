"""Reopen the installed lid and a separate bed-oriented copy directly in native CAD."""
from assembly17 import *
def main():
    folder=D/'detail'
    folder.mkdir()
    src=load(D/'final/views.json')
    assert __debug__ and src['runtime']==runtime_receipt() and selected()==src['files']
    r=dict(runtime=src['runtime'],script=ref(Path(__file__)),prior=src['model'],files={'cap':src['files']['cap']})
    with NativeCadClient(timeout_seconds=175)as c:
        a=Maker(c)
        c.call('cad_new_project',{})
        def solid(k,v,rgb):
            read(v)
            b=a.import_ref(k,ROOT/v['path'])
            a.call('set_body_appearance',dict(body_id=b,color=dict(zip('rgba',(*rgb,255))),material_name='PETG',
                brand='K17',color_name=k,filament_type='PETG',filament_id=None,density_g_cm3=None,diameter_mm=1.75))
            return b
        b=solid('K17 single lid',src['files']['cap'],(51,198,165))
        a.call('solid_move_copy',dict(body_ids=[b],copy=True,translation=dict(x=128,y=197.75,z=148),
            rotation=[1.,0.,0.,0.],pivot=dict(x=0,y=0,z=0)))
        t=a.added()
        r['poses']=a.bodies()
        p=next(p for p in r['poses']if p['id']==t)
        assert math.dist(p['bbox_min'],[86.5,70.25,0])<.0001 and math.dist(p['bbox_max'],[169.5,185.75,25])<.0001
        view(c,'01 Print face down',[t],[344,-14,172],[128,128,12])
        view(c,'02 Flipped for installation',[b],[217,209,296],[0,69.75,136])
        view(c,'03 Bearing seats up',[t],[128,-110,112],[128,128,12])
        view(c,'04 Plan',[b],[0,69.8,420],[0,69.75,136])
        c.call('recall_named_view',dict(name='01 Print face down'))
        path=folder/'K17-orientation.limo'
        d=json.loads(a.save(path))
        c.call('cad_new_project',{})
        replay(c,path)
        assert {b,t}=={v['id']for v in a.bodies()if v['triangle_count']}
        r.update(model=ref(path),views=[v['name']for v in d['views']],features=len(d['document']['history']['features']))
        save(folder/'views.json',r)
    show(path,folder,[(0,'down'),(1,'up'),(2,'seat'),(3,'plan')])
if __name__=='__main__':main()
