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
old=p.LoadBoard('../board/Power.kicad_pcb')
tree=ET.parse('work/n.xml')
parts={c.get('ref'):c for c in tree.findall('./components/comp')}
fps={f.GetReference():f for f in b.GetFootprints()}
assert set(fps)==set(parts)|{'H1','H2','H3','H4'}
assert b.GetCopperLayerCount()==4
for r in old.GetFootprints():
    if r.GetReference() in ['J2','Q1']:continue
    f=fps[r.GetReference()]
    assert f.GetPosition()==r.GetPosition() and r.GetOrientationDegrees()==f.GetOrientationDegrees()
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
check('DRV_ENABLE','Q2.3 R22.2 R23.1 C34.1 U4.1')
check('RUN_CMD','J10.1 R24.1 R22.1')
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
table('bom.csv',[['MPN','Footprint','Qty','Designators']]+[[m,f,len(a),' '.join(a)] for (m,f),a in sorted(bom.items())])
table('placement.csv',places)
table('pins.csv',[['Ref','Pin','Net']]+[[*a.split('.'),n] for a,n in sorted(pads.items())])
summary=dict(source={s:digest(s) for s in ['Power.kicad_pcb','Power.kicad_sch','Power.kicad_pro','Power.kicad_dru','../board/Power.kicad_pcb','erc.rpt','drc.rpt','bom.csv','pins.csv','placement.csv','build.py','input.py','routes.py']},
    population=len(places)-1,unique=len(bom),via_count=len(vias),via_screen=near,pins=len(pads),layers=4,mm=[86,56],release=False)
Path('audit.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8')
print(len(places)-1,len(bom),len(vias),len(pads))
