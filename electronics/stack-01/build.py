"""Replay S01 with the installed native engine in an isolated process."""
from inspect_fit import *
from common import view
def views(c,a):
    def ids(*keys):return {b for k in keys for b in a.groups[k]}
    def names(*keys):return {a.parts[k] for k in keys}
    p=a.parts
    skip=ids('fixture','checks')|names('hub Original')
    wheels={b for n,b in p.items()if any(n.startswith(q+' '+piece)for q in ('left','right')for piece in ('tread','rim','trim','wheel','key','nut'))}
    left={b for n,b in p.items()if n.startswith('left ') and b in wheels}
    docked=set(p.values())-skip
    robot=docked-ids('station')
    case=names('hub Cover','hub Back','hub Face')
    plain=robot-wheels-ids('drive')|names('frame','left servo','right servo')
    # The first named view is seeded before loading. Replace it once both large imports are present.
    V=[]
    def add(name,shown,pos,at,offsets=None):
        V.append(name)
        view(c,name,sorted(shown),pos,at,offsets)
    add('01 Stack',docked-left,[358,520,302],[0,0,105])
    add('02 Installed',docked,[435,476,312],[0,0,112])
    add('03 Battery',docked-wheels,[0,580,122],[0,0,102])
    add('04 Electrical',plain-case-names('frame','left servo','right servo'),[370,465,390],[12,0,108])
    add('05 Service',robot-wheels-ids('bank cable','loom PD'),[-413,475,240],[-55,0,98],
        {i:[-170,0,0]for i in ids('battery','sled')})
    add('06 Passage',ids('tie','M4')|names('frame','left servo','right servo','Channel','Plug release'),[-385,177,-85],[0,0,77])
    add('07 Mount',ids('tie','M4','hub screws','board screws','power','boots','battery','sled','bank cable')|names('hub Sole'),[313,407,246],[0,0,96])
    add('08 Dock',docked-wheels,[-320,-440,274],[-26,0,86],{b:[-70,0,0]for b in ids('station')})
    add('09 Underside',robot-wheels,[225,313,-412],[0,0,93])
    add('10 Power and fixture',ids('power','boots','fixture','board screws'),[147,303,170],[93,66,101])
    c.call('recall_named_view',dict(name=V[0]))
    c.call('project_set_visibility',dict(hidden_body_ids=sorted(set(p.values())-(docked-left)),hidden_sketch_names=[s['name']for s in a.d['sketches']],hidden_datum_plane_ids=[]))
    return V
def build():
    a=design()
    a.view('01 Stack',a.parts.values(),[358,520,302],[0,0,105])
    with NativeCadClient(timeout_seconds=275)as c:
        p=accept(c,a.finish());a.validate(p)
        data=export(c,a)
        for row in data.values():
            assert row['step_solids']==1 and list(row['mesh'].values())==[1,0,0]
        a.complete(c,True)
        p=pose(c);a.validate(p)
        V=views(c,a)
        doc=json.loads(Tool(c).save(D/'S01.limo'))
        assert V==[v['name']for v in doc['views']], [v['name'] for v in doc['views']]
        print('saved',len(V),'views',flush=True)
        sources=check_sources()+[h['model'],k['model'],k['files']['wheel'],ref(a.test)]+[ref(D/f)for f in ('engine.py','design.py','harness.py','build.py','geometry.py','inspect_fit.py','inputs.json')]
        r=dict(model=ref(D/'S01.limo'),features=len(doc['document']['history']['features']),views=V,
          sources=sources,parts=a.parts,groups=a.groups,poses={n:pair(p[i])for n,i in a.parts.items()},
          routes=a.routes,geometry=data,runtime=k['runtime'],release=False)
        save(D/'assembly.json',r)
        print('validation',flush=True)
        results=inspect(c,a,p)
        save(D/'clearance.json',dict(model=r['model'],source=ref(D/'assembly.json'),**results))
        assert not results['overlap']
if __name__=='__main__':build()
