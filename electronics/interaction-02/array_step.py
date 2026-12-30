"""Optional recheck against Seeed's 44 mm PCB model, held in RAM only."""
import math, re, hashlib, json
from urllib.request import urlopen
from pathlib import Path
URL='https://files.seeedstudio.com/wiki/reSpeaker_44mm/1.step'

def step(data):
    digest=hashlib.sha256(data).hexdigest()
    assert digest=='ef8cd296943479cc970b089af7f165b07b6cbe91c23ae92fe461134a882cb33c'
    s=data.decode('latin1')
    parts={int(i):a for i,a in re.findall(r'#(\d+) = ([^;]+);',s[:s.index('#318591 =')])}
    def refs(i):return [int(n) for n in re.findall(r'#(\d+)',parts[i])]
    def xyz(i):return [float(n) for n in parts[i].split('(')[-1].split(')')[0].split(',')]
    def point(i):return xyz(refs(i)[0])
    arcs=[(float(a.split(',')[-1][:-1]),point(refs(i)[0])) for i,a in parts.items() if i>=229852 and a.startswith('CIRCLE')]
    large=[(r,p) for r,p in arcs if r>5 and p[2]>0.5]
    assert len(large)==11
    placements=[]
    for i,a in parts.items():
        if a.startswith('CONTEXT_DEPENDENT_SHAPE_REPRESENTATION('):
            rel,usage=refs(i)
            nauo=refs(usage)[-1]
            if refs(nauo)[0]!=5:continue
            ref=parts[nauo].split("'")[3]
            product=parts[refs(refs(refs(nauo)[-1])[0])[0]].split("'")[1]
            xform=refs(rel)[-1]
            dst=refs(xform)[-1]
            placements.append((ref,product,point(dst)))
    mics={ref:pt[:2] for ref,model,pt in placements if model=='IM69D130V01XTSA1'}
    assert len(mics)==4
    # These points are part placement origins. Port offsets and case details are unverified.
    distances=sorted(round(math.dist(a,b),3) for k,a in mics.items() for l,b in mics.items() if k<l)
    assert all(43.9<d<44.1 for d in distances[:4])
    return dict(url=URL,sha256=digest,units='mm',largest_pcb_arc_radius=round(max(r for r,_ in large),4),
                microphone_origins=mics,pair_spacing=distances)

if __name__=='__main__':
    import sys
    with urlopen(URL,timeout=40) as response:
        result=step(response.read(20_000_000))
    path=Path(__file__).with_name('array.json')
    if '--write' in sys.argv:
        path.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    assert json.loads(path.read_bytes())==result
    print(result)
