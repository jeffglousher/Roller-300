from design import *
import itertools, time
def screen(c,a,p,extra=()):
    byid={v:n for n,v in a.parts.items()}
    take=set(byid)-{a.parts['hub Original']}
    occ={v['body_id']:v for v in occurrences(c,take)}
    core=set(a.groups['hub'])
    drive=set(a.groups['drive'])-{a.parts['frame']}
    new=take-drive-core
    rows=[]
    close={}
    for i,j in itertools.combinations(sorted(take),2):
        if (i in core and j in core) or (i in drive and j in drive):continue
        lower=gap(pair(p[i]),pair(p[j]))
        if lower<.05:rows.append((i,j))
    print('screen',len(rows),'of',len(take),'bodies',flush=True)
    start=time.monotonic()
    # Native exact assembly test with bounding filter. Purposely exclude pre-existing internal pairs.
    issues=[]
    for ii,(i,j) in enumerate(rows):
        if ii%60==0:print(ii,round(time.monotonic()-start,1),flush=True)
        r=query(c,occ[i],occ[j])['pair']
        x=round(r['minimum_clearance_mm'],6)
        vol=round(r['overlap_volume_mm3'],6)
        close[byid[i]+' / '+byid[j]]=[x,vol]
        if vol>.00001:
            issues.append([byid[i],byid[j],vol])
            print('collision',issues[-1],flush=True)
    print('finish',len(rows),len(issues),round(time.monotonic()-start,1),flush=True)
    return dict(pairs=close,overlaps=issues)
if __name__=='__main__':
    a=design();a.view('Test',a.parts.values(),[500,400,300],[0,0,123])
    with NativeCadClient(timeout_seconds=230) as c:
        p=accept(c,a.finish());a.validate(p)
        a.complete(c,False);p=pose(c);a.validate(p)
        save(D/'trial.json',screen(c,a,p))
