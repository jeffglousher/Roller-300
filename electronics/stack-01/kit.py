"""Source-locked native Limo helpers for a separate mechanical fit study. Units mm."""
from pathlib import Path
import sys, json, math, zipfile, base64, copy, tempfile, hashlib
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
sys.path.insert(0,str(ROOT/'design/modular-drive'))
from common import NativeCadClient, Maker, load, read, ref, save, replay, runtime_receipt, find_base64
from check_battery_corridors import occurrences,query
class Tool(Maker):
    def call(self,method,args):return self.c.call(method,args)
def native(row):
    read(row)
    return json.loads(zipfile.ZipFile(ROOT/row['path']).read('model.json'))
K=ROOT/'design/roller-k20/final/views.json'
H=ROOT/'electronics/hub-r09/harness/check.json'
P=ROOT/'electronics/power/rev-g'
k,h=map(load,(K,H))
def pair(b):return [b['bbox_min'],b['bbox_max']]
def pose(c):
    r=c.call('cad_compare_solids',{})
    assert not r['error_count']
    return {p['id']:p for p in r['bodies'] if p['triangle_count']}
def gap(a,b):
    return math.sqrt(sum(max(0,x-v,u-y)**2 for x,y,u,v in zip(*a,*b)))
def accept(c,obj):
    raw=json.dumps(obj,separators=(',',':'))
    r=c.call('cad_load_project_model',{'model_json':raw})
    if r['scene']['errors']:
        print(str(r['scene']['errors'])[:1400],flush=True)
        raise RuntimeError('Limo replay incomplete')
    assert len(r['document']['features'])==len(obj['document']['history']['features'])
    return pose(c)
def check_sources():
    assert __debug__ and k['runtime']==runtime_receipt() and k['runtime']['executable_sha256']==h['application']
    for v in (k,h):read(v['model'])
    for f,v in load(P/'audit.json')['source'].items():assert ref(P/f)['sha256']==v
    for f,v in load(H.parents[1]/'checks.json')['source'].items():assert ref(H.parents[1]/f)['sha256']==v
    return [ref(f)for f in (K,H,P/'Power.kicad_pcb',P/'placement.csv',D/'G.step',D/'kit.py')]
if __name__=='__main__':
    src=check_sources()
    with NativeCadClient(timeout_seconds=180) as c:
        c.call('solid_import_step',dict(file_name='E04G.step',data_base64=base64.b64encode((D/'G.step').read_bytes()).decode()))
        g=pose(c);print('Power geometry',g,flush=True)
        c.call('cad_new_project',{})
        replay(c,ROOT/h['model']['path'])
        hp=pose(c)
        assert len(hp)==147
        save(D/'inputs.json',dict(sources=src,power=g,hub={n:pair(hp[i]) for n,i in h['ids'].items()}))
