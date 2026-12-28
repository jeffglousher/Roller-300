"""Append M3 installed and service views. Original 18 views are unchanged."""
from illustrate import *

def integrate(folder):
    assert __debug__
    folder.mkdir()
    m2=load(HERE/'M2/assembly.json')
    files=inputs()
    r=stamp()|dict(script=ref(Path(__file__)),status='running',inputs=files,old=ref(HERE/'M2/assembly.json'))
    assert r['m2']==m2['model'] and files==load(WORK/'native.json')['files']
    path=folder/'Roller-300-M3-fit.limo'
    try:
        with NativeCadClient(timeout_seconds=220) as c:
            original=replay(c,ROOT/m2['model']['path'])
            assert len(original['views'])==18 and [v['name'] for v in original['views']]==m2['views']
            a=Maker(c)
            a.ids={b['id'] for b in a.bodies()}
            prior=set(original['views'][9]['visible_body_ids'])
            assert prior==set(map(int,m2['poses'])) and prior<=a.ids
            def add(label):
                row=files['new_'+label]
                read(row)
                k=a.import_ref('Revised '+label,ROOT/row['path'])
                decorate(c,label,k)
                return k
            change={m2['spine']:add('spine')}
            for role in ('receiver','axle'):
                left=add(role)
                c.call('solid_move_copy',dict(body_ids=[left],copy=True,translation=dict(x=0,y=0,z=0),
                       rotation=[0,0,1,0],pivot=dict(x=0,y=0,z=123)))
                right=a.added()
                decorate(c,role,right)
                change[m2['left'][role]]=left
                change[m2['right'][role]]=right
            def pick(v):return change.get(v,v)
            current=set(map(pick,prior))
            r['substitutions']=change
            for idx,v in enumerate(original['views'][9:]):
                # Loading view shows the receiver and bolt together. The combined
                # fastener witness is hidden in that exploded view to avoid
                # implying that its nut can pass through the bearing bore.
                ids=[pick(k) for k in v['visible_body_ids'] if idx!=5 or k!=m2['left']['axle']]
                offsets={pick(e['body_id']):e['translation'] for e in v.get('part_offsets',[]) if pick(e['body_id'])in ids}
                view(c,str(19+idx)+' M3 '+v['name'][3:],ids,v['camera']['position'],v['camera']['target'],offsets)
            m={k:pick(b)for k,b in m2['left'].items()}
            view(c,'28 M3 inline drive joint',[m[k]for k in ('donor','receiver','axle','hub','servo')],[158,28,207],[0,74,123],
                    {m['donor']:[0,8,0],m['receiver']:[0,28,0],m['hub']:[0,58,0],m['axle']:[0,58,0]})
            name='19 M3 '+original['views'][9]['name'][3:]
            c.call('recall_named_view',dict(name=name))
            c.call('project_set_visibility',dict(hidden_body_ids=sorted(a.ids-current),
              hidden_sketch_names=[s['name']for s in original['sketches']],hidden_datum_plane_ids=[]))
            d=json.loads(a.save(path))
            assert d['views'][:18]==original['views'] and len(d['views'])==28
            assert set(d['views'][18]['visible_body_ids'])==current
            r.update(model=ref(path),views=[v['name'] for v in d['views']],features=len(d['document']['history']['features']))
            print('Reopening',r['features'],flush=True)
            c.call('cad_new_project',{})
            replay(c,path)
            poses={v['id']:v for v in a.bodies() if v['id'] in current}
            assert len(poses)==len(current)==77 and all(v['triangle_count'] for v in poses.values())
            r['poses']=poses
            r['width']=max(v['bbox_max'][1]for v in poses.values())-min(v['bbox_min'][1]for v in poses.values())
            assert abs(r['width']-296.6)<.001
        assert stamp()['m2']==r['m2'] and sources()==r['source']
        for row in files.values():read(row)
        r.update(status='replayed')
    except BaseException as exc:
        r.update(status='incomplete',error=repr(exc)[:720])
        raise
    finally:save(folder/'views.json',r)
    show(path,folder,[(18,'assembly'),(19,'drives')])

if __name__=='__main__':integrate(WORK/sys.argv[1])
