"""Native R06 paired checks on a private replay. The two plug gauges include mating volume."""
from assembly_study import *
from itertools import combinations
from validate_added_material_drive_sweep import occurrence_map


def overlap(p,q):
    return min(min(a,b)-max(c,d) for a,b,c,d in zip(
        p['bbox_max'],q['bbox_max'],p['bbox_min'],q['bbox_min'])) > .001


def pairs_required(j):
    names=j['ids']
    def pose(name):
        return j['poses'][str(names[name])]
    pairs=[(k,m) for k,m in combinations(names,2) if overlap(pose(k),pose(m))]
    for item in [('PCB','ThermalPlug'),('ThermalPlug','CameraBridge'),('ThermalPlug','DepthMount'),
                 ('ThermalPlug','PowerPlug'),('PowerPlug','DataPlug'),('P08','TowerL'),('P08','TowerR'),
                 ('FCstack','TowerL'),('CameraFFC','ThermalPlug'),('CameraPCB','DataPlug'),
                 ('SeatL','ForkL'),('SeatR','ForkR'),('PCB','GPIO'),('FloorLEDL','ForkL'),
                 ('hood','TOPDON'),('hood','PCB'),('hood','DepthBoard'),('hood','ThermalGlass')]:
        if item not in pairs and item[::-1] not in pairs:
            pairs.append(item)
    return pairs


def evaluate():
    j=load(HERE/'layout.json')
    read(j['model'])
    for f in j['sources']:
        read(f)
    out=dict(layout=ref(HERE/'layout.json'),source=ref(Path(__file__).resolve()),pairs=[],complete=False)
    with NativeCadClient(timeout_seconds=180) as c:
        replay(c,HERE/'R06.limo')
        a=Maker(c)
        a.ids=set(j['ids'].values())
        profile=load(HERE.parent/'pi-sensing-r05/fit.json')
        hood=a.import_ref('Legacy hood',ROOT/profile['steps']['hood'][0])
        ids=dict(j['ids'],hood=hood)
        occurrences=occurrence_map(c)
        for u,v in pairs_required(j):
            pair=[ids[u],ids[v]]
            response=c.call("assembly_interference_check",dict(
                occurrence_ids=[occurrences[i] for i in pair],clearance_threshold_mm=1000))
            assert response['exact'] and len(response['pairs'])==1
            result=response['pairs'][0]
            assert {result['body_a'],result['body_b']}==set(pair)
            print(u,v,round(result['minimum_clearance_mm'],3),result['interfering'],flush=True)
            out['pairs'].append(dict(labels=[u,v],result=result))
        out['complete']=True
        save(HERE/'pairs.json',out)


if __name__=='__main__':
    evaluate()
