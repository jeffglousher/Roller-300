"""Generate the R06 option in isolated Limo processes. No write to either chassis."""
from pathlib import Path
import json
import sys
import math
import tempfile
import zipfile
from hashlib import sha256

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
M2 = ROOT / "design/modular-drive"
sys.path.insert(0, str(M2))
from common import Maker, NativeCadClient, cylinder_z, view, replay, read, ref, save, load
from native_cad_client import DEFAULT_EXECUTABLE
from validate_added_material_drive_sweep import exact_native_pair

def digest(p):
    return sha256(p.read_bytes()).hexdigest()


class Mock:
    def __init__(self,c,a,ids):
        self.a, self.c, self.ids = a,c,ids

    def add(self,key,body,rgb):
        assert key not in self.ids
        self.ids[key] = body
        self.c.call('set_body_appearance', dict(body_id=body, color=dict(zip('rgba',(*rgb,255))),
              material_name="R06 study", brand="Prototype", color_name=key,
              filament_type="Reference", filament_id=None, density_g_cm3=None, diameter_mm=1.75))
        return body

    def box(self,key,xyz,dims,rgb):
        return self.add(key,self.a.box(key,xyz,dims),rgb)

    def lens(self,key,x,y,z,d,depth,rgb):
        body = cylinder_z(self.a,key,d,x,x+depth,-z,y)
        self.c.call("solid_move_copy",dict(body_ids=[body],pivot=dict(x=0,y=0,z=0),
            rotation=[0,math.sqrt(0.5),0,math.sqrt(0.5)],translation=dict(x=0,y=0,z=0),copy=False))
        return self.add(key,body,rgb)


