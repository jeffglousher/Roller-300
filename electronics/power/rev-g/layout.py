"""Power F layout. Run in KiCad 10 Python, after exporting work/n.xml."""
import pcbnew as p, math, sys, os, re
from xml.etree import ElementTree as ET
from circuit import HERE,save,table,uid
from pathlib import Path
import numpy as np
def usb():
    f=Path('RollerBoard.pretty')
    f.mkdir(exist_ok=True)
    s='''(footprint "USB1130" (version 20241229)(generator "roller")(layer "F.Cu")(attr through_hole)
    (descr "GCT USB1130-15-A. 12.99 mm from tails to board edge. Pin 5 = shell.")
    (property "Reference" "REF**"(at 0 -3 0)(layer "F.SilkS")(effects(font(size 1 1)(thickness 0.15))))
    (property "Value" "USB1130"(at 0 5 0)(layer "F.Fab")(effects(font(size 1 1)(thickness 0.15))))
    (fp_rect(start -8.1 -1.8)(end 8.1 13.4)(stroke(width 0.05)(type default))(fill none)(layer "F.CrtYd"))
    (fp_rect(start -6.9 -1.17)(end 6.9 12.99)(stroke(width 0.1)(type default))(fill none)(layer "F.Fab"))
    (fp_line(start -7 -1.4)(end 7 -1.4)(stroke(width 0.15)(type default))(layer "F.SilkS"))
    (fp_line(start -7 4.8)(end -7 12.5)(stroke(width 0.15)(type default))(layer "F.SilkS"))
    (fp_line(start 7 4.8)(end 7 12.5)(stroke(width 0.15)(type default))(layer "F.SilkS"))'''
    for i,x in enumerate([-3.5,-1,1,3.5],1):
        s+=f'(pad "{i}" thru_hole {"rect" if i==1 else "circle"}(at {x} 0)(size 1.62 1.62)(drill 0.92)(layers "*.Cu" "*.Mask"))\n'
    for x in [-6.57,6.57]:
        s+=f'(pad "5" thru_hole circle(at {x} 2.71)(size 3.46 3.46)(drill 2.26)(layers "*.Cu" "*.Mask"))\n'
    # Generic Type A envelope only. Drilling and board datum come from GCT's print.
    s+='(model "$'+'{KICAD10_3DMODEL_DIR}/Connector_USB.3dshapes/USB_A_Molex_67643_Horizontal.step" (offset(xyz -3.5 0 0))(scale(xyz 1 1 1))(rotate(xyz 0 0 0))))'
    save(f/'USB1130.kicad_mod',s)
usb()
ox,oy=100,75
W,H=86,56
mm=p.FromMM
def pt(x,y):return p.VECTOR2I(mm(x+ox),mm(y+oy))
def xy(v):return (round(p.ToMM(v.x)-ox,5),round(p.ToMM(v.y)-oy,5))
F,B=p.F_Cu,p.B_Cu
b=p.BOARD();b.SetCopperLayerCount(4)
fpdir=Path(sys.executable).parents[1]/'share/kicad/footprints'
root=re.search(r'uuid "([^"]+)',Path('Power.kicad_sch').read_text(encoding='utf8'))[1]
tree=ET.parse('work/n.xml')
nets={}; node={};mps={}
for n in tree.findall('./nets/net'):
    name=n.get('name')
    obj=p.NETINFO_ITEM(b,name);b.Add(obj);nets[name.lstrip('/')]=obj
    for pad in n.findall('node'):node[pad.get('ref')+'.'+pad.get('pin')]=obj
