"""Audit saved copper, generate review placement/pin tables and price fitted references.
Run with KiCad's Python as part of review.py. Does not edit KiCad files."""
from pathlib import Path
from hashlib import sha256
from collections import defaultdict
from xml.etree import ElementTree as ET
import math,csv,json,re,sys,os
import pcbnew as p
here=Path(__file__).resolve().parent
os.chdir(here)

def write(name,rows):
    with open(name,'w',encoding='utf-8',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(rows)
def identity(file):
    return sha256(Path(file).read_bytes()).hexdigest()
def sort(r):
    return (r[0],int(r[1:]))
def get_net(pad):
    s=pad.GetNetname().lstrip('/')
    return 'NC' if s.startswith('unconnected-') else s
def loc(pt):
    return [round(p.ToMM(pt.x)-100,4),round(131-p.ToMM(pt.y),4)]

if not __debug__:raise ValueError('Do not disable assertions')
b=p.LoadBoard('Power.kicad_pcb')
assert b.GetCopperLayerCount()==4 and p.ToMM(b.GetDesignSettings().GetBoardThickness())==1.6
assert {(z.GetLayer(),z.GetNetname()) for z in b.Zones() if z.GetAssignedPriority()==0}=={
    (p.F_Cu,'/GND'),(p.In1_Cu,'/GND'),(p.In2_Cu,'/BUS_ALL'),(p.B_Cu,'/GND')}
edge=b.GetBoardEdgesBoundingBox()
assert abs(p.ToMM(edge.GetWidth())-86)<.06 and abs(p.ToMM(edge.GetHeight())-56)<.06
rules=json.loads(Path('Power.kicad_pro').read_bytes())['board']['design_settings']
assert rules['drc_exclusions']==[]
assert 'ERC messages: 0' in Path('erc.rpt').read_text(encoding='utf8')
for s in ('Found 0 DRC violations','Found 0 unconnected pads','Found 0 Footprint errors'):
    assert s in Path('drc.rpt').read_text(encoding='utf8'),s
xml=ET.parse('work/n.xml')
parts={c.get('ref'):c for c in xml.findall('./components/comp')}
group=defaultdict(list)
fps={f.GetReference():f for f in b.GetFootprints()}
holes={r for r in fps if r.startswith('H')}
assert set(fps)==set(parts)|holes and len(fps)==64 and len(parts)==60
assert {tuple(loc(fps[r].GetPosition())) for r in holes}=={(4,4),(82,4),(4,52),(82,52)}
assert all(p.ToMM(next(iter(fps[r].Pads())).GetDrillSize().x)==3.2 for r in holes)
pins={}; smd=tht=0;through=[];mask=[]
places=[['Reference','MPN','Mount','Side','Center X mm','Center Y mm','Angle deg CCW','Anchor X mm','Anchor Y mm','Footprint']]
for r in sorted(parts,key=sort):
    f=fps[r]
    assert f.GetLayer()==p.F_Cu and not f.IsFlipped() and not f.IsDNP()
    mp=parts[r].findtext('fields/field[@name="MPN"]')
    assert mp and mp==f.GetField('MPN').GetText()
    if mp.startswith('0467'):assert parts[r].findtext('footprint')=='Fuse:Fuse_0603_1608Metric'
    group[mp].append(r)
    kind='THT' if f.GetAttributes() & p.FP_THROUGH_HOLE else 'SMT'
    if kind=='THT':through.append(r)
    places.append([r,mp,kind,'Top',*loc(f.GetCenter()),f.GetOrientationDegrees()%360,*loc(f.GetPosition()),parts[r].findtext('footprint')])
    seen=set()
    for pad in f.Pads():
        if pad.IsOnLayer(p.F_Mask):mask.append(pad.GetBoundingBox())
        k=pad.GetNumber()
        if not k:continue
        # Count both shell tabs and both GH retainers, count segmented exposed copper as one joint.
        if pad.GetAttribute()==p.PAD_ATTRIB_PTH:tht+=1
        elif k=='MP' or k not in seen:smd+=1
        seen.add(k)
        name=r+'.'+k
        assert pins.setdefault(name,get_net(pad))==get_net(pad)
assert through==['J2','J3','J4','J5','J6','J7','J8'] and tht==22
connectors={
'J1':'FC_5V3 FC_5V3 I_SENSE V_SENSE GND GND','J2':'GND PACK_IN',
'J3':'PI_OUT NC NC GND GND','J4':'BUS_ALL DR_IN',
'J5':'PWM_L L_PWR GND','J6':'PWM_R R_PWR GND','J7':'PWM_L NC GND','J8':'PWM_R NC GND'}
rows=[['Reference','Pin','Net']]
for r,names in connectors.items():
    for i,n in enumerate(names.split(),1):
        assert pins[f'{r}.{i}']==n
        rows.append([r,i,n])
for name,contacts in {
    'PACK_IN':'J2.2 Q1.5 Q1.6 Q1.7 Q1.8',
    'PACK_SAFE':'Q1.1 Q1.2 Q1.3 U1.14 U1.15 U1.16',
    'BUS_ALL':'U1.1 U1.2 U1.3 U3.1 U3.5 U3.12 U3.16 J4.1 C8.1 C9.1 C10.1 C22.1 R3.1',
    'DR_IN':'J4.2 U4.1 U4.8 C17.1 C18.1 C19.1',
    'FC_PG':'R7.2 U2.3 U2.7 U3.6','V_SENSE':'R9.2 J1.4','I_SENSE':'R8.2 J1.3',
    'FC_5V3':'F1.2 J1.1 J1.2 U1.10 U2.8 R7.1 C3.1 C4.1',
    'PI_OUT':'F2.2 J3.1','L_PWR':'F3.2 J5.2','R_PWR':'F4.2 J6.2',
    'PWM_L':'J5.1 J7.1','PWM_R':'J6.1 J8.1',
    'DRIVE':'L3.2 F3.1 F4.1 C20.1 C21.1 R14.1 C27.1',
    'FC_RAW':'L1.2 C11.1 C12.1 F1.1 R10.1 C25.1','PI_RAW':'L2.2 C13.1 C14.1 F2.1 R12.1 C26.1'
}.items():
    actual={pin for pin,net in pins.items() if net==name}
    assert actual==set(contacts.split()),(name,actual)
vias=[v for v in b.GetTracks() if isinstance(v,p.PCB_VIA)]
def gap(v,r):
    x,y=v.GetPosition()
    return p.ToMM(round(math.hypot(max(r.GetLeft()-x,x-r.GetRight(),0),
                                  max(r.GetTop()-y,y-r.GetBottom(),0))-v.GetDrillValue()/2))
clear=min(gap(v,r) for v in vias for r in mask)
assert clear>=.13,clear
# Independent regulator corner screen. Resistances in kOhm, input bias in uA.
rail={}
for n,net in enumerate(['FC_RAW','PI_RAW','DRIVE']):
    hi,lo=[float(parts[f'R{i}'].findtext('value').replace('K','.')) for i in [10+2*n,11+2*n]]
    err=(.4 if n<2 else .15)*hi*1.001/1000
    rail[net]=[round(v*(1+hi*x/(lo*y))+e,4) for v,x,y,e in [
        (.758 if n<2 else .757,.999,1.001,-err),(.765,1,1,0),(.773,1.001,.999,err)]]
assert 5<rail['FC_RAW'][0] and rail['FC_RAW'][-1]<5.5
assert rail['PI_RAW'][-1]<5.25 and rail['DRIVE'][-1]<5.5 and rail['DRIVE'][0]>4.8
write('connectors.csv',rows)
write('placement.csv',places)
import price
priced=price.calculate(group,parts,write,smd,tht)
result=dict(kicad=p.GetBuildVersion(),fab_release=False,hardware_tests=False,
            front_placements=len(parts),unique_parts=len(group),smt=len(parts)-len(through),
            through=through,smt_joints=smd,through_joints=tht,segments=len(b.GetTracks())-len(vias),
            vias=len(vias),min_via_bore_to_mask_rect_mm=round(clear,4),rail_screen_low_nom_high_V=rail,
            estimate_USD=priced,sha256={s:identity(s) for s in ('Power.kicad_pcb','Power.kicad_sch','Power.kicad_pro',
            'erc.rpt','drc.rpt','bom.csv','placement.csv','connectors.csv','price.py','cost.csv')})
print({k:v for k,v in result.items() if k!='sha256'})
Path('review.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
