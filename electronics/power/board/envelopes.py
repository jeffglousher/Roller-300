"""Optional recreation of two review envelopes in an isolated native Limo process."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]/'design/modular-drive'))
from common import NativeCadClient,Maker,cylinder_z,find_base64
(here/'models').mkdir(exist_ok=True)

def save(name,group):
    for body,rgb in group:
        c.call('set_body_appearance',dict(body_id=body,color=dict(zip('rgba',(*rgb,255))),
               material_name='Envelope',brand='Roller',color_name=name,filament_type='Reference',
               filament_id=None,density_g_cm3=None,diameter_mm=1.75))
    _,raw=find_base64(a.call('solid_export_step',dict(body_ids=[b for b,rgb in group])))
    assert b'ISO-10303-21' in raw
    (here/'models'/(name+'.step')).write_bytes(raw)
    print(name,len(raw))

with NativeCadClient(timeout_seconds=60) as c:
    a=Maker(c)
    body=a.box('J4 envelope',[-2.7,-7.35,0],[5.4,9.6,12.8])
    a.combine_many(body,[a.box('socket '+str(i),[-1.65,y,3],[3.3,3.3,11])
                        for i,y in enumerate([-6.5,-2.3])],'cut')
    a.combine_many(body,[a.box('lip',[-1.7,-8.65,9.9],[3.4,1.4,1.3])],'join')
    save('J4',[(body,(236,231,213))]+[(a.box('pin '+str(i),[-.47,y-.47,-3.3],[.94,.94,13.3]),
                                          (185,185,186)) for i,y in enumerate([0,-5.5])])
    a.rectangle('XT outline',[(-2.6,-1.3),(-.9,-2.6),(7.6,-2.6),(7.6,2.6),(-.9,2.6),(-2.6,1.3)],'xy')
    a.call('solid_extrude',dict(sketch_name='XT outline',profile_indices=[0],operation='new_body',
        extent=dict(type='symmetric',distance=11.8),taper_angle_deg=0,flip=False,target_body_ids=[]))
    body=a.added()
    a.move(body,[0,0,5.9])
    a.combine_many(body,[cylinder_z(a,'socket X'+str(x),4.16,4,13,x,0) for x in (0,5)],'cut')
    save('J2',[(body,(235,157,13))]+[(cylinder_z(a,'post '+str(x),1.75,-3.4,10.8,x,0),
                                     (213,162,55)) for x in (0,5)])
