from fit import *
def views03(c,a):
    def ids(*keys):return {b for k in keys for b in a.groups[k]}
    def names(*keys):return {a.parts[k] for k in keys}
    p=a.parts
    skip=ids('fixture','checks')|names('hub Original')
    wheels={b for n,b in p.items()if any(n.startswith(q+' '+piece)for q in ('left','right')for piece in ('tread','rim','trim','wheel','key','nut'))}
    left={b for n,b in p.items()if n.startswith('left ') and b in wheels}
    docked=set(p.values())-skip
    robot=docked-ids('station')
    brain=robot-ids('drive','tie','sled','battery','shoe bolts','M4','bank cable','loom PD')
    cables=ids(*[n for n in a.groups if n.startswith('loom ')])|ids('boots','bank cable')
    mounts=ids('arms','hub screws','arm bolts','board screws','power')
    V=[]
    def add(name,shown,pos,at,offsets=None):
        V.append(name)
        view(c,name,sorted(shown),pos,at,offsets)
    add('01 Stack',docked-left,[420,488,214],[0,0,98])
    add('02 Installed',docked,[435,476,312],[0,0,112])
    add('03 Module',brain|ids('loom PD','bank cable'),[332,-290,-99],[85,0,130])
    add('04 Power',brain,[123,-35,-302],[88,0,120])
    add('05 Service',robot-wheels-ids('bank cable','loom PD','shoe bolts'),[-413,475,240],[-55,0,98],
        {i:[-170,0,0]for i in ids('battery','sled')})
    add('06 Drop',brain-cables,[307,331,-28],[82,5,110],
        {i:[0,0,-85 if p['G PCB']!=i else -47]for i in ids('board screws','power')if not next(n for n,b in p.items()if b==i).startswith('PCB nut')})
    add('07 Mount',mounts|ids('tie','battery','sled','bank cable','M4','shoe bolts')|names('hub Sole'),[298,375,157],[0,0,95])
    add('08 Lights',brain-cables|{i for n,i in p.items()if n.startswith('Light ')},[280,-226,-230],[81,0,113])
    add('09 Underside',robot-wheels,[174,-160,-530],[0,0,93])
    add('10 Card',ids('power','fixture','boots','board screws'),[124,185,-168],[74,8,100])
    add('11 Profile',robot-wheels,[14,-588,120],[0,0,111])
    add('12 Brackets',mounts|names('hub Sole'),[322,263,259],[68,0,103],
        {i:[0,0,32]for i in names('hub Sole')}|{i:[0,0,-35]for i in ids('power')})
    add('13 C1',robot-wheels-cables|names('Plug release'),[232,-312,-192],[0,0,87])
    c.call('recall_named_view',dict(name=V[0]))
    c.call('project_set_visibility',dict(hidden_body_ids=sorted(set(p.values())-(docked-left)),hidden_sketch_names=[s['name']for s in a.d['sketches']],hidden_datum_plane_ids=[]))
    return V
def check22(c,a,p):
    # Overlay the team's new STEP only after S03 is saved. Never include a duplicate in the saved model.
    f=load(K22/'review/views.json')['files']
    m=Tool(c);m.ids=set(p)
    base={'hub','arms','arm bolts','board screws','hub screws','power','boots','bank cable','fixture'}
    group={i:n for n,L in a.groups.items()for i in L}
    tests={};flags=[];parts={}
    for key in ('carrier','band-96','band-54'):
        parts[key]=f[key]
        read(f[key]);i=m.import_ref('check '+key,ROOT/f[key]['path'])
        envelope=pair(pose(c)[i]);obs={o['body_id']:o for o in occurrences(c,set(p)|{i})}
        for n,j in a.parts.items():
            if n=='hub Original' or not(group[j] in base or group[j].startswith('loom') or n.startswith(('Plug','Board drop','K21 arm key','Driver','Light'))):continue
            if gap(envelope,pair(p[j]))>=.05 and n not in ('Plug release','Board drop','Arm 1','Arm -1'):continue
            q=query(c,obs[i],obs[j])['pair']
            title=key+' / '+n
            d=round(q['minimum_clearance_mm'],6);v=round(q['overlap_volume_mm3'],6)
            tests[title]=[d,v]
            if v>.00001:flags.append(title)
    print('K22',len(tests),flags,flush=True)
    save(OUT/'k22.json',dict(model=ref(OUT/'S03.limo'),parts=parts,pairs=tests,overlap=flags))
def run():
    rows=parts21()
    before=load(BASE/'joint.json')
    read(before['model'])
    assert rows==before['inputs']
    a=package(rows)
    a.view('01 Stack',a.parts.values(),[420,488,214],[0,0,98])
    with NativeCadClient(timeout_seconds=260)as c:
        p=accept(c,a.finish());a.validate(p)
        data={}
        for name in ('Arm 1','Arm -1'):
            row,_=mesh(c,a.parts[name])
            assert list(row['mesh'].values())==[1,0,0]
            data[name]=row
        a.complete(c,True)
        p=pose(c);a.validate(p)
        V=views03(c,a)
        print('views ready',flush=True)
        result=evaluate(c,a,p)
        if result['overlap']:
            print('hold',result['overlap'],flush=True)
            save(OUT/'failed.json',result)
            raise RuntimeError('assembly contact')
        for n,label in [('Arm 1','Left'),('Arm -1','Right')]:
            _,r=find_base64(c.call('solid_export_step',dict(body_ids=[a.parts[n]])))
            assert r.count(b'MANIFOLD_SOLID_BREP(')==1
            t=OUT/(label+'.step');t.write_bytes(r)
            data[n]['file']=ref(t)
        doc=json.loads(Tool(c).save(OUT/'S03.limo'))
        assert V==[v['name']for v in doc['views']]
        for n,i in a.parts.items():
            if n in before['poses'] and n.startswith(('hub ','M3 hub ','Nut hub ','Head hub ')):
                shifted=[[x+8,y,z] for x,y,z in before['poses'][n]]
                assert all(math.dist(x,y)<.002 for x,y in zip(shifted,pair(p[i]))),n
        sources=check_sources()+[ref(BASE/file)for file in ('kit.py','compare.py','design.py','engine.py','geometry.py','joint.json','axis.json','balance.py')]+[ref(OUT/file)for file in ('package03.py','fit.py','make.py')]
        r=dict(model=ref(OUT/'S03.limo'),views=V,features=len(doc['document']['history']['features']),sources=sources,inputs=rows,
            parts=a.parts,groups=a.groups,poses={n:pair(p[i])for n,i in a.parts.items()},routes=a.routes,geometry=data,
            runtime=k['runtime'],release=False)
        save(OUT/'assembly.json',r)
        save(OUT/'clearance.json',dict(model=r['model'],source=ref(OUT/'assembly.json'),**result))
        print('saved',r['model'],flush=True)
        check22(c,a,p)
if __name__=='__main__':run()