teal, dark, frame, amber = (30,129,124),(56,67,82),(54,106,142),(239,139,52)
graphite, metal, glass, yellow = (33,43,52),(174,192,201),(76,182,204),(255,222,116)
green, cyan = (41,133,79),(57,177,178)
def build():
    manifest=load(M2/'M2/assembly.json')
    read(manifest['model'])
    base=load(HERE.parent/'pi-sensing-r05/fit.json')
    refs=[ROOT/"parameters.json",ROOT/"Roller-300.nbcad",M2/'M2/assembly.json',
          HERE/"Hub.kicad_pcb",HERE/"Hub.step",Path(__file__).resolve(),
          HERE.parent/'pi-sensing-r05/fit.json',ROOT/'design/interior-refit-2026-10-10/equipment-interface-research.json']
    assert digest(refs[1])==base['source']
    for path,h in base['steps'].values():
        assert digest(ROOT/path)==h
        refs.append(ROOT/path)
    record=dict(sources=list(map(ref,refs)),application=digest(DEFAULT_EXECUTABLE),
                holds=["mechanical concept only","no print, PCB fab or energized release"],
                M2=manifest['model'],ids={},model=None)
    ids=record["ids"]
    with NativeCadClient(timeout_seconds=200) as c:
        a=Maker(c)
        mock=Mock(c,a,ids)
        part,box=mock.add,mock.box
        part('P08',a.import_ref('P08 reference',ROOT/base['steps']['P08'][0]),frame)
        box('Pi',[-7,-57,158.5],[30,65,1.6],green)
        box('PiComponents',[1,-55,160.1],[21,61,3.6],dark)
        box('GPIO',[-6,-50,160.1],[5,51,2.5],metal)
        box('Pixracer',[-14,19,158],[36,36,1.6],graphite)
        box('FCstack',[-13,20,159.6],[34,34,23.4],dark)
        box('FCarrow',[0,35,183],[14,4,.6],amber)
        box('DataPlug',[23,-20.6,155],[26,10,7],metal)
        box('PowerPlug',[23,-7,155],[26,8,7],graphite)
        print('P08, Pi and FC datums',flush=True)
        for side,s in [('L',1),('R',-1)]:
            y=s*29
            # Two fixed dock gauges, deliberately independent of the lift-off assembly.
            box('Tower'+side,[25,y-4,69],[7,8,89],frame)
            box('Seat'+side,[25,y-4,158],[22,8,6],frame)
            beam=a.box('Upper fork '+side,[38,y-4,164],[41,8,7.25])
            for x in (43,73):
                a.zhole(beam,'Fastener '+side+str(x),3,x,y,163,172)
            a.combine(beam,a.box('Drop '+side,[49,y-4,129.5],[6,8,36]))
            a.combine(beam,a.box('Lower fork '+side,[49,y-4,129.5],[28,8,5]))
            part('Fork'+side,beam,amber)
            # Saddle and load spreader. Fasteners and pad compression pending.
            shoe=a.box('Optic shoe '+side,[39,y-4,172.85],[38,8,1.15])
            for x in (43,73):
                a.zhole(shoe,'Shoe mount '+side+str(x),3,x,y,172,175)
            a.combine(shoe,a.box('Back rest '+side,[50,y-4,173],[5,8,25]))
            a.combine(shoe,a.box('Front rest '+side,[69,y-4,173],[1,8,6]))
            part('Shoe'+side,shoe,amber)
            box('Marker'+side,[76,36*s-2,172.85],[4,4,2.2],yellow)
            box('FloorLED'+side,[65,36*s-2,169.25],[4,4,2],yellow)
        print('Dock and optical forks',flush=True)
        # Lens model at case centre is a proxy pending actual unit metrology.
        box('TOPDON',[55,-35.5,174],[14,71,42],graphite)
        mock.lens('ThermalBezel',69,0,195,21,2,amber)
        mock.lens('ThermalGlass',71,0,195,15,1,glass)
        box('ThermalPlug',[55,-7.5,138],[14,15,36],metal)
        box('DepthMount',[74,-33,154],[4,66,10],amber)
        box('DepthBoard',[78,-12.7,140],[1.6,25.4,17.78],teal)
        box('DepthLens',[79.6,-3.5,148.795],[2.4,7,4],graphite)
        box('DepthAperture',[82,-2.5,149.295],[.5,5,3],glass)
        box('CameraBridge',[60,-25,129.5],[12,50,5],amber)
        box('CameraPCB',[51.6,-12.5,128.38],[23.862,25,1.12],green)
        box('CameraFFC',[51.6,-9,129.5],[5.71,18,2.75],metal)
        box('CameraModule',[60.6,-5.4,120],[10.8,10.8,8.38],graphite)
        part('CameraLens',cylinder_z(a,'Down lens',8,118,120,66,0),glass)
        print('Three optical axes',flush=True)
        board=a.import_ref('R06 KiCad study',HERE/'Hub.step')
        c.call("solid_move_copy",{"body_ids":[board],**base['pose']})
        part('PCB',board,green)
        for label in ('gh','sh_a'):
            lo,hi=base['bounds_mm'][label]
            box(label,lo,[y-x for x,y in zip(lo,hi)],metal)
        lift=[k for key,k in ids.items() if not key.startswith(('Tower','Seat'))]
        datum=list(ids.values())
        view(c,'01 Sensor assembly',datum,[225,193,265],[19,-6,155])
        view(c,'02 Floor camera',lift,[205,-179,5],[23,0,158])
        view(c,'03 Compute and FC',[ids[n] for n in ('P08','Pi','PiComponents','GPIO','Pixracer','FCstack','FCarrow','PowerPlug','DataPlug','PCB','gh','sh_a')],[-105,-114,330],[0,0,153])
        view(c,'04 Lift as one',datum,[244,-198,285],[24,0,175],{k:[0,0,44] for k in lift})
        view(c,'05 Bare optics', [k for n,k in ids.items() if n not in ('TowerL','TowerR','SeatL','SeatR','P08','Pixracer','FCstack','FCarrow','Pi','GPIO','PiComponents')],[180,49,184],[58,0,165])
        c.call('recall_named_view',dict(name='01 Sensor assembly'))
        c.call('project_set_visibility',dict(hidden_body_ids=[],hidden_sketch_names=[s['name'] for s in json.loads(c.call('cad_project_model',{})['value'])['sketches']],hidden_datum_plane_ids=[]))
        model=HERE/'R06.limo'
        a.save(model)
        record.update(model=ref(model),poses={k['id']:k for k in a.bodies()})
        save(HERE/'layout.json',record)
        print('Saved',record['model'],flush=True)
        assert [ref(p) for p in refs]==record['sources']


if __name__ == '__main__':
    build()
