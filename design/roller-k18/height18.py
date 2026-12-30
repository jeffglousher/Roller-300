"""Inspect the unsupported step using an inverted native copy on the bed plane."""
from joint18 import *
def run():
    folder=D/'height-only'
    src=load(folder/'build.json')
    source=src['parts']['roof-study']['step']
    assert src['runtime']==runtime_receipt() and not (folder/'views.json').exists()
    r=dict(files={'tall':source},groups=[],runtime=src['runtime'],script=ref(Path(__file__)),build=ref(folder/'build.json'))
    with NativeCadClient(timeout_seconds=160) as c:
        g=Proof(c,r,'Inverted candidate with XY plate at Z0','tall')
        a=g.a
        b=g.pick('tall')
        a.call('solid_move_copy',dict(body_ids=[b],copy=True,translation=dict(x=0,y=127.5,z=154),
            rotation=[1.,0.,0.,0.],pivot=dict(x=0,y=0,z=0)))
        t=a.added()
        g.positive('inverted',t)
        floor=a.box('Print bed',[-54,-12,-3],[108,143,3])
        g.positive('bed',floor)
        g.check('zero datum',t,floor)
        for label,x0,x1,y0,y1 in [('crown',-30,30,0,46.9),('motor',-23,23,101.5,115.5),('bridge',-13,13,59,85)]:
            band=a.box('Slice '+label,[x0,y0,-.1],[x1-x0,y1-y0,33])
            g.positive(label,band)
            g.check('region '+label,t,band,False,ctrl=True)
            row=g.d['native_boolean_ledger'][-1]['result_metrics']
            z=row['bbox_min'][2]
            print(label,z,flush=True)
            assert abs(z-(0 if label=='crown'else 6))<1e-4
        for label,k,rgb in [('plate',floor,(74,89,112)),('inverted',t,(46,205,163)),('crown',b,(46,205,163))]:
            a.call('set_body_appearance',dict(body_id=k,color=dict(zip('rgba',(*rgb,255))),material_name='Reference',
              brand='K18',color_name=label,filament_type='PETG',filament_id=None,density_g_cm3=None,diameter_mm=1.75))
        view(c,'01 Roof above bearings',[b],[173,215,286],[0,70,136])
        view(c,'02 Unsupported motor end',[t,floor],[236,85,39],[0,59,8])
        view(c,'03 End view',[t,floor],[236,59,8],[0,59,8])
        g.preserved()
        c.call('recall_named_view',dict(name='02 Unsupported motor end'))
        dest=folder/'Inverted-roof-study.limo'
        d=json.loads(a.save(dest))
        r.update(model=ref(dest),views=[v['name']for v in d['views']],features=len(d['document']['history']['features']))
        save(folder/'views.json',r)
    show(dest,folder,[(0,'closed'),(1,'float'),(2,'side')])
if __name__=='__main__':run()
