"""Resolve P08 AABB candidates against the actual M2 reference parts in a private session."""
from assembly_study import *
from validate_added_material_drive_sweep import occurrence_map


def main():
    j=load(HERE/'layout.json')
    m=load(M2/'M2/assembly.json')
    refp=load(HERE.parent/'pi-sensing-r05/fit.json')['steps']['P08']
    tray=ROOT/refp[0]
    assert digest(tray)==refp[1] and j['M2']==m['model']
    read(j['M2'])
    data=dict(layout=ref(HERE/'layout.json'),code=ref(Path(__file__).resolve()),
              P08=ref(tray),inputs={},observations=[])
    with NativeCadClient(timeout_seconds=130) as c:
        a=Maker(c)
        p=a.import_ref('Transferred P08',tray)
        targets={}
        for name in ('carrier','hub','capbolt'):
            part=m['inputs'][name]
            data['inputs'][name]=part
            read(part)
            k=a.import_ref(name,ROOT/part['path'])
            label=name
            if name=='capbolt':
                k=a.pattern(k,2*math.tau/3)
                label=name+'.2'
            targets['left/'+label]=k
            c.call('solid_move_copy',dict(body_ids=[k],copy=True,
                    translation=dict(x=0,y=0,z=0),rotation=[0,0,1,0],pivot=dict(x=0,y=0,z=123)))
            targets['right/'+label]=a.added()
        bodies={r['id']:r for r in a.bodies()}
        for name,k in targets.items():
            side,tag=name.split('/')
            original=m['poses'][str(m[side][tag])]
            for bound in ('bbox_min','bbox_max'):
                assert all(abs(x-y)<.01 for x,y in zip(original[bound],bodies[k][bound]))
        for rise in [0,5,10,15,20,44]:
            if rise:
                a.move(p,[0,0,rise-last])
            last=rise
            occ=occurrence_map(c)
            gaps={}
            for name,k in targets.items():
                result=c.call('assembly_interference_check',dict(
                    occurrence_ids=[occ[p],occ[k]],clearance_threshold_mm=1000))
                assert result['exact'] and len(result['pairs'])==1
                item=result['pairs'][0]
                assert not item['interfering'] and item['minimum_clearance_mm']>0,(name,rise,item)
                gaps[name]=item['minimum_clearance_mm']
            data['observations'].append(dict(rise=rise,gaps=gaps))
            print(rise,min(gaps.values()),flush=True)
        save(HERE/'travel.json',data)


if __name__=='__main__':
    main()
