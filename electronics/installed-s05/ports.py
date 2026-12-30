"""Offline connector option screen in S05 coordinates. Uses KiCad library solids on R09 lands."""
from display import A,FILES,full
from package05 import *
import hashlib,re
H=D5.parent/'hub-r09'
lib=Path.home()/'AppData/Local/Programs/KiCad/10.0/share/kicad/3dmodels'
names=('J5','J6','R18','R19')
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
        assert '(attr smd dnp)' in v and '(layer "F.Cu")' in v
        fn=lib/re.search(r'\(model "\$\{KICAD10_3DMODEL_DIR\}/([^"]+)"',v)[1]
        data[name]=dict(xyz=[x,y,z],angle=(at+[0])[2]+90,mpn=re.search(r'\(property "MPN" "([^"]+)"',v)[1],
             file=fn.relative_to(lib).as_posix(),sha256=hashlib.sha256(fn.read_bytes()).hexdigest())
    assert len(data)==4
    return data

def run():
    assert __debug__
    rows=placements()
    a=package(inputs())
    a.group='samples'
    for n in ('J5','J6'):
        x,y,z=rows[n]['xyz']
        # Shift the prior nominal 8x4x11 IO envelope to the footprint centre and examine vertical access separately.
        a.solid(n+' boot',[x-4,y-2,z],[8,4,11],MINT)
        a.solid(n+' approach',[x-4,y-2,z+11],[8,4,19],MINT)
    a.view('Feedback study',a.parts.values(),[-440,505,282],[0,0,99])
    tests={}
    with NativeCadClient(timeout_seconds=200) as c:
        p=accept(c,a.finish());a.validate(p)
        m=Tool(c);m.ids=set(p)
        test={n:i for n,i in a.parts.items()if i in a.groups['samples']}
        for n,b in rows.items():
            j=m.import_ref(n,lib/b['file'])
            h=math.radians(b['angle'])/2
            c.call('solid_move_copy',dict(body_ids=[j],translation=vec(b['xyz']),rotation=[0.,0.,math.sin(h),math.cos(h)],pivot=vec([0.,0.,0.]),copy=False))
            test[n]=j
        p=pose(c)
        for n,j in a.parts.items():
            if n not in test:
                assert j==A['parts'][n] and all(math.dist(x,y)<.002 for x,y in zip(A['poses'][n],pair(p[j]))),n
        obs={v['body_id']:v for v in occurrences(c,set(p))}
        for n,i in test.items():
            bounds=pair(p[i])
            found={}
            for k,j in {**a.parts,**test}.items():
                if k in ('hub IO 1','hub IO -1') or j==i:continue
                if k in test:
                    if n[:2]==k[:2]:continue
                elif j not in full:continue
                if gap(bounds,pair(p[j]))>=2.6:continue
                q=query(c,obs[i],obs[j])['pair']
                found[k]=[round(q['minimum_clearance_mm'],5),round(q['overlap_volume_mm3'],5)]
            tests[n]=dict(bounds=bounds,exact_mm_mm3=found)
            print(n,[(k,v)for k,v in found.items()if v[1]>.00001 or v[0]<.6],flush=True)
    save(FILES/'port-fit.json',dict(placements=rows,tests=tests,inputs=[ref(Path(__file__)),ref(D5/'assembly.json'),ref(H/'Hub.kicad_pcb')],release=False))
if __name__=='__main__':run()
