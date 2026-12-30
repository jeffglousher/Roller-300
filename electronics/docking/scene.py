"""Standalone native envelope comparison. No edits to a saved vehicle or live CAD session."""
from pathlib import Path
import math
import sys
import tempfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'design/modular-drive'))
from common import Maker,NativeCadClient,ref,load,view,save,replay,cylinder_z,digest

LANDS=[(-18,'Return'),(-7,'Pilot out'),(5,'Pilot return'),(18,'Dock positive')]
TRAVEL=1.397/2
EXTENSION=6.934-TRAVEL


def build():
    assert __debug__
    fit=load(HERE/'fit.json')
    assert all(digest(ROOT/f)==s for f,s in fit['sources'].items())
    f=load(ROOT/'design/roller-k10/review/views.json')['files']['frame']
    gauges={r['name']:r for r in fit['cases']}
    path=HERE/'ContactStudy.limo'
    assert not path.exists() and not (HERE/'scene.json').exists()
    ids={}
    with NativeCadClient(timeout_seconds=150) as c, tempfile.TemporaryDirectory(dir=HERE) as tmp:
        m=Maker(c)
        def colored(n,b,rgb):
            ids[n]=b
            m.call('set_body_appearance',dict(body_id=b,color=dict(zip('rgba',(*rgb,255))),
                material_name='Review',brand='Roller',color_name=n,filament_type='Reference',
                filament_id=None,density_g_cm3=None,diameter_mm=1.75))
            return b
        def prism(n,xyz,size,rgb):
            return colored(n,m.box(n,xyz,size),rgb)
        def transform(b,q,offset):
            m.call('solid_move_copy',dict(body_ids=[b],rotation=q,translation=dict(zip('xyz',offset)),
                   pivot=dict(x=0,y=0,z=0),copy=False))
        c.call('cad_set_document_name',dict(name='Roller contact dock / envelope study / HOLD'))
        colored('K10 frame STEP',m.import_ref('K10 frame reference',ROOT/f['path']),(92,112,138))
        prism('R09 outer limit',[-40,-47,147.8],[102.3,94,82.2],(64,101,118))
        prism('E04 tray limit',[-57,-50,130],[10,100,60],(75,85,110))
        prism('E04 board limit',[-71.395,-43,132],[16.60,86,56],(47,125,105))
        reserve=gauges['3S reserve']
        prism('3S protected pack allowance',reserve['xyz'][0],reserve['size'],(202,117,54))
        panel=[]
        q=[math.sin(math.pi/8),0,0,math.cos(math.pi/8)]
        for name,origin,size,color in [
            ('Display overall reserve',[-43.25,-28.5,-7.5],[86.5,57,14.6],(38,52,61)),
            ('Visible e-paper area',[-37.255,-24.835,7.1],[74.51,49.67,.4],(221,230,215))]:
            body=prism(name,origin,size,color)
            transform(body,q,[5.25,-75.5,193.5])
            panel.append(body)
        shoe=[prism('Printed support allowance',[68,-27,99],[18.3,54,22],(59,72,85)),
              prism('Target substrate',[86.3,-25,101],[1.6,50,18],(30,80,78))]
        base=[prism('Station PCB face',[88+EXTENSION,-26,100],[1.6,52,20],(36,104,125))]
        for y,key in LANDS:
            shoe.append(prism(key+' land',[87.9,y-3.5,104],[.1,7,12],(238,184,79)))
            b=cylinder_z(m,key+' plunger envelope',1.6,0,EXTENSION,0,0)
            transform(b,[0,2**-.5,0,2**-.5],[88,y,110])
            base.append(colored(key+' mid stroke',b,(202,147,47)))
        view(c,'01 Vehicle limits',list(ids.values()),[293,-371,283],[0,0,142])
        view(c,'02 Contact face',shoe,[205,-56,137],[83,0,110])
        view(c,'03 Seated contacts',shoe+base,[105,-93,174],[89,0,110])
        view(c,'04 Separated',shoe+base,[183,-146,206],[101,0,110],
             {i:[27,0,0] for i in base})
        view(c,'05 Battery and display',list(ids.values()),[-290,-360,296],[0,0,145])
        c.call('recall_named_view',dict(name='01 Vehicle limits'))
        scratch=Path(tmp)/path.name
        m.save(scratch)
        c.call('cad_new_project',{})
        data=replay(c,scratch)
        solids={b['id']:b for b in m.bodies()}
        assert set(solids)==set(ids.values()) and len(data['views'])==5
        for name,bodies in [('3.52 display at 45 deg',panel),('front dock volume',shoe),('dock approach',base)]:
            lo,hi=gauges[name]['xyz']
            for body in bodies:
                for a,x,y,b in zip(lo,solids[body]['bbox_min'],solids[body]['bbox_max'],hi):
                    assert a-.001<=x<=y<=b+.001,(body,x,y)
        for key in [k for _,k in LANDS]:
            x1=solids[ids[key+' land']]['bbox_max'][0]
            x2=solids[ids[key+' mid stroke']]['bbox_min'][0]
            assert abs(x1-88)<.001 and abs(x1-x2)<.001
        assert scratch.stat().st_size<1_000_000
        with path.open('xb') as dest:
            dest.write(scratch.read_bytes())
        info=dict(model=ref(path),script=ref(Path(__file__).resolve()),fit=ref(HERE/'fit.json'),
                  features=len(data['document']['history']['features']),views=[v['name'] for v in data['views']],
                  release=False,replayed=True,parts=ids,
                  caveat='K10 frame STEP only. Other solids are placement gauges. No shell, wheels, bracket detail, plug keepouts or wiring.')
        save(HERE/'scene.json',info)
        print(info['model'],info['features'],info['views'])


if __name__=='__main__':
    build()
