"""Private clearance gauges against S05, retaining all of the source poses."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'installed-s05'))
from display import A,full
from package05 import *
z=123+math.sqrt(97**2-65**2)
routes={
'L':[[55.812,38.5,154.8],[55.812,38.5,161],[61,39,166.2],[81,39,166.2],[86.8,40,166.2],[88.3,43.5,166.2],[88.3,54,166.2],[86,64,167],[79,74,162],[70,86,155],[65,95,153],[65,103.1,157.5]],
'R':[[55.812,-38.5,154.8],[55.812,-38.5,160],[53,-34,163],[50,-25,163],[43,-24,163],[35,-24,163],[30,-30,163],[30,-50,163],[40,-61,165],[55,-74,160],[65,-91,153],[65,-103.1,157.5]]}
def run():
    assert __debug__
    a=package(inputs())
    a.group='optical'
    checks={}
    for side,s in [('L',1),('R',-1)]:
        items=routes[side]
        paths=list(map(math.dist,items,items[1:]))
        print(side,sum(paths))
        def block(label,corner,dims):
            origin=[corner[0],corner[1]if s==1 else -corner[1]-dims[1],corner[2]]
            checks[side+label]=a.solid(side+label,origin,dims,MINT)
        block(' head space',[58,92.1,157.5],[14,22,z+7-157.5])
        block(' bracket corridor',[58,47.3,179],[14,44.8,10])
        for j,(x,y,t) in enumerate(zip(items,items[1:],paths)):
            label=side+' lead '+str(j+1)
            checks[label]=a.solid(label,x,[2.4,t],MINT,rotation([(v-u)/t for u,v in zip(x,y)]))
    a.view('Recessed axial encoder placement',a.parts.values(),[-440,505,282],[0,0,99])
    with NativeCadClient(timeout_seconds=240)as c:
        ps=accept(c,a.finish());a.validate(ps)
        a.complete(c,True)
        ps=pose(c);a.validate(ps)
        for k,i in A['parts'].items():
            assert all(math.dist(x,y)<.002 for x,y in zip(A['poses'][k],pair(ps[a.parts[k]]))),k
        obs={v['body_id']:v for v in occurrences(c,set(ps))}
        hits={}
        for name,i in checks.items():
            bounds=pair(ps[i])
            tests={}
            for k,n in A['parts'].items():
                if n not in full or k in ('hub IO 1','hub IO -1'):continue
                j=a.parts[k]
                if gap(bounds,pair(ps[j]))>=3:continue
                q=query(c,obs[i],obs[j])['pair']
                tests[k]=[round(q['minimum_clearance_mm'],4),round(q['overlap_volume_mm3'],5)]
            hits[name]=dict(bounds=bounds,nearby=tests)
            print(name,[(k,v)for k,v in tests.items() if min(v[0],3)<1.2 or v[1]],flush=True)
    assert all(v[1]==0 and (k.endswith("corridor") or v[0]>=1)for k,row in hits.items() for v in row['nearby'].values()),hits
    save(HERE/'mount.json',dict(script=ref(Path(__file__)),source=ref(D5/'assembly.json'),runtime=runtime_receipt(),
        z=z,routes=routes,diameter=2.4,base_poses=len(A['parts']),checked_bodies=len(full)-2,checks=hits))
if __name__=='__main__':run()






