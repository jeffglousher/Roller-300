"""M4 isolated mechanical study. All units mm. +Y goes from motor to left wheel."""
from pathlib import Path
import sys
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(OUT.parent/'modular-fit'))
from inspect_fit import *
from plastic import slice_at_count
from illustrate import show,decorate,COLORS
from rotor import stop_profile

def prior():
    files=inputs()
    for key in ('spine','receiver','axle'):
        files[key]=files.pop('new_'+key)
    files['carrier']=load(WORK/'lip/build.json')['parts']['carrier']['step']
    return files

def partset(*groups):
    allparts={}
    for g in groups:
        d=load(OUT/g/'build.json')
        assert d['status']=='replayed'
        assert not allparts.keys() & d['parts'].keys()
        allparts.update(d['parts'])
    return allparts

def record(script):
    return stamp()|dict(script=ref(Path(script)),base=ref(OUT/'base.py'),m3=ref(WORK/'M3/Roller-300-M3-fit.limo'))

def turn(a,name,points):
    a.call('sketch_begin',dict(name=name,plane=dict(type='origin_plane',plane='xy')))
    a.call('sketch_set_grid_snap',dict(enabled=False))
    for i,point in enumerate(points):
        other=points[(i+1)%len(points)]
        a.call('sketch_add_line_locked',{'from':dict(zip('xy',point)),'to_hint':dict(zip('xy',other))})
    a.call('sketch_finish',{})
    sk=json.loads(a.call('cad_project_model',{})['value'])['sketches'][-1]
    assert [(e['position']['x'],e['position']['y']) for _,e in sk['snapshot']['entities'] if e['type']=='point'] in (points,points+points[:1]),sk
    a.call('solid_revolve',dict(sketch_name=name,profile_indices=[0],axis_origin=dict(x=0,y=0),
          axis_direction=dict(x=0,y=1),angle_deg=360,flip=False,operation='new_body',target_body_ids=[]))
    return a.placed(a.added(),[0,0,123])
