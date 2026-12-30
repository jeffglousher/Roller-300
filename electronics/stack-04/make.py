"""Build the S04 package in an isolated Limo process and check the changed interfaces."""
from package04 import *
def views04(c,a):
    def ids(*keys):return {b for k in keys for b in a.groups[k]}
    def names(*keys):return {a.parts[k] for k in keys}
    p=a.parts
    skip=ids('fixture','checks')|names('hub Original')
    wheels={b for n,b in p.items()if any(n.startswith(q+' '+piece)for q in ('left','right')for piece in ('tread','rim','trim','wheel','key','nut'))}
    left={b for n,b in p.items()if n.startswith('left ') and b in wheels}
    docked=set(p.values())-skip
    robot=docked-ids('station')
    chassis=robot-wheels
    service=chassis-ids('bank cable','loom PD','straps')
    V=[]
    def add(name,shown,pos,at,offsets=None):
        V.append(name)
        view(c,name,sorted(shown),pos,at,offsets)
    add('01 Slot',chassis,[-440,505,282],[0,0,99])
    add('02 Remove',service,[-337,658,305],[-75,0,102],{p['A110B']:[-170,0,0]})
    add('03 Below',chassis,[-315,315,-440],[-20,0,80])
    add('04 Charger',docked-left,[-461,470,201],[-10,0,95])
    add('05 Frame',names('Slot frame'),[-305,-248,322],[-54,0,56])
    add('06 Bands',names('Slot frame','A110B','C1 boot')|ids('straps'),[-242,277,212],[-54,0,58])
    add('07 End',robot,[-623,0,95],[0,0,95])
    add('08 Profile',chassis,[0,-590,114],[0,0,111])
    add('09 Whole',docked,[-395,-466,317],[0,0,115])
    add('10 Removal volume',service-ids('battery')|names('Pack sweep'),[-480,530,238],[-74,0,89])
    add('11 Cable space',service|names('Plug release'),[219,-337,-203],[0,0,91])
    c.call('recall_named_view',dict(name=V[0]))
    c.call('project_set_visibility',dict(hidden_body_ids=sorted(set(p.values())-chassis),hidden_sketch_names=[s['name']for s in a.d['sketches']],hidden_datum_plane_ids=[]))
    return V

def verify(c,a,p):
    # Unchanged pairs are covered by the source-matched S03 analysis. Test the new solids,
    # adjacent hardware and all affected motions against the populated assembly.
    lookup={b:n for n,b in a.parts.items() if n!='hub Original'}
    group={i:n for n,L in a.groups.items() for i in L}
    occ={v['body_id']:v for v in occurrences(c,set(lookup))}
    results={};collisions=[];checked={}
    def check(u,j,kind,force=False):
        i=a.parts[u];v=lookup[j]
        if i==j or v+' / '+u in results:return
        checked[kind]=checked.get(kind,0)+1
        if not force and gap(pair(p[i]),pair(p[j]))>=.05:return
        q=query(c,occ[i],occ[j])['pair']
        d=round(q['minimum_clearance_mm'],6);vol=round(q['overlap_volume_mm3'],6)
        title=u+' / '+v
        results[title]=[kind,d,vol]
        if vol>.00001:
            collisions.append(title)
            print('interference',title,d,vol,flush=True)
    for u in ['Slot frame','Band -91','Band -49','A110B','Pack sweep','Plug release']+[n for n in a.parts if n.startswith(('Thread ','Grip '))]:
        print('Checking',u,flush=True)
        for j,v in lookup.items():
            g=group[j]
            if g=='fixture':continue
            if u=='Pack sweep' or u.startswith(('Thread ','Grip ')):
                if g in ('straps','checks','station','bank cable','loom PD') or (u=='Pack sweep' and g=='battery'):continue
                check(u,j,'service',v in ('frame','Slot frame','Arm -1','Arm 1','G PCB'))
            elif u=='Plug release':
                if g in ('bank cable','loom PD','checks','station'):continue
                check(u,j,'unplug',v in ('frame','Slot frame','RUN 2','Arm -1','Arm 1'))
            else:
                if g=='checks' and (v in ('Pack sweep','Plug release') or v.startswith(('Thread ','Grip '))):continue
                check(u,j,'access' if g=='checks' else 'installed',v in ('frame','C1 boot','Arm -1','Arm 1','A1903','G PCB') or v.startswith('Dock stop '))
    return dict(broad_phase=checked,exact=results,overlap=collisions)

def run():
    assert __debug__
    before=load(S3/'assembly.json');read(before['model'])
    for f in before['sources']:read(f)
    rows=inputs()
    assert rows['frame']==before['inputs']['frame']
    a=package(rows)
    a.view('01 Slot',a.parts.values(),[-440,505,282],[0,0,99])
    with NativeCadClient(timeout_seconds=250)as c:
        p=accept(c,a.finish());a.validate(p)
        info,_=mesh(c,a.parts['Slot frame'])
        assert list(info['mesh'].values())==[1,0,0]
        _,r=find_base64(c.call('solid_export_step',dict(body_ids=[a.parts['Slot frame']])))
        assert r.count(b'MANIFOLD_SOLID_BREP(')==1
        t=D4/'Slot-frame.step';t.write_bytes(r)
        info['file']=ref(t)
        a.complete(c,True)
        p=pose(c);a.validate(p)
        V=views04(c,a)
        newposes={n:pair(p[i])for n,i in a.parts.items()}
        common=set(before['poses']) & set(newposes)
        for n in common:
            assert all(math.dist(x,y)<.002 for x,y in zip(before['poses'][n],newposes[n])),n
        assert a.routes==before['routes']
        assert not any('shoe' in n.lower() or 'gate' in n.lower() for n in a.parts)
        doc=json.loads(Tool(c).save(D4/'S04.limo'))
        assert V==[v['name']for v in doc['views']]
        sources=[ref(S3/x) for x in ('assembly.json','clearance.json','package03.py')]+[ref(D4/x) for x in ('package04.py','make.py')]
        rec=dict(model=ref(D4/'S04.limo'),views=V,features=len(doc['document']['history']['features']),sources=sources,inputs=rows,
            parts=a.parts,groups=a.groups,poses=newposes,routes=a.routes,slot=info,identical_bounds=len(common),
            runtime=k['runtime'],release=False)
        save(D4/'assembly.json',rec)
        print('saved',rec['model'],flush=True)
        result=verify(c,a,p)
        save(D4/'clearance.json',dict(model=rec['model'],source=ref(D4/'assembly.json'),**result))
        print('Exact checks',len(result['exact']),'overlaps',result['overlap'],flush=True)
        assert not result['overlap']
if __name__=='__main__':run()
