"""Compare CAM layers, all drill locations and diameters against the saved board."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import json,re,os
import pcbnew as p
os.chdir(Path(__file__).resolve().parent)
folder=Path('work/CAM-HOLD')
b=p.LoadBoard('Power.kicad_pcb')
def key(item,via=False):
    d=item.GetDrillValue() if via else item.GetDrillSize().x
    x,y=item.GetPosition()
    return tuple(round(p.ToMM(v),5) for v in (d,x,-y))
plated=Counter(key(v,True) for v in b.GetTracks() if isinstance(v,p.PCB_VIA))
holes=Counter()
for f in b.GetFootprints():
    for a in f.Pads():
        if a.GetDrillSize().x:
            assert a.GetDrillSize().x==a.GetDrillSize().y
            dest=holes if a.GetAttribute()==p.PAD_ATTRIB_NPTH else plated
            dest[key(a)]+=1
report={'status':'HOLD - geometry export only','layers':[],'drill_count':{}}
for kind,expected in [('PTH',plated),('NPTH',holes)]:
    tools={};actual=Counter()
    for l in (folder/f'Power-{kind}.drl').read_text().splitlines():
        if re.fullmatch(r'T\d+C[\d.]+',l):
            t,d=l.split('C')
            tools[t]=float(d)
        elif l in tools:diam=tools[l]
        elif l.startswith('X'):
            x,y=map(float,l[1:].split('Y'))
            actual[diam,x,y]+=1
    assert expected==actual,(kind,expected-actual,actual-expected)
    report['drill_count'][kind]=sum(actual.values())
for layer in 'F_Cu In1_Cu In2_Cu B_Cu F_Mask B_Mask F_Paste F_Silkscreen B_Silkscreen Edge_Cuts'.split():
    raw=(folder/f'Power-{layer}.gbr').read_bytes()
    assert raw.rstrip().endswith(b'M02*') and b'%TF.FileFunction' in raw
    report['layers'].append(layer)
spec=json.loads((folder/'Power-job.gbrjob').read_bytes())['GeneralSpecs']
assert spec['BoardThickness']==1.6 and spec['LayerNumber']==4
report['pcb_sha256']=sha256(Path('Power.kicad_pcb').read_bytes()).hexdigest()
print(report)
Path('cam.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
