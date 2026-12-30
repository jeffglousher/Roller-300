"""Inspection sections only. All named offsets in mm in the assembly axes."""
from assembly18 import *
def make():
    folder=D/'detail'
    folder.mkdir()
    src=load(D/'final/views.json')
    assert __debug__ and src['runtime']==runtime_receipt() and selected()==src['files']
    r=dict(runtime=src['runtime'],script=ref(Path(__file__)),prior=src['model'],files=src['files'])
    with NativeCadClient(timeout_seconds=180)as c:
        a=Maker(c)
        c.call('cad_new_project',{})
        def solid(k,rgb):
            v=src['files'][k]
            read(v)
            b=a.import_ref(k,ROOT/v['path'])
            a.call('set_body_appearance',dict(body_id=b,color=dict(zip('rgba',(*rgb,255))),material_name='PETG',
                brand='K18',color_name=k,filament_type='PETG',filament_id=None,density_g_cm3=None,diameter_mm=1.75))
            return b
        b=solid('cap',(42,190,155))
        f=solid('frame-coupon',(232,159,62))
        # Slice along the YZ plane through both screw axes and one guide.
        bodies=[]
        for k,obj in [('upper',b),('lower',f)]:
            sec=shifted(c,a,obj,[0,0,0])
            box=a.box('Section '+k,[30.7,79,109],[4.3,49,40])
            a.combine(sec,box,'intersect')
            col=(43,199,165)if k=='upper'else (240,172,70)
            a.call('set_body_appearance',dict(body_id=sec,color=dict(zip('rgba',(*col,255))),material_name='PETG',
                brand='K18',color_name=k,filament_type='PETG',filament_id=None,density_g_cm3=None,diameter_mm=1.75))
            bodies.append(sec)
        for i,(label,dy,dz) in enumerate([('Starting step',4,11.6),('Aligned',0,11.6),('Seated',0,0),('Remove',0,22)]):
            view(c,'0'+str(i+1)+' '+label,bodies,[190,104,135],[33,104,135],{bodies[0]:[0,dy,dz]})
        view(c,'05 Two lands',[f],[166,204,267],[0,65,102])
        view(c,'06 Channels',[b],[173,180,-50],[0,75,133])
        view(c,'07 Position',[b,f],[185,237,205],[0,69,111],{b:[0,4,29]})
        view(c,'08 Slot detail',bodies,[142,153,168],[33,104,135],{bodies[0]:[0,4,21]})
        view(c,'09 Guide end',[f],[10,194,232],[0,78,117])
        c.call('recall_named_view',dict(name='01 Starting step'))
        path=folder/'K18-registration.limo'
        d=json.loads(a.save(path))
        c.call('cad_new_project',{})
        replay(c,path)
        assert {b,f,*bodies}=={v['id']for v in a.bodies()if v['triangle_count']}
        r.update(model=ref(path),views=[v['name']for v in d['views']],features=len(d['document']['history']['features']))
        save(folder/'views.json',r)
    show(path,folder,[(0,'start'),(1,'aligned'),(2,'seated'),(4,'base'),(5,'slots'),(6,'lift'),(7,'section'),(8,'end')])
if __name__=='__main__':make()
