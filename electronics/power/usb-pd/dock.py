"""Isolated Limo CAD derivative. All distances mm. K12 stays untouched."""
from pathlib import Path
import sys, tempfile, math, json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'design/modular-drive'))
from common import Maker, NativeCadClient, ref, read, load, save, view, replay
from check_battery_corridors import occurrences, query
class Study(Maker):
    def call(self,method,args):
        return self.c.call(method,args)
def bounds(d,i,dx=0):
    return [[x+dx,y,z] for x,y,z in (d['poses'][str(i)][n] for n in ('bbox_min','bbox_max'))]
def distance(a,b):
    return math.sqrt(sum(max(0,u-q,p-v)**2 for u,v,p,q in zip(*a,*b)))
def box(p,s):
    return [p,[x+y for x,y in zip(p,s)]]
def run():
    kp=ROOT/'design/roller-k12/review/views.json'
    k=load(kp)
    read(k['model'])
    hp=ROOT/'electronics/hub-r09/installed/assembly.json'
    h=load(hp)
    read(h['model'])
    drive={side+'.'+n:bounds(k,i) for side in ('left','right') for n,i in k[side].items()}
    hub={n:bounds(h,i,-33) for n,i in h['parts'].items()}
    target=HERE/'WallDock.limo'
    assert not target.exists()
    info=dict(release=False,mm=True,original=k['model'],source=ref(kp),hub=ref(hp),script=ref(Path(__file__).resolve()))
    # Two mm allowance on all sides for the upper body. Lower face seats directly.
    gauges={'pack':box([81,23,33],[48,54,149]),'boot':box([88,29,180],[34,42,36]),
            'raised and lowered station':box([53.5,-1.5,0],[103,103,33]),
            'lowered entry sweep':box([53.5,-1.5,0],[285,103,23]),
            'carrier':box([77,19,42],[60,62,134]),
            'USB-C plug at E04':box([-66,43,167],[9,34,14]),
            'cradle tongue':box([-8,45,44],[87,32,10])}
    info['gauges']={}
    for n,a in gauges.items():
        row=info['gauges'][n]={'bounds':a}
        for group,b in [('frame',{'K12':bounds(k,31)}),('drives',drive),('hub',hub)]:
            gap,closest=min((distance(a,v),key) for key,v in b.items())
            row[group]=[round(gap,3),closest]
        print(n,row,flush=True)
    with NativeCadClient(timeout_seconds=200) as c, tempfile.TemporaryDirectory(dir=HERE) as tmp:
        m=Study(c)
        d=replay(c,ROOT/k['model']['path'])
        m.ids={b['id'] for b in m.bodies()}
        old=set(m.ids)
        print('replayed K12',len(old),flush=True)
        c.call('cad_set_document_name',dict(name='Roller 300 | K12 | upright dock fit study'))
        keep=list(k['left'].values())+list(k['right'].values())+[31]
        assert set(keep)<=old
        parts={}
        def block(name,p,size,rgb):
            b=m.box(name,p,size)
            parts[name]=b
            m.call('set_body_appearance',dict(body_id=b,color=dict(zip('rgba',(*rgb,255))),
                material_name='Fit volume',brand='Roller',color_name=name,filament_type='Reference',
                filament_id=None,density_g_cm3=None,diameter_mm=1.75))
            return b
        pod=(41,59,79); blue=(41,134,157);yellow=(242,158,52); lime=(138,206,147)
        block('A110B upright envelope',[83,25,33],[44,50,147],pod)
        block('Top USB-C bend allowance',[88,29,180],[34,42,36],(85,95,110))
        block('R09 reserve',[-40,-47,147.8],[102.3,94,82.2],(66,111,130))
        block('Depth view datum',[62.3,-5,158.3],[.3,10,5],lime)
        block('Thermal view datum',[62.3,6.5,199.5],[.3,13,13],lime)
        block('E04 reserve',[-71.395,-43,132],[16.6,86,56],(40,122,98))
        block('J2 plug clearance',[-66,43,167],[9,34,14],yellow)
        for y in [21,76]:
            block('Cradle side '+str(y),[79,y,49],[52,3,106],blue)
        for z in [49,141]:
            block('Rear strap '+str(z),[79,24,z],[3,52,14],blue)
            block('Nose restraint '+str(z),[128,24,z],[3,52,14],blue)
        for y in [21,76]:
            block('Locator '+str(y),[131,y,74],[6,3,19],yellow)
        block('Cradle tongue',[-8,45,44],[87,32,10],blue)
        block('Spine',[73,45,54],[6,32,101],blue)
        block('Upper compression pad',[82,45,141],[1,29,14],yellow)
        block('Lower compression pad',[82,45,49],[1,29,14],yellow)
        vehicle=list(parts.values())
        foot=block('A1903 seated envelope',[53.5,-1.5,10],[103,103,23],(51,64,85))
        block('Station backstop',[157,-8,0],[6,116,112],(104,119,138))
        for y in [17,74]:
            block('Stop '+str(y),[137,y,71],[20,9,25],yellow)
        for y in [13,81]:
            block('Guide '+str(y),[109,y,55],[48,6,14],lime)
        allnew=list(parts.values())
        station=allnew[len(vehicle):]
        sep={i:[78,0,-10 if i==foot else 0] for i in station}
        vis=keep+allnew
        i=len(d['views'])
        g={a['body_id']:a for a in occurrences(c,{31,parts['Cradle tongue'],parts['Spine'],foot,parts['A110B upright envelope']})}
        checks={}
        for a,b,key in [(31,parts['Cradle tongue'],'tongue to frame'),(parts['Spine'],31,'spine to frame'),(foot,parts['Cradle tongue'],'base to tongue'),(foot,parts['A110B upright envelope'],'seated')]:
            pair=query(c,g[a],g[b])['pair']
            checks[key]=[round(pair['minimum_clearance_mm'],4),round(pair['overlap_volume_mm3'],6)]
        print('contact inspection',checks,flush=True)
        info['clearance_overlap']=checks
        views=[('Approach',vis,[315,-560,408],[40,0,119],sep),
               ('Seated',vis,[393,-464,335],[0,0,116],{}),
               ('Dock section',[31]+vehicle+station,[118,-570,200],[58,0,119],{}),
               ('Ready below pack',[31]+allnew,[296,-350,178],[60,18,107],{foot:[0,0,-10]})]
        for title,ids,eye,at,ofs in views:view(c,'D / '+title,ids,eye,at,ofs)
        c.call('recall_named_view',dict(name='D / Seated'))
        model=json.loads(c.call('cad_project_model',{})['value'])
        c.call('project_set_visibility',dict(hidden_body_ids=sorted(m.ids-set(vis)),hidden_sketch_names=[s['name'] for s in model['sketches']],hidden_datum_plane_ids=[]))
        name=Path(tmp)/target.name
        m.save(name)
        c.call('cad_new_project',{})
        doc=replay(c,name)
        assert len(doc['views'])==i+4
        assert len(m.bodies())==len(old)+len(parts)
        assert name.stat().st_size<5000000
        with target.open('xb') as dest:dest.write(name.read_bytes())
        info.update(model=ref(target),features=len(doc['document']['history']['features']),parts=parts,
                    labels={i+1:'entry',i+2:'parked',i+3:'side'},replayed=True)
        save(HERE/'wall.json',info)
        read(k['model'])
        print('saved',info['model'])
if __name__=='__main__':run()
