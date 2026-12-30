"""Native inspection of the two changed prints, bearings and their end restraint."""
from flush15 import *
sys.path.insert(0,str(K10.parent/'roller-k10-review'))
from cameras import capture

def main():
    folder=D/'detail'
    folder.mkdir()
    src=load(D/'roller/views.json')
    assert __debug__ and src['runtime']==runtime_receipt() and selected()==src['files']
    r=dict(runtime=src['runtime'],script=ref(Path(__file__)),prior=src['model'],ids={},files={})
    colors={'frame-coupon':(87,139,195),'cap':(51,198,165),'bearing1':(217,224,240),
            'bearing2':(217,224,240),'inner':(243,148,61)}
    with NativeCadClient(timeout_seconds=175)as c:
        a=Maker(c)
        c.call('cad_new_project',{})
        for k,rgb in colors.items():
            v=src['files'][k]
            read(v)
            r['files'][k]=v
            b=a.import_ref(k,ROOT/v['path'])
            r['ids'][k]=b
            kind='REFERENCE' if k.startswith('bearing') else 'PETG'
            a.call('set_body_appearance',dict(body_id=b,color=dict(zip('rgba',(*rgb,255))),material_name=kind,
                brand='K15',color_name=k,filament_type=kind,filament_id=None,density_g_cm3=None,diameter_mm=1.75))
        b,cap,i,o,s=r['ids'].values()
        allids=[b,cap,i,o,s]
        view(c,'01 Open',[*allids],[409,360,290],[0,74,112],{cap:[0,0,34]})
        view(c,'02 Continuous base',[b],[350,340,281],[0,74,85])
        view(c,'03 Cap print pose',[cap],[151,335,241],[0,104,142])
        view(c,'04 Bearing fit',allids,[0,391,126],[0,110,127])
        view(c,'05 Underneath',[cap],[-115,-117,21],[0,105,144])
        view(c,'06 Seated',allids,[370,326,258],[0,67,106])
        c.call('recall_named_view',dict(name='01 Open'))
        path=folder/'K15-holder.limo'
        d=json.loads(a.save(path))
        c.call('cad_new_project',{})
        replay(c,path)
        assert set(allids)=={v['id']for v in a.bodies()if v['triangle_count']}
        r.update(model=ref(path),views=[v['name']for v in d['views']],features=len(d['document']['history']['features']))
        save(folder/'views.json',r)
    capture(folder,[(0,'open'),(1,'base'),(2,'cover'),(3,'bearing'),(4,'under')])
if __name__=='__main__':main()
