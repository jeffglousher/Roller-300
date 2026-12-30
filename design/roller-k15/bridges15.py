"""Model-local bridge lines in the selected by-object slice, not a sag prediction."""
from flush15 import *
import zipfile,re

def audit():
    job=load(D/'pair/verified.json')['job']
    with zipfile.ZipFile(ROOT/job['files'][1]['path'])as z:
        raw=z.read('Metadata/plate_1.gcode')
    assert sha(raw)==job['gcode_sha256']
    blocks=raw.decode().split('; CHANGE_LAYER\n')[1:]
    out={}
    for obj,rec in enumerate(job['paths']['order'],8):
        parts=blocks[:rec['layers']]
        blocks=blocks[len(parts):]
        layers={}
        for n,part in enumerate(parts,1):
            assert re.findall(r'^; OBJECT_ID: (\d+)',part,re.M)==[str(obj)]
            if '; FEATURE: Bridge' not in part:continue
            role=None
            p={}
            lines=[]
            for line in part.splitlines():
                if line.startswith('; FEATURE: '):role=line[11:].strip()
                if not re.match('^G[0123] ',line):continue
                prev=p.copy()
                v={k:float(x)for k,x in re.findall(r'\b([XYE])([-.0-9]+)',line.split(';')[0])}
                p.update(v)
                if role=='Bridge' and v.get('E',0)>0 and ('X'in v or 'Y'in v):
                    assert line.startswith('G1 ') and 'X'in prev and 'Y'in prev
                    lines.append(math.hypot(p['X']-prev['X'],p['Y']-prev['Y']))
            if lines:layers[str(n)]=dict(count=len(lines),longest_move_mm=round(max(lines),3))
        assert [int(n)for n in layers]==rec['inspection_layers']['Bridge']
        assert sum(v['count']for v in layers.values())==rec['features']['Bridge']
        out[rec['name']]=layers
    assert not blocks
    assert 7.5<out['cap']['186']['longest_move_mm']<8
    assert 10<out['frame-coupon']['323']['longest_move_mm']<11
    return dict(script=ref(Path(__file__)),source=job['files'][1],bridge_lines=out)

if __name__=='__main__':
    assert __debug__
    p=D/'bridges.json'
    r=audit()
    if sys.argv[1:]==['--record']:
        assert not p.exists()
        save(p,r)
    assert load(p)==r
    print(r['bridge_lines'])
