"""A reversible fit experiment for the adjustable R09 datum. Never edit S02 or K21."""
from compare import *
from engine import rotation
def check():
    q=load(D/'joint.json')
    read(q['model'])
    rows=parts21()
    assert rows==q['inputs']
    a=design21(rows)
    # Preserve the nominal bores. Extend each land 8 mm and cut a second pair.
    for sign in (-1,1):
        b=a.parts['Arm '+str(sign)]
        a.feature(b,[102,32 if sign==1 else -44,107.2],[10,12,8])
        for x in (53.812,103.812):
            a.feature(b,[x,38*sign,106],[3.5,11],'cut')
    moved=a.groups['hub']+a.groups['hub screws']
    a.move(moved,[8,0,0])
    for i in a.groups['hub']:
        for v in a.expect[i]:v[0]+=8
    a.group='extension'
    for key,col,d in [('PI',AMBER,3.8),('FC',MINT,3.5)]:
        a.solid(key+' feed',a.routes[key]['waypoints_mm'][-1],[d,8],col,AX)
    # Replace each exposed end leg with a diagonal from the previous clip to the port.
    retired=set()
    for key in ('PWM1','PWM2','RUN'):
        v=a.routes[key]['waypoints_mm']
        retired.add(a.parts[key+' '+str(len(v)-1)])
        lo,hi=v[-2],v[-1].copy()
        hi[0]+=8
        L=math.dist(lo,hi)
        a.solid(key+' turn',lo,[2.6,L],PWR,rotation([(z-y)/L for y,z in zip(lo,hi)]))
    # The new outer leg geometry is screened with its original connector, hardware and cable.
    a.view('Shift evaluation',a.parts.values(),[358,520,302],[0,0,105])
    with NativeCadClient(timeout_seconds=250)as c:
        p=accept(c,a.finish());a.validate(p)
        supports={}
        for s in (-1,1):
            n='Arm '+str(s)
            supports[n]=mesh(c,a.parts[n])[0]
            assert list(supports[n]['mesh'].values())==[1,0,0]
        a.complete(c,True);p=pose(c);a.validate(p)
        names={v:n for n,v in a.parts.items()}
        group={i:n for n,L in a.groups.items()for i in L}
        take={i for i,n in names.items() if i not in retired and n!='hub Original' and (group[i]!='checks' or n.startswith(('K21 ','Plug ','Channel')))}
        obs={o['body_id']:o for o in occurrences(c,take)}
        out={};clash=[];total=0
        for i,j in itertools.combinations(sorted(take),2):
            x,y=group[i],group[j]
            if x==y and (x in ('hub','hub screws') or x.startswith('loom ')):continue
            if {x,y}=={'extension','loom '+names[i].split(' ')[0]} or {x,y}=={'extension','loom '+names[j].split(' ')[0]}:continue
            if not {x,y}.intersection(('hub','hub screws','arms','extension','loom PWM1','loom PWM2','loom RUN')):continue
            total+=1
            if gap(pair(p[i]),pair(p[j]))>.05:continue
            q1=query(c,obs[i],obs[j])['pair']
            d=round(q1['minimum_clearance_mm'],6);v=round(q1['overlap_volume_mm3'],6)
            title=names[i]+' / '+names[j]
            out[title]=[d,v]
            if v>.00001:
                print('clash',title,v,flush=True);clash.append(title)
        save(D/'trim-fit.json',dict(model=q['model'],source=ref(D/'trim.py'),support=supports,new_station_mm=8,
            screened=total,exact_count=len(out),exact=out,overlap=clash,
            thermal=pair(p[a.parts['hub Thermal lens']]),floor=pair(p[a.parts['hub Floor lens']])))
        print('trim',total,len(out),clash,flush=True)
if __name__=='__main__':check()



