"""Offline deposition moments for the bare pair. No device communication."""
from plate23 import *
import re

def moments(path,kind):
    j=load(path)['job']
    s=j['filaments'][0]
    with ZipFile(ROOT/j['files'][1]['path'])as z:
        data=z.read('Metadata/plate_1.gcode')
        assert sha(data)==j['gcode_sha256']
        config=json.loads(z.read(audit11.CONF))
    header,body=data.split(b'; CHANGE_LAYER\n',1)
    assert header.rfind(b'M83')>header.rfind(b'M82') and b'\nM82' not in body
    assert len(j['paths']['order'])==1 and j['paths']['order'][0]['center_mm']==[128,128]
    mass_per_mm=math.pi*(float(config['filament_diameter'][0])/2)**2*s['density_g_cm3']/1000
    x=y=h=None
    total=zh=inertia=0.
    debt=0.
    ignore=True
    pattern=re.compile(rb'\b([XYE])([-.0-9]+)')
    for line in body.splitlines():
        if line.startswith(b'; FEATURE: '):
            ignore=line[11:].strip()in (b'Custom',b'Brim')
        elif line.startswith(b'; Z_HEIGHT: '):
            h=float(line.split()[-1])-.1
        elif line.startswith((b'G1 ',b'G2 ',b'G3 ')):
            oldx,oldy=x,y
            p={k:float(v) for k,v in pattern.findall(line.split(b';')[0])}
            x,y=p.get(b'X',x),p.get(b'Y',y)
            d=p.get(b'E',0.)
            actual=max(0.,d-debt)
            debt=max(0.,debt-d)
            if not actual or ignore:continue
            assert line.startswith(b'G1 ') and None not in (x,y,h,oldx,oldy)
            m=actual*mass_per_mm
            total+=m
            if kind=='frame':zh+=m*(82+h)
            elif kind=='lid':zh+=m*(154-h)
            else:
                # Centered XZ footprint. Integrate radius squared along a deposited segment.
                inertia+=m*sum((a*a+a*b+b*b)/3 for a,b in [(oldx-128,x-128),(oldy-128,y-128)])
    assert abs(total-s['object_g'])<.005,(kind,total,s['object_g'])
    return dict(source=ref(path),mass_g=round(total,5),z_mm=round(zh/total,4)if zh else None,
                I_kg_m2=round(inertia*1e-9,9)if inertia else None)

def derive():
    m={'frame':moments(K21/'chassis/verified.json','frame')}
    for k in ('lid','wheel','rim-ring','tire'):
        m[k]=moments(D/k/'verified.json',k)
    for k,b in [('frame',31),('lid',32)]:
        assert K['poses'][str(b)]['bbox_min'][2]==(82 if k=='frame'else 123)
        assert K['poses'][str(b)]['bbox_max'][2]==(133.1999969482422 if k=='frame'else 154)
    assert all(load(ROOT/m[k]['source']['path'])['job']['paths']['order'][0]['pose']==v for k,v in [('frame','diagonal'),('lid','assembly Z up'),('wheel','outboard down'),('rim-ring','inboard down'),('tire','inboard down')])
    moment=sum(n*m[k]['mass_g']*(123-m[k]['z_mm'])for k,n in [('frame',1),('lid',2)])
    gz=9.80665e-6
    samples=[]
    for z in (100,110,120,123,130):
        t=(moment+2*60*(123-z))*gz
        samples.append(dict(servo_z_mm=z,peak_gravity_Nm=t,gravity_at_15deg_Nm=t*math.sin(math.radians(15))))
    I=sum(p['I_kg_m2']or 0 for p in m.values())
    return dict(script=ref(Path(__file__)),parts=m,axis_z_mm=123,frame_lids_gmm=moment,servo_cases=samples,
                wheel_pair_I_kg_m2=2*I,torque_Nm_for_pair_0_to_5rpm_in_1s=2*I*5*math.tau/60,
                speed_m_s={str(rpm):.246*math.pi*rpm/60 for rpm in (3,5,10,49,61)},
                note='Ideal deposition only. Body omits fasteners, bearings, wiring, fixture, controller and cable loads. Wheel inertia omits hardware and drive train. No assumed servo response, traction or brake.')
if __name__=='__main__':
    assert __debug__
    f=D/'moment.json'
    result=derive()
    if sys.argv[1:]==['--record']:
        assert not f.exists()
        save(f,result)
    assert result==load(f)
    print(result['frame_lids_gmm'],result['servo_cases'],result['wheel_pair_I_kg_m2'])
