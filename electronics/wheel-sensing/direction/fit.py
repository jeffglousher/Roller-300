"""Private clearance gauges against S05, retaining all of the source poses."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'installed-s05'))
from display import A,full
from package05 import *
import hashlib,re
H=HERE/'hub-r11'
lib=Path.home()/'AppData/Local/Programs/KiCad/10.0/share/kicad/3dmodels'
names=('J5','J6','R18','R19','R35','R36')
def placements():
    data={}
    for v in (H/'Hub.kicad_pcb').read_text().split('\n\t(footprint ')[1:]:
        name=re.search(r'\(property "Reference" "([^"]+)"',v)[1]
        if name not in names+('R5','R8','R7','R9'):continue
        at=list(map(float,re.search(r'\n\t\t\(at (.*)\)',v)[1].split()))
        x,y,z=round(46.812+at[1]-67,4),round(at[0]-89.5-43,4),143.8
        if name not in names:
            lo,hi=A['poses']['hub '+name]
            assert math.dist([x,y],[(lo[k]+hi[k])/2 for k in (0,1)])<.002,(x,y,lo,hi)
            continue
        assert '(attr smd)' in v and '(layer "F.Cu")' in v
        fn=lib/re.search(r'\(model "\$\{KICAD10_3DMODEL_DIR\}/([^"]+)"',v)[1]
        data[name]=dict(xyz=[x,y,z],angle=(at+[0])[2]+90,mpn=re.search(r'\(property "MPN" "([^"]+)"',v)[1],
             file=fn.relative_to(lib).as_posix(),sha256=hashlib.sha256(fn.read_bytes()).hexdigest())
    assert len(data)==6
    return data


z=123+math.sqrt(97**2-65**2)
routes={
'L':[[55.312,38.5,154.8],[55.312,38.5,161],[61,39,166.2],[81,39,166.2],[86.8,40,166.2],[88.3,43.5,166.2],[88.3,54,166.2],[86,64,167],[79,74,162],[70,86,155],[65,95,153],[65,103.1,157.5]],
'R':[[55.312,-38.5,154.8],[55.312,-38.5,160],[53,-34,163],[50,-25,163],[43,-24,163],[35,-24,163],[30,-30,163],[30,-50,163],[40,-61,165],[55,-74,160],[65,-91,153],[65,-103.1,157.5]]}
def run():
    assert __debug__
    rows=placements()
    theta=math.radians(18.75)
    bx=65*math.cos(theta)+72*math.sin(theta)
    bz=123+72*math.cos(theta)-65*math.sin(theta)
    print('B',bx,bz,flush=True)
    a=package(inputs())
    a.group='optical'
    checks={}
    branches={}
    for side,s in [('L',1),('R',-1)]:
        items=routes[side]
        paths=list(map(math.dist,items,items[1:]))
        print(side,sum(paths))
        def block(label,corner,dims):
            origin=[corner[0],corner[1]if s==1 else -corner[1]-dims[1],corner[2]]
            checks[side+label]=a.solid(side+label,origin,dims,MINT)
        block(' head space',[58,92.1,157.5],[14,22,z+7-157.5])
        block(' bracket corridor',[58,47.3,179],[14,44.8,10])
        block(' B space',[bx-7,92.1,bz-37.5],[14,22,44.5])
        block(' bridge corridor',[70,83.1,171],[bx-63,9,8])
        block(' boot',[51.312,36.5,143.8],[8,4,11])
        block(' approach',[51.312,36.5,154.8],[8,4,19])
        branches[side]=[items[8],[80,81*s,146],[bx,94*s,129],[bx,103.1*s,bz-37.5]]
        bpts=branches[side]
        for j,(u,v) in enumerate(zip(bpts,bpts[1:])):
            t=math.dist(u,v)
            name=side+' B lead '+str(j+1)
            checks[name]=a.solid(name,u,[2.4,t],MINT,rotation([(k-h)/t for h,k in zip(u,v)]))
        for j,(x,y,t) in enumerate(zip(items,items[1:],paths)):
            label=side+' lead '+str(j+1)
            checks[label]=a.solid(label,x,[2.6 if j<8 else 2.4,t],MINT,rotation([(v-u)/t for u,v in zip(x,y)]))
    a.view('Recessed axial encoder placement',a.parts.values(),[-440,505,282],[0,0,99])
    with NativeCadClient(timeout_seconds=240)as c:
        ps=accept(c,a.finish());a.validate(ps)
        a.complete(c,True)
        ps=pose(c);a.validate(ps)
        for k,i in A['parts'].items():
            assert all(math.dist(x,y)<.002 for x,y in zip(A['poses'][k],pair(ps[a.parts[k]]))),k
        tool=Tool(c);tool.ids=set(ps)
        fitted={}
        for name,v in rows.items():
            j=tool.import_ref(name,lib/v['file'])
            h=math.radians(v['angle'])/2
            c.call('solid_move_copy',dict(body_ids=[j],translation=vec(v['xyz']),rotation=[0.,0.,math.sin(h),math.cos(h)],pivot=vec([0.,0.,0.]),copy=False))
            fitted[name]=j
        ps=pose(c)
        obs={v['body_id']:v for v in occurrences(c,set(ps))}
        hits={}
        for name,i in {**checks,**fitted}.items():
            bounds=pair(ps[i])
            tests={}
            for k,n in A['parts'].items():
                if n not in full or k in ('hub IO 1','hub IO -1'):continue
                j=a.parts[k]
                if gap(bounds,pair(ps[j]))>=3:continue
                q=query(c,obs[i],obs[j])['pair']
                tests[k]=[round(q['minimum_clearance_mm'],4),round(q['overlap_volume_mm3'],5)]
            for k,j in fitted.items():
                if i==j or (name.endswith('boot') and k==('J5' if name.startswith('L') else 'J6')):continue
                if gap(bounds,pair(ps[j]))>=3:continue
                q=query(c,obs[i],obs[j])['pair']
                tests[k]=[round(q['minimum_clearance_mm'],4),round(q['overlap_volume_mm3'],5)]
            hits[name]=dict(bounds=bounds,nearby=tests)
            print(name,[(k,v)for k,v in tests.items() if min(v[0],3)<1.2 or v[1]],flush=True)
    overlaps=[(k,n,v)for k,row in hits.items() for n,v in row['nearby'].items() if v[1]>0.00001]
    save(HERE/'mount.json',dict(script=ref(Path(__file__)),source=ref(D5/'assembly.json'),runtime=runtime_receipt(),
        optics=[[65,z],[bx,bz]],routes=routes,branches=branches,trunk_mm=2.6,tail_mm=2.4,placements=rows,overlaps=overlaps,pcb=ref(H/"Hub.kicad_pcb"),base_poses=len(A['parts']),checked_bodies=len(full)-2,checks=hits))
if __name__=='__main__':run()








