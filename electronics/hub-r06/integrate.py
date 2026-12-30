"""Use source-hashed, selected M2 solids for the R06 installed study."""
from assembly_study import *


def integrated():
    info=load(HERE/'layout.json')
    m=load(M2/'M2/assembly.json')
    assert info['M2']==m['model']
    read(info['M2'])
    read(info['model'])
    data=dict(layout=ref(HERE/'layout.json'),m2=info['M2'],source=ref(Path(__file__).resolve()),
              inputs={},ids={},release=False)
    with NativeCadClient(timeout_seconds=210) as c:
        project=replay(c,HERE/'R06.limo')
        a=Maker(c)
        a.ids={r['id'] for r in a.bodies()}
        assert a.ids==set(info['ids'].values())
        mock=Mock(c,a,data['ids'])
        for name,color in [('spine',frame),('bridge',amber),('servo',dark),('opposite',dark),
                           ('donor',metal),('receiver',amber),('carrier',teal),('hub',frame),
                           ('tread',graphite),('wheel',teal)]:
            source=m['inputs'][name]
            read(source)
            data['inputs'][name]=source
            part=mock.add(name,a.import_ref(name,ROOT/source['path']),color)
            if name not in ('spine','servo','opposite'):
                c.call('solid_move_copy',dict(body_ids=[part],copy=True,
                        translation=dict(x=0,y=0,z=0),rotation=[0,0,1,0],pivot=dict(x=0,y=0,z=123)))
                mock.add('right-'+name,a.added(),color)
            print(name,flush=True)
        poses={k['id']:k for k in a.bodies()}
        for key,i in data['ids'].items():
            original=m['spine'] if key=='spine' else m['right']['servo'] if key=='opposite' else (
                m['right'][key[6:]] if key.startswith('right-') else m['left'][key])
            for b in ('bbox_min','bbox_max'):
                assert all(abs(x-y)<0.005 for x,y in zip(poses[i][b],m['poses'][str(original)][b])),key
        allids=list(a.ids)
        inner=[i for key,i in data['ids'].items() if 'wheel' not in key and 'tread' not in key]+list(info['ids'].values())
        view(c,'06 In Roller - front',allids,[514,114,269],[0,0,123])
        view(c,'07 Chassis and sensor stack',inner,[302,193,252],[0,0,138])
        view(c,'08 Camera position',inner,[273,-165,6],[0,0,129])
        view(c,'09 Side profile',inner,[49,-436,147],[0,0,136])
        c.call('recall_named_view',dict(name='06 In Roller - front'))
        c.call('project_set_visibility',dict(hidden_body_ids=[],hidden_sketch_names=[s['name'] for s in project['sketches']],hidden_datum_plane_ids=[]))
        path=HERE/'R06-in-Roller.limo'
        a.save(path)
        data.update(poses=poses,model=ref(path))
        save(HERE/'installed.json',data)
        print(data['model'],flush=True)
    read(info['M2'])
    read(info['model'])


if __name__=='__main__':
    integrated()
