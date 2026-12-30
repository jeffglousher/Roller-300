from geometry import *
import itertools,time
def inspect(c,a,p):
    byid={v:n for n,v in a.parts.items()}
    take=set(byid)-{a.parts['hub Original']}
    group={i:n for n,L in a.groups.items() for i in L}
    occ={v['body_id']:v for v in occurrences(c,take)}
    assert set(occ)==take
    def mode(i,j):
        x,y=group[i],group[j]
        if x==y and (x in ('hub','checks') or x.startswith('loom ') or (x=='drive' and 'frame' not in (byid[i],byid[j]))):return
        if 'checks' in (x,y):
            if x=='checks':i,j,x,y=j,i,y,x
            n=byid[j]
            if x=='station':return
            if n.startswith('M4 access') and x=='M4':return
            if n.endswith('travel') or n=='Channel':
                if x in ('battery','sled','bank cable','loom PD'):return
            if n.startswith('Plug') and x in ('bank cable','loom PD'):return
            return 'access'
        if 'fixture' in (x,y):return 'fixture'
        return 'installed'
    tests=[];total={};limits={'installed':.05,'fixture':.05,'access':.05}
    focus={('frame',n) for n in ('A110B','Plug corridor','Plug release','Shoe travel','Channel','Sliding shoe','Ear travel','Cheek travel','Bands travel','left servo','right servo')}
    for i,j in itertools.combinations(sorted(take),2):
        m=mode(i,j)
        if not m:continue
        total[m]=total.get(m,0)+1
        d=gap(pair(p[i]),pair(p[j]))
        if d<limits[m] or (byid[i],byid[j]) in focus or (byid[j],byid[i]) in focus:
            tests.append((i,j,m))
    print('tests',len(tests),total,flush=True)
    begin=time.monotonic();overlap=[];rows={}
    for l,(i,j,m) in enumerate(sorted(tests,key=lambda t:t[2]!='access')):
        if not l%40:print(l,round(time.monotonic()-begin,1),byid[i],byid[j],flush=True)
        q=query(c,occ[i],occ[j])['pair']
        V=round(q['overlap_volume_mm3'],6)
        d=round(q['minimum_clearance_mm'],6)
        name=byid[i]+' / '+byid[j]
        rows[name]=[m,d,V]
        if V>.00001:
            print('clash',name,V,flush=True)
            overlap.append(name)
    print('done',len(overlap),flush=True)
    return dict(total=total,threshold_mm=limits,exact_count=len(tests),overlap=overlap,exact=rows)

