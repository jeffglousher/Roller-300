"""Bound helical flank motion using triangles from the issued native STL exports."""
from base10 import *
import struct

def band(raw,inside,bins=1440):
    # For a screw motion of t turns, y advances p*t and theta advances 2*pi*t.
    # Thus u = y - p*theta/(2*pi) modulo p is invariant for every material point.
    # Bound a WHOLE triangle at once, not samples along its edges.
    limit=[math.inf if inside else 0.0]*bins
    skipped=math.inf
    total=0
    for tri in struct.iter_unpack('<12fH',raw[84:]):
        pt=[(x,123-z,y) for x,y,z in (tri[3:6],tri[6:9],tri[9:12])]
        top=max(t[2]for t in pt)
        if top<130.84:continue
        # Planar termination faces are bounded by the rim of the threaded wall.
        if min(t[2]for t in pt)==top and any(abs(top-y)<.0001 for y in (130.85,140.1,147.9,140.3)):continue
        # Smooth pilot incl. the cross hole is entirely inside radius 10.5.
        if not inside and min(t[2]for t in pt)>=140.099:
            assert max(math.hypot(i,j) for i,j,_ in pt)<10.501
            continue
        # Undo the nut clocking before the free helical withdrawal.
        x,z,_=pt[0]
        r=math.hypot(x,z)
        low=min((x*i+z*j)/r for i,j,_ in pt)
        # Include port roof triangles, which extend out to the OD. For any
        # point on a triangle, radius >= the minimum projection of its
        # vertices on one unit vector. Record a global bound on this set.
        if inside and (low>12.30 or (low>12.22 and any(math.hypot(i,j)>12.41 for i,j,_ in pt))):
            skipped=min(skipped,low)
            continue
        hi=max(math.hypot(i,j) for i,j,_ in pt)
        assert low>10.35 and hi<12.41,(low,hi,pt)
        total+=1
        # Bisect long flank edges to tighten otherwise inconclusive bounds.
        pending=[pt]
        while pending:
            assert len(pending)<64
            pt=pending.pop()
            x,z,_=pt[0]
            low=min((x*i+z*j)/math.hypot(x,z) for i,j,_ in pt)
            hi=max(math.hypot(i,j) for i,j,_ in pt)
            if hi-low>.038 or max(math.dist(pt[j][:2],pt[j-1][:2])for j in range(3))>.55:
                _,n=max((math.dist(pt[j][:2],pt[j-1][:2]),j)for j in range(3))
                i,j,k=pt[n],pt[n-1],pt[n-2]
                mid=tuple((a+b)*.5 for a,b in zip(i,j))
                pending.extend(((i,k,mid),(j,k,mid)))
                continue
            # Relative angles avoid branch cuts. Bound linear interpolation error
            # using the Hessian norm of atan2 <= 1/low**2 on the projected triangle.
            v=[y+(P*PHASE/360 if inside else 0)-P/math.tau*(math.atan2(z,x)+math.atan2(x*j-z*i,x*i+z*j)) for i,j,y in pt]
            diam2=max((i-m)**2+(j-n)**2 for i,j,_ in pt for m,n,_ in pt)
            pad=P/math.tau*diam2/(2*low**2)+1e-6
            for i in range(math.floor((min(v)-pad)*bins/P),math.floor((max(v)+pad)*bins/P)+1):
                h=i%bins
                limit[h]=min(low,limit[h]) if inside else max(hi,limit[h])
    print(inside,total,skipped,min(limit),max(limit),flush=True)
    assert total>70000 and all(10.49<t<12.41 for t in limit)
    return limit,total,skipped


def study():
    refs={k:parts10()[k]['stl']for k in ('receiver','nut')}
    shaft,a,_=band(read(refs['receiver']),False)
    bore,b,low=band(read(refs['nut']),True)
    assert low-max(shaft)>.21 and low<12.3
    bore=[min(v,low)for v in bore]
    diff=[u-max(10.501,v) for u,v in zip(bore,shaft)]
    # Also screen the take-up arc from free phase to the matched cross pin position.
    # Nut coordinate u decreases by P*theta/tau as it rotates through positive theta.
    sweep=[min(bore[(i-j)%len(bore)]-max(10.501,v) for i,v in enumerate(shaft))
           for j in range(1,math.ceil(-PHASE*len(bore)/360)+1)]
    assert len(diff)==1440 and min(diff)>.01, (min(diff),diff.index(min(diff)))
    # +30 degrees relative to the installed position is +16 past the free phase.
    plus=[min(bore[(i+j)%len(bore)]-max(10.501,v) for i,v in enumerate(shaft))
          for j in range(1,math.ceil((30+PHASE)*len(bore)/360)+1)]
    return dict(outer_triangle_lower=low,shaft_max=max(shaft),plus30_bound=min(plus),files=refs,script=ref(Path(__file__).resolve()),pitch=P,bins=len(diff),
                stud_facets=a,nut_facets=b,lower_radial_bound_mm=min(diff),
                scope='Thread side mesh only, axial withdrawal from nominal phase. Excludes print error, rounding, flex and preload.',
                withdrawal_turns=(147.9-130.85)/P,clocking_bound_mm=min(sweep),clocking_deg=PHASE)

if __name__=='__main__':
    assert __debug__
    r=study()
    print(r)
    if sys.argv[1:]==['--write']:
        assert not (D/'flanks.json').exists()
        save(D/'flanks.json',r)
    else:assert load(D/'flanks.json')==r
