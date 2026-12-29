"""Bound helical flank motion using triangles from the issued native STL exports."""
from parts4 import *
import struct

def band(raw,inside,bins=480):
    # For a screw motion of t turns, y advances p*t and theta advances 2*pi*t.
    # Thus u = y - p*theta/(2*pi) modulo p is invariant for every material point.
    # Bound a WHOLE triangle at once, not samples along its edges.
    limit=[math.inf if inside else 0.0]*bins
    total=0
    for tri in struct.iter_unpack('<12fH',raw[84:]):
        pt=[(x,123-z,y) for x,y,z in (tri[3:6],tri[6:9],tri[9:12])]
        top=max(t[2]for t in pt)
        if top<130.29:continue
        # Planar termination faces are bounded by the rim of the threaded wall.
        if min(t[2]for t in pt)==top and any(abs(top-y)<.0001 for y in (130.3,144.7,145.1)):continue
        x,z,_=pt[0]
        r=math.hypot(x,z)
        low=min((x*i+z*j)/r for i,j,_ in pt)
        if inside and low>6.5:continue
        hi=max(math.hypot(i,j) for i,j,_ in pt)
        assert low>4.9 and hi<6.26,(low,hi,pt)
        total+=1
        # Bisect long flank edges to tighten otherwise inconclusive bounds.
        pending=[pt]
        while pending:
            pt=pending.pop()
            x,z,_=pt[0]
            low=min((x*i+z*j)/math.hypot(x,z) for i,j,_ in pt)
            hi=max(math.hypot(i,j) for i,j,_ in pt)
            if hi-low>.135:
                _,n=max((abs(math.hypot(*pt[j][:2])-math.hypot(*pt[j-1][:2])),j)for j in range(3))
                i,j,k=pt[n],pt[n-1],pt[n-2]
                mid=tuple((a+b)*.5 for a,b in zip(i,j))
                pending.extend(((i,k,mid),(j,k,mid)))
                continue
            # Relative angles avoid branch cuts. Bound linear interpolation error
            # using the Hessian norm of atan2 <= 1/low**2 on the projected triangle.
            v=[y-P/math.tau*(math.atan2(z,x)+math.atan2(x*j-z*i,x*i+z*j)) for i,j,y in pt]
            diam2=max((i-m)**2+(j-n)**2 for i,j,_ in pt for m,n,_ in pt)
            pad=P/math.tau*diam2/(2*low**2)+1e-6
            for i in range(math.floor((min(v)-pad)*bins/P),math.floor((max(v)+pad)*bins/P)+1):
                h=i%bins
                limit[h]=min(low,limit[h]) if inside else max(hi,limit[h])
    assert total>100000 and all(4.9<t<6.26 for t in limit)
    return limit,total

def study():
    refs={k:parts()[k]['stl']for k in ('receiver','nut')}
    shaft,a=band(read(refs['receiver']),False)
    bore,b=band(read(refs['nut']),True)
    diff=[u-v for u,v in zip(bore,shaft)]
    assert len(diff)==480 and min(diff)>.01, (min(diff),diff.index(min(diff)))
    return dict(files=refs,script=ref(Path(__file__).resolve()),pitch=P,bins=len(diff),
                stud_facets=a,nut_facets=b,lower_radial_bound_mm=min(diff),
                scope='Thread side mesh only, axial withdrawal from nominal phase. Excludes print error, rounding, flex and preload.',
                withdrawal_turns=(144.7-130.3)/P)

if __name__=='__main__':
    assert __debug__
    r=study()
    print(r)
    if sys.argv[1:]==['--write']:
        assert not (D/'flanks.json').exists()
        save(D/'flanks.json',r)
    else:assert load(D/'flanks.json')==r
