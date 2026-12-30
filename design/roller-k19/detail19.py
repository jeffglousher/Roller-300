"""Native inspection, longitudinal section through upper rings, and exact print orientation."""
from assembly19 import *
def make():
    folder=D/'detail'
    folder.mkdir()
    src=load(D/'final/views.json')
    assert __debug__ and src['runtime']==runtime_receipt() and selected()==src['files']
    r=dict(runtime=src['runtime'],script=ref(Path(__file__)),prior=src['model'],files=src['files'])
    with NativeCadClient(timeout_seconds=180)as c:
        a=Maker(c)
        c.call('cad_new_project',{})
        def paint(b,k,rgb):
            a.call('set_body_appearance',dict(body_id=b,color=dict(zip('rgba',(*rgb,255))),material_name='Study',
                brand='K19',color_name=k,filament_type='PETG',filament_id=None,density_g_cm3=None,diameter_mm=1.75))
        def solid(k,rgb):
            v=src['files'][k]
            read(v)
            b=a.import_ref(k,ROOT/v['path'])
            paint(b,k,rgb)
            return b
        green=(47,199,161)
        b=solid('cap',green)
        a.call('solid_move_copy',dict(body_ids=[b],copy=True,translation=dict(x=128,y=197.75,z=154),
            rotation=[1.,0.,0.,0.],pivot=dict(x=0,y=0,z=0)))
        t=a.added()
        paint(t,'Print face down',green)
        p=next(p for p in a.bodies()if p['id']==t)
        assert math.dist(p['bbox_min'],[86.5,70.25,0])<.0001 and math.dist(p['bbox_max'],[169.5,185.75,31])<.0001
        f=solid('frame-coupon',(63,91,118))
        sections=[]
        for k,color in [('cap',green),('bearing1',(197,210,222)),('bearing2',(197,210,222)),
                          ('inner',(229,125,65)),('receiver',(246,184,65)),('wheel-center',(87,155,212))]:
            s=shifted(c,a,b,[0,0,0]) if k=='cap' else solid(k,color)
            a.combine(s,a.box('Section '+k,[-9,55,124],[9,88,33]),'intersect')
            paint(s,'Section '+k,color)
            sections.append(s)
        view(c,'01 Upper shaft section',sections,[225,99,140],[0,99,140])
        view(c,'02 Upper shaft oblique',sections,[227,156,179],[0,99,140])
        view(c,'03 Lid installed',[b],[206,227,332],[0,70,141])
        view(c,'04 Supported inverted print',[t],[340,-29,182],[128,128,14])
        view(c,'05 Same base',[b,f],[217,200,265],[0,69,112],{b:[0,4,31]})
        view(c,'06 Top plane',[b],[0,70.01,382],[0,70,141])
        view(c,'07 Bearing end',[t],[128,-122,110],[128,128,14])
        c.call('recall_named_view',dict(name='01 Upper shaft section'))
        path=folder/'K19-inspection.limo'
        d=json.loads(a.save(path))
        c.call('cad_new_project',{})
        replay(c,path)
        r['poses']=a.bodies()
        assert {b,f,t,*sections}=={v['id']for v in r['poses']if v['triangle_count']}
        r.update(model=ref(path),views=[v['name']for v in d['views']],features=len(d['document']['history']['features']))
        save(folder/'views.json',r)
    show(path,folder,[(0,'section'),(1,'cut'),(2,'lid'),(3,'inverted'),(4,'lift'),(5,'plan'),(6,'bearing')])
if __name__=='__main__':make()
