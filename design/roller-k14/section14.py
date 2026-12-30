"""Cut the released STEP solids, including one half of each actual cap. Display only."""
from k14 import *
sys.path.insert(0,str(K10.parent/'roller-k10-review'))
from cameras import capture
def run():
    folder=D/'detail'
    folder.mkdir()
    src=load(D/'review/views.json')
    assert __debug__ and src['runtime']==runtime_receipt() and src['files']==selected()
    r=dict(model=None,runtime=src['runtime'],script=ref(Path(__file__)),prior=src['model'],ids={},files={})
    colors={'donor':(55,173,210),'cushion_contact':(225,78,115),'receiver':(249,179,60),'wheel-center':(63,139,217),'inner':(226,103,43),
            'keeper-in':(47,195,160),'keeper-out':(47,195,160),'frame-coupon':(84,105,131),
            'bearing1':(200,212,229),'bearing2':(200,212,229),'liner_contact':(158,103,193)}
    with NativeCadClient(timeout_seconds=200)as c:
        a=Maker(c)
        c.call('cad_new_project',{})
        for k,rgb in colors.items():
            v=src['files'][k]
            read(v)
            r['files'][k]=v
            b=a.import_ref(k,ROOT/v['path'])
            # View from +X, remove the nearer half. Keep the contact planes in the same section.
            a.combine(b,a.box('Cut '+k,[-44,43,51],[44,91,109]),'intersect')
            r['ids'][k]=b
            kind='REFERENCE' if k.startswith('bearing') else 'TPU' if k.endswith('_contact') else 'PETG'
            a.call('set_body_appearance',dict(body_id=b,color=dict(zip('rgba',(*rgb,255))),material_name=kind,
                brand='K14',color_name=k,filament_type=kind,filament_id=None,density_g_cm3=None,diameter_mm=1.75))
        ids=r['ids']
        allids=list(ids.values())
        def cam(n,p,t,hide=(),offsets=None):
            view(c,n,[i for k,i in ids.items() if k not in hide],p,t,
                  {ids[k]:v for k,v in (offsets or {}).items()})
        cam('01 Axial section',[265,89,109],[0,89,109])
        cam('02 Retention above axis',[148,103.65,146],[0,103.65,146])
        cam('03 Inboard cap seat',[62,83,149],[0,83,149])
        cam('04 Wheel end clearance',[62,124,149],[0,124,149])
        cam('05 Open lower trough',[166,176,184],[0,103.65,117],('keeper-in','keeper-out'))
        cam('06 Lift both caps',[183,164,191],[0,103.65,131],
            offsets={'keeper-in':[0,0,14],'keeper-out':[0,0,14]})
        cam('07 Upper stack only',[148,103.65,146],[0,103.65,146],('frame-coupon',))
        cam('08 Upper stack exposed',[145,103.65,147],[0,103.65,147],('keeper-in','keeper-out','frame-coupon'))
        c.call('recall_named_view',dict(name='02 Retention above axis'))
        dest=folder/'K14-bearing-section.limo'
        d=json.loads(a.save(dest))
        c.call('cad_new_project',{})
        replay(c,dest)
        assert set(allids)=={v['id'] for v in a.bodies()if v['triangle_count']}
        r.update(model=ref(dest),views=[v['name'] for v in d['views']],features=len(d['document']['history']['features']))
        save(folder/'views.json',r)
    read(src['model'])
    capture(folder,[(0,'section'),(1,'stack'),(2,'inboard'),(3,'wheel'),(4,'cradle'),(5,'caps'),(7,'exposed')])
if __name__=='__main__':run()
