from package03 import *
def evaluate(c,a,p):
    byid={v:n for n,v in a.parts.items()}
    group={i:n for n,L in a.groups.items() for i in L}
    take={i for i,n in byid.items()if n!='hub Original'}
    occ={v['body_id']:v for v in occurrences(c,take)}
    def mode(i,j):
        x,y=group[i],group[j]
        if x=='checks' and y=='checks':return
        if 'checks' in (x,y):
            if x=='checks':i,j,x,y=j,i,y,x
            n=byid[j]
            if x=='station':return
            if n=='Board drop':
                if x in ('power','bank cable','boots','fixture','board screws') or x.startswith('loom '):return
            if n.startswith('K21 nut entry') and x=='M4':return
            if n.endswith('sweep') or n=='Channel':
                if x in ('battery','sled','bank cable','loom PD','shoe bolts'):return
            if n.startswith('Plug') and x in ('bank cable','loom PD'):return
            if n.startswith('Driver ') and (x.startswith('loom ') or x=='boots'):return
            return 'access'
        if x==y and (x=='hub' or x.startswith('loom ')):return
        base={'drive','sled','battery','tie','M4','shoe bolts','station','arm bolts','bank cable'}
        if x in base and y in base:return
        return 'installed'
    data={};total={};issues=[];tests=[]
    for i,j in itertools.combinations(sorted(take),2):
        m=mode(i,j)
        if not m:continue
        total[m]=total.get(m,0)+1
        u,v=byid[i],byid[j]
        if gap(pair(p[i]),pair(p[j]))<.05 or (u in ('frame','K21 cradle','Arm -1','Arm 1') and v in ('A110B','Plug corridor','Plug release','K21 shoe sweep','K21 raised sweep','K21 wing sweep','K21 strap sweep','C1 boot','K21 shoe','Channel')):
            tests.append((i,j,m))
    print('exact queries',len(tests),'of',total,flush=True)
    for idx,(i,j,m) in enumerate(sorted(tests,key=lambda r:r[2])):
        q=query(c,occ[i],occ[j])['pair']
        V=round(q['overlap_volume_mm3'],6)
        d=round(q['minimum_clearance_mm'],6)
        title=byid[i]+' / '+byid[j]
        data[title]=[m,d,V]
        if V>.00001:
            print('clash',title,V,flush=True)
            issues.append(title)
        if idx%100==0:print(idx,title,flush=True)
    return dict(total=total,exact_count=len(tests),exact=data,overlap=issues)

if __name__=='__main__':
    a=package(parts21());a.view('trial',a.parts.values(),[440,500,210],[0,0,115])
    with NativeCadClient(timeout_seconds=240)as c:
        p=accept(c,a.finish());a.validate(p)
        a.complete(c,False)
        p=pose(c);a.validate(p)
        for name in ('Arm 1','Arm -1'):
            print(name,mesh(c,a.parts[name])[0],flush=True)
        r=evaluate(c,a,p)
        save(OUT/'trial.json',dict(result=r,poses={n:pair(p[i])for n,i in a.parts.items()}))
