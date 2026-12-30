"""Visibility and camera-only presentation of the unchanged S05 assembly."""
from pathlib import Path
import sys,uuid,copy,json,zipfile
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(OUT.parent/'stack-05'))
from package05 import D5,load,read,ref,save,native,ROOT

A=load(D5/'assembly.json')
FILES=OUT
p=A['parts']
def group(*gs):
    return {i for g in gs for i in A['groups'][g]}
def named(*ns):
    return {p[n] for n in ns}

exclude=group('station','checks','fixture')|named('hub Original')
full=set(p.values())-exclude
wheels={i for n,i in p.items() if n.startswith(('left ','right ')) and n.split()[1].startswith(('wheel','tread','rim','trim','key','nut'))}
shell={i for n,i in p.items() if n.startswith(('hub Cover','hub Face','hub Back','hub Cap ','hub Socket ','hub Collar','hub Lid pad'))}
module=group('hub','arms','power','board screws','arm bolts','hub screws','boots')&full
cut=full-wheels-shell
photo=[
('01 Front',full,[556,-272,321],[5,0,117]),
('02 Rear',full,[-597,224,258],[0,0,113]),
('03 Open side',cut,[155,-650,232],[0,0,114]),
('04 Electronics',module-shell,[248,-328,303],[83,0,140]),
('05 Power',module-shell,[195,249,-225],[89,0,134]),
('06 Battery',full-wheels,[-353,-500,218],[0,0,110]),
('07 Overhead',full-shell,[175,-248,706],[2,0,119]),
('08 Forward detail',full-wheels,[394,-472,298],[0,0,108]),
('09 Profile',full-wheels,[0,-680,122],[0,0,110]),
('10 Rear low',full,[-590,-185,69],[0,0,105]),
('11 Cutaway',cut,[-280,522,305],[0,0,110])]
def run():
    assert __debug__
    src=native(A['model'])
    path=FILES/'Installed.limo'
    assert not path.exists()
    assert len(full)==316 and set(src['views'][8]['visible_body_ids'])-group('station')==full
    assert all(v in full for v in named('hub Pro','hub Pi','hub PCB','G PCB','A110B','left wheel','right wheel'))
    extra=[]
    for name,ids,pos,at in photo:
        view=copy.deepcopy(src['views'][0])
        view.update(id=str(uuid.uuid5(uuid.NAMESPACE_URL,'roller300/s05/installed/'+name)),name=name,visible_body_ids=sorted(ids),camera=dict(position=pos,target=at,up=[0,0,1]))
        assert not view.get('part_offsets')
        extra.append(view)
    src['views']=extra+src['views']
    src['visibility']['hidden_body_ids']=sorted(exclude)
    with zipfile.ZipFile(ROOT/A['model']['path']) as z, zipfile.ZipFile(path,'x',zipfile.ZIP_DEFLATED) as out:
        out.writestr('manifest.json',z.read('manifest.json'))
        out.writestr('model.json',json.dumps(src,separators=(',',':')))
    save(FILES/'presentation.json',dict(model=ref(path),inputs=[A['model'],ref(D5/'assembly.json'),ref(Path(__file__))],features=A['features'],visible=len(full),views=[v['name'] for v in src['views']],release=False))
    print('display copy',len(full),len(src['views']),flush=True)
if __name__=='__main__':run()
