from pathlib import Path
import sys, json, base64
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'electronics/low-power'))
from fit import NativeCadClient,read,digest,native_box,clearance,occurrences,query,upper
k=read('design/roller-k12/review/views.json')
f=k['files']['frame']
def frame(c):
    assert digest(ROOT/f['path'])==f['sha256']
    c.call('solid_import_step',dict(file_name='frame.step',data_base64=base64.b64encode((ROOT/f['path']).read_bytes()).decode()))
    item,=c.call('cad_compare_solids',{})['bodies']
    return occurrences(c,{item['id']})[0]
with NativeCadClient(timeout_seconds=120) as c:
    obj=frame(c)
    for z,y in [(37,0),(55,0),(55,34),(55,36),(55,40),(55,44),(55,48),(55,52),(55,55),(57,50),(62,48),(70,50)]:
        b=native_box(c,f'body y{y} z{z}',[-22,y-27,z-24],[151,54,48])
        r=query(c,b,obj)['pair']
        print(z,y,r['minimum_clearance_mm'],r['overlap_volume_mm3'],flush=True)