P={
'J1':(34,3.45,0),'Q1':(18.7,13,0),'U1':(28,12.5,180),
'C3':(22,7,0),'R1':(21.5,3.5,180),'R2':(17.7,18.2,180),'C1':(17.7,20.3,180),
'R3':(31,19,180),'R4':(27,19,180),'R5':(25,21.5,0),'R6':(25,23.5,0),'C2':(25,25.5,0),
'U2':(20.5,25.3,0),'R7':(16,25.3,-90),'C4':(21,22.5,0),'R8':(20,29,0),'R9':(24.8,29,0),
'U3':(55,27.5,0),'L1':(43,26.8,180),'L2':(67,26.8,0),
'C5':(49,26.55,-90),'C6':(61,26.55,-90),'C7':(56,33.3,0),
'C8':(50,19.9,180),'C9':(60,19.9,0),'C10':(51,23.05,180),'C22':(59,23.05,0),
'C11':(35.7,24.7,180),'C12':(35.7,28.5,180),'C13':(74.3,24.7,0),'C14':(74.3,28.5,0),
'R10':(47,34.5,0),'C25':(47,36.5,0),'R11':(51,34.5,0),
'R12':(63,34.5,180),'C26':(63,36.5,180),'R13':(59,34.5,180),
'F1':(37.175,19.6,90),'J3':(69,12.99,180),
'J4':(5.5,30,0),'U4':(23,42,0),'L3':(35.5,42,0),
'C15':(29,41.65,-90),'C16':(17.5,43,180),'C17':(22,34.5,180),'C18':(28,34.5,0),'C19':(27,37.9,0),
'C20':(42.9,42.6,0),'C21':(42.9,46.6,0),'R14':(25,49,180),'C27':(25,51,180),'R15':(20,49,180),

'J5':(44.46,52,90),'J6':(55.46,52,90),'J7':(42.46,4,90),'J8':(53.46,4,90)}
for i,(x,y) in enumerate([(4,4),(82,4),(4,52),(82,52)],1):
    P['H'+str(i)]=(x,y,0)
from circuit import pos
P.update(pos)

pads={}; bodies={}
def load(r,val,foot,ts=None):
    lib,key=foot.split(':')
    f=p.FootprintLoad(str((HERE if lib=='RollerBoard' else fpdir)/(lib+'.pretty')),key)
    assert f,foot
    for mi,m in enumerate(list(f.Models())):
        if r=='J4':m.m_Filename='$'+'{KIPRJMOD}/../board/models/'+r+'.step'
        if r=='U4':m.m_Filename=m.m_Filename.rsplit('/',1)[0]+'/TI_SO-PowerPAD-8.step'  # body envelope only, retain DDA0008B mask
        if r=='U2':m.m_Filename=m.m_Filename.replace('/DFN-8','/VDFN-8').replace('0.9x1.6','0.9x1.7')
        f.Models()[mi]=m
    f.SetFPID(p.LIB_ID(lib,key));f.SetReference(r);f.SetValue(val)
    if ts:
        path=p.KIID_PATH();path.push_back(p.KIID(root));path.push_back(p.KIID(ts));f.SetPath(path)
    x,y,a=P[r];f.SetOrientationDegrees(a);f.SetPosition(pt(x,y))
    f.Reference().SetVisible(False);f.Value().SetVisible(False)
    b.Add(f);bodies[r]=f
    for pad in f.Pads():
        id=r+'.'+pad.GetNumber()
        if id in node:pad.SetNet(node[id])
        elif pad.GetNumber() and id not in ['J1.MP','J9.MP']:raise ValueError(id)
        if pad.GetNumber():pads[id]=xy(pad.GetPosition())
for co in tree.findall('./components/comp'):
    r=co.get('ref')
    load(r,co.findtext('value'),co.findtext('footprint'),co.findtext('tstamps'))
    mps[r]=co.findtext('fields/field[@name="MPN"]')
    for fld in ['MPN','Datasheet']:
        val=co.findtext(f'fields/field[@name="{fld}"]')
        if val:
            bodies[r].SetField(fld,val);bodies[r].GetField(fld).SetVisible(False)
for i in range(1,5):
    h='H'+str(i)
    load(h,'M3','MountingHole:MountingHole_3.2mm_M3')
    bodies[h].SetAttributes(bodies[h].GetAttributes()|p.FP_BOARD_ONLY|p.FP_EXCLUDE_FROM_BOM|p.FP_EXCLUDE_FROM_POS_FILES)
