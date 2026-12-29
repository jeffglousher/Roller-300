"""Bound the plan-view clearance for a prescribed flex path. No force or life inference."""
from base5 import *
from clip5 import outline

def bend(p,k):
    # Constant-curvature arc above 15 degrees, fixed arc length along the mid-line.
    x,z=p
    a=math.radians(15)
    t=math.atan2(z,x)-a
    if t<=0:return p
    b=a+k*t
    r=math.hypot(x,z)
    return tuple(16.8*f(a)+(r-16.8)*f(b)+16.8/k*(f(b)-f(a))
                 for f in (math.cos,math.sin))

def radius(p,q):
    x,z=p
    u,v=q[0]-x,q[1]-z
    t=max(0,min(1,-(x*u+z*v)/(u*u+v*v)))
    return math.hypot(x+t*u,z+t*v)

def path():
    shape=outline()
    assert load(D/'clip/build.json')['outline_xz']==[list(p)for p in shape]
    # 7 through 34 trace the external limb. Beyond these points the straight blade
    # stays in its port or moves away from the nut, with X>15 at the broad end.
    arm=shape[7:35]
    assert min(x for x,z in shape[2:8])>15 and shape[34][0]>15
    # Bound node displacement between k samples by differentiating the mid-line
    # tangent integral plus the rigid section offset. Linear edge interpolation
    # cannot exceed the largest endpoint bound.
    a=math.radians(15)
    delta=max(16.8*t*t/2+abs(math.hypot(x,z)-16.8)*t for x,z in arm
              for t in [max(0,math.atan2(z,x)-a)])
    samples=160
    opened=.92
    error=delta*(1-opened)/(2*samples)
    gap=100
    for i in range(samples+1):
        k=1-(1-opened)*i/samples
        points=[bend(p,k) for p in arm]
        gap=min(gap,min(radius(p,q)for p,q in zip(points,points[1:]))-15)
        assert min(x for x,z in points)-error>-17 and max(x for x,z in points)+error<21
        assert max(z for x,z in points)+error<21.9 and min(z for x,z in points)-error>2.35
    # Take the full arc to its open shape first. Over the whole 40 mm stroke
    # the minimum radial distance of each point at x<0 is its height z.
    # At x>=0 the distance is nondecreasing. Include both ends of crossing edges.
    slide=min([z-15 for p,q in zip(points,points[1:]) if min(p[0],q[0])<=0
               for x,z in (p,q)]+[radius(p,q)-15 for p,q in zip(points,points[1:])])
    assert gap-error>.1 and slide>.1 and min(x for x,z in shape)+40>15
    assert max(x for x,z in shape)+40<62
    assert shape[20]==(-7.6,13.7)
    return dict(clip=parts5()['key']['step'],nut=parts5()['nut']['step'],script=ref(Path(__file__).resolve()),
                model='Prescribed polygon bend, translate, relax. Reverse to insert. No PETG constitutive model.',
                stroke_mm=40,k_open=opened,midline_radius=16.8,lip_rise_mm=points[13][1]-13.7,
                rigid_crown_obstruction_mm=round(15-13.7,3),interval_padding_mm=error,
                lower_opening_gap_mm=gap-error,lower_slide_gap_mm=slide)

if __name__=='__main__':
    assert __debug__
    r=path()
    print(r)
    if sys.argv[1:]==['--write']:
        assert not (D/'spring.json').exists()
        save(D/'spring.json',r)
    else:assert load(D/'spring.json')==r
