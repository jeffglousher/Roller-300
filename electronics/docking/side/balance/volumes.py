"""Read the R09 harness derivative in a private Limo process. Output only mesh statistics."""
from pathlib import Path
import sys, json
import numpy as np
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'design/modular-drive'))
from common import NativeCadClient, read, replay, find_base64, compact_native_stl
w=json.loads((ROOT/'electronics/hub-r09/harness/check.json').read_bytes())
parts=('Cover','Sole','Face','Back','Collar','Rear bridge','Front post ','Deck post ','Pi seat ','Guide ','Lid pad ','Depth stop ','Camera seat ','Diffuser ','Rod ','Floor collar','PCB')
read(w['model'])
with NativeCadClient(timeout_seconds=200) as c:
    doc=replay(c,ROOT/w['model']['path'])
    print('Replayed',len(doc['document']['history']['features']),flush=True)
    rows={}
    for name,i in w['ids'].items():
        if not name.startswith(parts):continue
        _,raw=find_base64(c.call('solid_export_stl',dict(body_ids=[i],scope='definition',linear_deflection=.03,angular_deflection=.15)))
        stl=compact_native_stl(raw)[0]
        v=np.frombuffer(stl,offset=84,dtype=[('n','<3f'),('v','<9f'),('attr','<u2')])['v'].astype(float).reshape((-1,3,3))
        mid=v.mean(axis=(0,1))
        signed=np.linalg.det(v-mid)/6
        vol=signed.sum()
        centre=mid+((v-mid).sum(axis=1)*signed[:,None]).sum(axis=0)/(vol*4)
        assert abs(vol)>0 and np.all(v.min(axis=(0,1))-.01<=centre) and np.all(centre<=v.max(axis=(0,1))+.01)
        rows[name]=[round(abs(vol)/1000,4),*(round(float(a),3) for a in centre- [33,0,0])]
        if len(rows)<10:print(name,rows[name],flush=True)
    print(json.dumps(dict(source=w['model'],cm3_x_y_z=rows)),flush=True)
read(w['model'])