for i,(x,y) in enumerate([(25.5,3.35),(81.2,26.0),(18.5,52.6)],1):
    h='FID'+str(i)
    P[h]=(x,y,0)
    load(h,'FID','Fiducial:Fiducial_1mm_Mask2mm')
    bodies[h].SetAttributes(bodies[h].GetAttributes()|p.FP_BOARD_ONLY|p.FP_EXCLUDE_FROM_BOM|p.FP_EXCLUDE_FROM_POS_FILES)
assert set(bodies)==set(P),set(bodies)^set(P)
def edge(a,c):
    t=p.PCB_SHAPE(b);t.SetShape(p.SHAPE_T_SEGMENT);t.SetLayer(p.Edge_Cuts);t.SetWidth(mm(.05));t.SetStart(pt(*a));t.SetEnd(pt(*c));b.Add(t)
line=[(2,0),(W-2,0),(W,2),(W,H-2),(W-2,H),(2,H),(0,H-2),(0,2),(2,0)]
for a,c in zip(line,line[1:]):edge(a,c)
def silk(x,y,s,h=1,a=0,layer=p.F_SilkS):
    t=p.PCB_TEXT(b);t.SetText(s);t.SetLayer(layer);t.SetTextSize(p.VECTOR2I(mm(h),mm(h)));t.SetTextThickness(mm(.15));t.SetPosition(pt(x,y));t.SetTextAngleDegrees(a);t.SetMirrored(layer==p.B_SilkS);b.Add(t)
def zone(name,l,coords=None,priority=0):
    t=p.ZONE(b);t.SetLayer(l);t.SetNet(nets[name]);t.SetLocalClearance(mm(.22));t.SetMinThickness(mm(.2));t.SetPadConnection(p.ZONE_CONNECTION_FULL)
    t.SetAssignedPriority(priority)
    shape=t.Outline();shape.NewOutline()
    for x,y in (coords or [(0,0),(W,0),(W,H),(0,H)]):shape.Append(pt(x,y))
    b.Add(t)
for lay in (F,p.In1_Cu,B):zone('GND',lay)
zone('BUS_ALL',p.In2_Cu)
tracks=[];vias=[]
def point(a):return pads[a] if isinstance(a,str) else a
def tr(n,width,*ps,l=F):
    obj=nets[n] if isinstance(n,str) else n
    for s in ps:
        if isinstance(s,str):assert node[s].GetNetname()==obj.GetNetname(),(s,obj.GetNetname())
    for a,c in zip(ps,ps[1:]):
        a,c=point(a),point(c)
        if a==c:continue
        t=p.PCB_TRACK(b);t.SetWidth(mm(width));t.SetLayer(l);t.SetStart(pt(*a));t.SetEnd(pt(*c));t.SetNet(obj);b.Add(t)
        tracks.append((obj.GetNetname(),l,width,a,c))
def via(n,x,y):
    t=p.PCB_VIA(b);t.SetPosition(pt(x,y));t.SetWidth(mm(.60));t.SetDrill(mm(.30));t.SetViaType(p.VIATYPE_THROUGH);t.SetLayerPair(F,B);t.SetNet(nets[n] if isinstance(n,str) else n);b.Add(t);vias.append((n,x,y))
def stitch(n,*ls):
    for x,y in ls:via(n,x,y)
def rect(n,x,y,u,v,l=F):
    zone(n,l,[(x,y),(u,y),(u,v),(x,v)],10)
if 'pads' in sys.argv:
    import json
    save('work/pads.json',json.dumps(pads,indent=2))
    for r in P:print(r,' '.join(str(k.split('.')[1])+':'+str(v) for k,v in pads.items() if k.startswith(r+'.')))
    sys.exit()
exec(Path('copper.py').read_text(encoding='utf8'))
p.ZONE_FILLER(b).Fill(b.Zones())
p.SaveBoard(str(HERE/'Power.kicad_pcb'),b)
print('Parts, segments, vias',len(mps),len(tracks),len(vias))
