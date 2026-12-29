"""K4 receiver with an integral printed tie. Retain the K3 servo socket slopes."""
from base4 import *
def make(a,export,r):
    r['inputs'] += [ref(OUT/'socket_e.py'),ref(OUT/'square.py')]
    for free,k in [(True,'liner'),(False,'liner_contact')]:
        b=square(a,k+' well',9,3.55 if free else 3.5,78.5,86.1)
        a.combine(b,square(a,k+' plug',9,.90 if free else 1,78.3,86.5),'cut')
        for sign in (-1,1):
            for i in (0,1):
                x=9.4 if sign==1 else -10.5
                a.combine(b,a.box(k+' relief '+str((sign,i)),[x,78.3,120],[1.1,8,6],math.pi/4+i*math.pi/2),'cut')
        export(k,b,'inboard down' if free else None)
    body=a.ring('K4 receiver',41,0,56.3,89)
    well=a.rounded_square('Insert well',3.5,56.1,64.85)
    # Each XY trapezoid is symmetric across X and extruded in Z, then rotated about Y.
    name='Input slopes'
    points=[(-9.63,64.7),(9.63,64.7),(7.45,66.55),(7.45,67.5),(-7.45,67.5),(-7.45,66.55)]
    a.call('sketch_begin',dict(name=name,plane=dict(type='origin_plane',plane='xy')))
    a.call('sketch_set_grid_snap',dict(enabled=False))
    for i,point in enumerate(points):
        other=points[(i+1)%len(points)]
        a.call('sketch_add_line_locked',{'from':dict(zip('xy',point)),'to_hint':dict(zip('xy',other))})
    a.call('sketch_finish',{})
    sk=json.loads(a.call('cad_project_model',{})['value'])['sketches'][-1]
    assert [(e['position']['x'],e['position']['y'])for _,e in sk['snapshot']['entities']if e['type']=='point']in (points,points+points[:1])
    a.call('solid_extrude',dict(sketch_name=name,profile_indices=[0],operation='new_body',
           extent=dict(type='symmetric',distance=32),taper_angle_deg=0,flip=False,target_body_ids=[]))
    ramp=a.placed(a.added(),[0,0,123])
    a.move(ramp,[0,0,0],math.pi/4)
    a.combine(ramp,a.pattern(ramp,math.pi/2),'intersect')
    a.combine(ramp,a.rounded_square('Corners',3.5,64.6,67.6),'intersect')
    a.combine(ramp,turn(a,'Blend',[(0,64.61),(12.6,64.61),(9.98,67.4),(9.82,67.56),(0,67.56)]),'intersect')
    a.combine(well,ramp)
    roof=turn(a,'Taper',[(0,67.4),(9.98,67.4),(5.1,70.2),(1,74.3),(0,74.3)])
    a.combine(roof,a.box('Roof corners',[-7.45,67.3,115.55],[14.9,3,14.9],math.pi/4),'intersect')
    a.combine(well,roof)
    a.combine(body,well,'cut')

    a.combine(body,square(a,'Wheel interface',9,3.5,76.95,87.1),'cut')
    a.bore(body,'Journal',35.4,87,89.1)
    # A flared foot lands in the 1.05 mm end gap. Neck clears the 12.6 mm passage.
    foot=turn(a,'Integral stem',[(0,76.6),(6.9,76.6),(6.9,76.95),(5.8,78.05),
         (5.8,126.9),(5,127.7),(5,128.35),(0,128.35)])
    a.combine(body,foot)
    male=thread(a,a.ring('Coarse stud',12,0,127.9,144.7))
    a.combine(body,male)
    export('receiver',body,'inboard down')
if __name__=='__main__':build(make)
