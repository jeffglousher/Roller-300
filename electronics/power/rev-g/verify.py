"""Run in KiCad 10 Python. Reject stale connections and verify named input nets."""
from pathlib import Path
from xml.etree import ElementTree as ET
from collections import defaultdict
import os,csv,re,json,hashlib,sys
import pcbnew as p
here=Path(__file__).resolve().parent
os.chdir(here)
def digest(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def table(name,rows):
    with open(name,'w',encoding='utf8',newline='') as f:csv.writer(f,lineterminator='\n').writerows(rows)
def key(r):return (r.rstrip('0123456789'),int(re.search(r'\d+',r)[0]))
assert __debug__
b=p.LoadBoard('Power.kicad_pcb')
old=p.LoadBoard('../rev-f/Power.kicad_pcb')
tree=ET.parse('work/n.xml')
parts={c.get('ref'):c for c in tree.findall('./components/comp')}
fps={f.GetReference():f for f in b.GetFootprints()}
assert set(fps)==set(parts)|{'H1','H2','H3','H4','FID1','FID2','FID3'}
assert b.GetCopperLayerCount()==4
for r in old.GetFootprints():
    if r.GetReference() in ('R25','R30'):continue  # cleared U13 courtyard
    f=fps[r.GetReference()]
    assert f.GetPosition()==r.GetPosition() and r.GetOrientationDegrees()==f.GetOrientationDegrees(),r.GetReference()
    if r.GetReference().startswith('J'):assert f.GetFPID().GetLibItemName()==r.GetFPID().GetLibItemName()
e=b.GetBoardEdgesBoundingBox()
assert abs(p.ToMM(e.GetWidth())-86)<.06 and abs(p.ToMM(e.GetHeight())-56)<.06
assert 'ERC messages: 0' in Path('erc.rpt').read_text(encoding='utf8')
for s in ('Found 0 DRC violations','Found 0 unconnected pads','Found 0 Footprint errors'):
    assert s in Path('drc.rpt').read_text(encoding='utf8'),s
rules=json.loads(Path('Power.kicad_pro').read_bytes())['board']['design_settings']
assert not rules['drc_exclusions']
def net(n):return 'NC' if n.startswith('unconnected-') else n.lstrip('/')
pin={}
for row in tree.findall('./nets/net'):
    for nd in row.findall('node'):
        pin[nd.get('ref')+'.'+nd.get('pin')]=net(row.get('name'))
pads={};holes=[];bom=defaultdict(list)
places=[['Reference','MPN','Footprint','Side','Anchor X from left','Anchor Y from top','Angle CCW']]
for r in sorted(parts,key=key):
    f=fps[r]
    assert f.GetLayer()==p.F_Cu and not f.IsFlipped() and not f.IsDNP()
    mp=parts[r].findtext('fields/field[@name="MPN"]')
    assert mp and mp==f.GetField('MPN').GetText()
    if not r.startswith('TP'):
        foot=parts[r].findtext('footprint')
        bom[mp,foot].append(r)
        places.append([r,mp,foot,'Top',round(p.ToMM(f.GetPosition().x)-100,4),round(p.ToMM(f.GetPosition().y)-75,4),f.GetOrientationDegrees()%360])
    for pad in f.Pads():
        n=pad.GetNumber()
        if n and n!='MP':
            name=r+'.'+n
            assert pin[name]==net(pad.GetNetname()),name
            pads[name]=net(pad.GetNetname())
        if pad.IsOnLayer(p.F_Mask):holes.append((r,n,pad.GetBoundingBox()))
assert set(pads)==set(pin)
def check(name,labels):
    for a in labels.split():assert pads[a]==name,(a,pads[a],name)
check('VBUS','J2.A4 J2.A9 J2.B4 J2.B9 F5.1 D3.1')
check('GND','J2.A1 J2.A12 J2.B1 J2.B12 J2.SH U5.9 U5.12 J9.1 J10.3 Q2.2')
check('NC','J2.A6 J2.A7 J2.B6 J2.B7 J2.A8 J2.B8 J10.2 J7.2 J8.2')
check('CC1','U5.2 J2.A5 C31.1 D1.1')
check('CC2','U5.3 J2.B5 C32.1 D2.1')
check('VBUS_F','F5.2 Q1.1 Q1.2 Q1.3 R16.1 R18.1 C30.1 U5.1')
check('PACK_SAFE','Q1.5 Q1.6 Q1.7 Q1.8 C33.2 R17.1')
check('PPS_N','U5.4 Q2.1 R24.2 R25.1 TP2.1')
check('DRV_ENABLE','R22.2 R23.1 C34.1 U4.1')
check('PERMIT','U10.4 R22.1')
check('RUN_CMD','J10.1 R29.1 R30.1')
check('EDGE','U13.4 U7.3 U10.1')
check('RUN_IN','R30.2 U13.2')
check('NC','U13.1')
check('GND','U13.3 C51.2')
check('FC_5V3','U13.5 C51.1')
check('PI_RAW','C50.1 R26.1')
check('COMP','C50.2 R26.2')
assert parts['U1'].findtext('value')=='INA250A2PWR'
check('ARMED','U7.5 U10.2 R38.1')
check('FAULT_N','Q2.3 R31.2 U9.2 U7.1 U6.13 U8.1 U8.2 U8.13 U8.14')
check('RAMP','R38.2 R39.1 C40.1 U8.4 U8.6')
check('REF40','R32.2 R33.1 U8.8 U8.10')
check('CUT_MON','U8.9 R34.2 R35.1 C41.1')
check('DR_IN','R34.1 J4.2')
assert not {'F3','F4'} & set(parts)
for ref in ['U11','U12']:
    assert sorted(int(pad.GetNumber()) for pad in fps[ref].Pads())==[1,1,2,3,4,4,5,6,7,7,8,9,10,10]
check('DRIVE','L3.2 U11.5 U12.5 R52.1 C48.1 C49.1')
check('EF_OV','R52.2 R53.1 U11.2 U12.2')
check('EF_EN','R50.2 R51.1 U11.1 U11.4 U12.1 U12.4')
check('PERMIT','R50.1 U10.4 R22.1')
check('GND','R51.2 R53.2 U11.8 U12.8 D4.2 D5.2 C44.2 C45.2 C46.2 C47.2 C48.2 C49.2 R46.2 R47.2')
check('NC','U11.7 U12.7')
check('L_PWR','U11.6 R48.1 D4.1 C46.1 J5.2')
check('R_PWR','U12.6 R49.1 D5.1 C47.1 J6.2')
check('L_PG','U11.3 R48.2 R40.1')
check('R_PG','U12.3 R49.2 R43.1')
check('L_TMR','U11.10 C44.1')
check('R_TMR','U12.10 C45.1')
check('L_ILM','U11.9 R46.1')
check('R_ILM','U12.9 R47.1')
check('L_MON','R40.2 R41.1 R42.2 U8.5')
check('R_MON','R43.2 R44.1 R45.2 U8.7')
check('PI_MON','U8.11 R36.2 R37.1')
check('PI_RAW','U6.1 U6.5 U6.8 C35.1 C26.1 R26.1 L2.2 C13.1 C14.1')
check('COMP','U6.4 R12.1 R26.2')
check('FB2','U3.10 R12.2 R13.1 C26.2')
check('ILIM','R27.1 U6.16')
check('PI_OUT','U6.12 J3.1 C42.1 C43.1 R36.1')
check('NC','U6.2 U6.3 U6.9 U6.10 U6.11 U6.15 J3.2 J3.3 U7.6 U7.8 U7.9')
check('GND','U6.6 U6.7 U6.14 U6.17 R27.2 U7.7 U7.11 U7.12 U8.12 U9.1 U10.3 J1.5 J1.6')
check('FC_5V3','R24.1 U7.2 U7.4 U7.10 U7.13 U7.14 U8.3 U9.3 U10.5 R31.1 R32.1 R42.1 R45.1 F1.2 J1.1 J1.2')
with open('../rev-f/pins.csv',encoding='utf8') as fd:
    mating={r+'.'+i:n for r,i,n in list(csv.reader(fd))[1:] if r.startswith('J')}
assert mating=={k:v for k,v in pads.items() if k.startswith('J')}
assert 'F2' not in parts
print('Matched Rev F connector pads:',len(mating))
check('PD_SCL','U5.6 J9.4')
check('PD_SDA','U5.7 J9.3')
check('ALERT_N','U5.8 R21.2 TP1.1')
check('BUS_ALL','J4.1 U3.1 U3.16')
check('DR_IN','J4.2 U4.8')
check('I_SENSE','J1.3')
check('V_SENSE','J1.4')
assert set(pads[a] for a in pads if a.startswith('J2.'))=={'GND','CC1','CC2','VBUS','NC'}
vias=[t for t in b.GetTracks() if isinstance(t,p.PCB_VIA)]
near=[]
for v in vias:
    x,y=v.GetPosition().x,v.GetPosition().y
    for r,n,bb in holes:
        distance=(max(bb.GetLeft()-x,x-bb.GetRight(),0)**2+max(bb.GetTop()-y,y-bb.GetBottom(),0)**2)**.5/1e6
        if distance<.20:
            near.append((r,n,round(x/1e6-100,4),round(y/1e6-75,4),round(distance,4)))
print('via drill to mask bounding box, center gap below 0.20 mm',near)
assert not near,near
assert not any(f.IsFlipped() for f in b.GetFootprints())
assert len(mating)==49
assert all(x in parts for x in ('C34','R26','R27','U6','U7','U8','U9','U10'))
legacy=json.loads(Path('../rev-f/audit.json').read_bytes())
for x in ['Power.kicad_pcb','Power.kicad_sch','pins.csv']:
    assert legacy['source'][x]==digest('../rev-f/'+x),x
table('bom.csv',[['MPN','Footprint','Qty','Designators']]+[[m,f,len(a),' '.join(a)] for (m,f),a in sorted(bom.items())])
table('placement.csv',places)
table('pins.csv',[['Ref','Pin','Net']]+[[*a.split('.'),n] for a,n in sorted(pads.items())])
summary=dict(source={s:digest(s) for s in ['Power.kicad_pcb','Power.kicad_sch','Power.kicad_pro','Power.kicad_dru','../rev-f/Power.kicad_pcb','erc.rpt','drc.rpt','bom.csv','pins.csv','placement.csv','build.py','input.py','routes.py','layout.py','circuit.py','verify.py','screen.py','interlock.py','copper.py','../rev-f/pins.csv','breakers.py','RollerBoard.pretty/RPW0010A.kicad_mod','budget.py','review.py','guard.py','screen.json','guard.json','budget.json','loads.csv','scenarios.csv','pi-window.csv','fault-sequences.csv','RollerBoard.pretty/ST4531.kicad_mod','E04.kicad_sym','RollerBoard.pretty/USB1130.kicad_mod','RollerBoard.pretty/PWP0016J.kicad_mod','../Monitor.kicad_sch','RollerPower.kicad_sym','../RollerPower.kicad_sym','fp-lib-table','sym-lib-table','../../hub-r09/power-budget.json','../../hub-r09/pins.csv']},
    unchanged_connector_pins=len(mating),population=len(places)-1,added_placements=len(places)-1-legacy['population'],unique=len(bom),via_count=len(vias),via_screen=near,pins=len(pads),layers=4,mm=[86,56],release=False)
Path('audit.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8')
print(len(places)-1,len(bom),len(vias),len(pads))
