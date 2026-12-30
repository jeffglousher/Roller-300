"""Trace each bed instance back to its part STL independently of Bambu's round trip."""
from packed25 import *
from collections import Counter

def validate_counts(keys):
    counts = {k:v['count'] for k,v in PREV['inventory']['installed'].items()}
    assert len(keys)==16
    assert Counter(keys + PREV['plates']['flex']['order']) == Counter(counts) + Counter(tool=1)

def edge_radius(p,q):
    a,b=p[:2]
    u,v=q[0]-a,q[1]-b
    f=max(0,min(1,-(a*u+b*v)/(u*u+v*v))) if u or v else 0
    return math.hypot(a+f*u,b+f*v)

def trace(project,sliced):
    validate_counts([k for _,k,*_ in LAYOUT])
    s=print11.slicer
    helpers=s.create_project.__globals__
    get_meshes=s.verify_sliced_geometry.__globals__['placed_normal_meshes']
    checked=[]
    radial={}
    for (name,key,x,y,angle),mesh in zip(LAYOUT,get_meshes(project),strict=True):
        info=STOCK[key]
        source=info['stl']
        assert source==(old.PRE['bench_tool']['tool'] if key=='tool' else PREV['inventory']['installed'][key])['stl']
        read(source)
        R=helpers['MATRICES'][info['pose']]
        points=[tuple(sum(p[j]*R[3*j+i] for j in range(3))for i in range(3))
                for tri in helpers['read_stl'](ROOT/source['path'])for p in tri]
        cx,cy,z0=[(min(a)+max(a))/2 if i<2 else min(a)for i,a in enumerate(zip(*points))]
        co,si=math.cos(math.radians(angle)),math.sin(math.radians(angle))
        err=0
        for (a,b,c),q in zip(points,(p for t in mesh for p in t),strict=True):
            u,v=a-cx,b-cy
            err=max(err,abs(u*co-v*si+x-q[0]),abs(u*si+v*co+y-q[1]),abs(c-z0-q[2]))
        assert err<1e-4,(name,err,cx,cy,z0)
        checked.append(dict(name=name,part=key,source=source,pose=info['pose'],anchor_xy_deg=[x,y,angle],
                            source_error_mm=err,triangles=len(mesh)))
        if key in ('inner','donor-servo-adapter'):
            ring=key=='inner'
            local=[[(p[0]-x,p[1]-y)for p in tri]for tri in mesh]
            if ring:
                radius=min(edge_radius(t[i-1],t[i])for t in local for i in range(3))
            else:
                radius=max(math.hypot(*p)for t in local for p in t)
            radial[name]=(x,y,radius)
    gaps={}
    for side in ('L','R'):
        ax,ay,r=radial['inner-'+side]
        bx,by,d=radial['donor-servo-adapter-'+side]
        assert (ax,ay)==(bx,by) and r-d>3.6,(r,d)
        gaps[side]=dict(min_bore_radius_mm=r,max_adapter_radius_mm=d,projected_gap_mm=r-d)
    actual=s.verify_sliced_geometry(project,sliced)
    for part,m in zip(checked,actual['normal_parts'],strict=True):
        assert part['source_error_mm']+m['maximum_vertex_coordinate_difference_mm']<1e-4
        assert part['triangles']==m['triangles']
        part.update(m)
    return dict(parts=checked,nested=gaps)

if __name__=='__main__':
    f=D/'twin'
    report=trace(f/(NAME+'.3mf'),f/(NAME+'.gcode.3mf'))
    print(report['nested'],len(report['parts']))
