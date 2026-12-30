"""KiCad 10. Apply the top assembly to an in-memory R07 board, preserving the datum."""
from design import *
from schematic import root
import pcbnew as p,os,sys,math,subprocess
mm=p.FromMM
def pt(x,y):return p.VECTOR2I(mm(x+89.5),mm(y+67))
def xy(v):return (round(p.ToMM(v.x)-89.5,5),round(p.ToMM(v.y)-67,5))
def fetch(fp):
    lib,nm=fp.split(':')
    path=(here if lib=='Roller' else Path(os.environ['KICAD10_FOOTPRINT_DIR']))/(lib+'.pretty')
    return p.FootprintLoad(str(path),nm)
loaded={ref:fetch(v[2]) for ref,v in parts.items()}
tmp=Path(os.environ['TEMP'])/'roller-8ac3-r08'
tmp.mkdir(exist_ok=True)
def drop(m):
    d=m.group()
    if '"Dwgs.User"' in d or re.search(r'gr_text "(FWD|DOWN|RPM |J7 |J8 |U7|R07   |PI \+ |FIT STUDY|30.5)',d):return ''
    return d.replace('R07','R08')
(tmp/'base.kicad_pcb').write_text(re.sub(r'\n\t\(gr_.*?\n\t\)',drop,read('dock/Dock.kicad_pcb'),flags=re.S),'utf8')
shutil.copyfile(here/'Hub.kicad_pro',tmp/'base.kicad_pro')
b=p.LoadBoard(str(tmp/'base.kicad_pcb'))
b.SetCopperLayerCount(4)
def net(n):
    name='/'+n if not n.startswith('unconnected-') else n
    obj=b.FindNet(name)
    if not obj:
        obj=p.NETINFO_ITEM(b,name)
        b.Add(obj)
    return obj
def pad(ref,num):
    return b.FindFootprintByReference(ref).FindPadByNumber(str(num))
for i,n in ios.items():pad('J1',i).SetNet(net(n))
def silk(x,y,s,h=.92):
    t=p.PCB_TEXT(b);t.SetText(s);t.SetLayer(p.F_SilkS);t.SetTextSize(p.VECTOR2I(mm(h),mm(h)));t.SetTextThickness(mm(.15));t.SetPosition(pt(x,y));b.Add(t)
for x,y,s in [(43,36,'ROLLER 300     /     R08'),(43,42,'PI BELOW     PIXRACER ABOVE'),(43,48,'SINGLE SMT FACE'),(43,54,'PWM 0   FWD     PWM 1   FLOOR'),(43,60,'ENGINEERING SAMPLE'),(43,90,'J7    THERMAL    OUT'),(14,38,'J8  OTG'),(8,60,'USB HOST'),(65,48,'Q1'),(76,48,'Q2'),(4.5,4,'L RPM'),(81.5,4,'R RPM')]:
    silk(x,y,s)
def cut(x,y):
    v=[(x-.6,y-1.15),(x+.6,y-1.15),(x+1.05,y-.7),(x+1.05,y+.7),(x+.6,y+1.15),(x-.6,y+1.15),(x-1.05,y+.7),(x-1.05,y-.7)]
    for j,(a,c) in enumerate(zip(v,v[1:]+v[:1])):
        d=p.PCB_SHAPE(b);d.SetLayer(p.Edge_Cuts);d.SetWidth(mm(.05))
        if j%2:
            m=pt(x+math.copysign(.6+.45/math.sqrt(2),a[0]-x),y+math.copysign(.7+.45/math.sqrt(2),a[1]-y))
            d.SetShape(p.SHAPE_T_ARC);d.SetArcGeometry(pt(*a),m,pt(*c))
        else:d.SetShape(p.SHAPE_T_SEGMENT);d.SetStart(pt(*a));d.SetEnd(pt(*c))
        b.Add(d)
for ref,(val,mpn,fp,x,y,angle,links,dnp) in parts.items():
    lib,nm=fp.split(':')
    path=(here if lib=='Roller' else Path(os.environ['KICAD10_FOOTPRINT_DIR']))/(lib+'.pretty')
    f=loaded[ref]
    f.SetFPID(p.LIB_ID(lib,nm));f.SetReference(ref);f.SetValue(val);f.SetDNP(dnp)
    field=p.PCB_FIELD(f,p.FIELD_T_USER,'MPN');field.SetText(mpn);field.SetVisible(False);f.Add(field)
    f.SetPath(p.KIID_PATH('/'+root+'/'+uid(ref)))
    f.Reference().SetVisible(False);f.Value().SetVisible(False)
    f.SetPosition(pt(x,y));f.SetOrientationDegrees(angle);b.Add(f)
    for d in f.Pads():
        num=d.GetNumber()
        if not num or num=='MP':continue
        func,n=links[num]
        d.SetPinFunction(func);d.SetPinType('open_collector' if func=='FAULT_N' else 'passive')
        if n=='NC':n=f'unconnected-({ref}-{func}-Pad{num})'
        d.SetNet(net(n))
    if nm=='Floor':cut(x,y);silk(x,y-2.65,ref+' DOWN')
    if nm=='Front':silk(x,y-2.35,ref+' FWD')
for layer,n in [(p.In1_Cu,'GND'),(p.In2_Cu,'SYS_5V')]:
    z=p.ZONE(b);z.SetLayer(layer);z.SetNet(net(n));z.SetLocalClearance(mm(.23));z.SetMinThickness(mm(.16))
    z.SetPadConnection(p.ZONE_CONNECTION_FULL)
    poly=p.SHAPE_LINE_CHAIN()
    for x,y in [(0,0),(86,0),(86,95),(0,95)]:poly.Append(pt(x,y))
    poly.SetClosed(True);z.AddPolygon(poly)
    b.Add(z)
def via(n,x,y):
    t=p.PCB_VIA(b);t.SetPosition(pt(x,y));t.SetWidth(mm(.55));t.SetDrill(mm(.3));t.SetViaType(p.VIATYPE_THROUGH);t.SetLayerPair(p.F_Cu,p.B_Cu);t.SetNet(net(n));b.Add(t)
def track(n,w,pts,l=0):
    for a,c in zip(pts,pts[1:]):
        if a==c:continue
        t=p.PCB_TRACK(b);t.SetLayer(p.B_Cu if l else p.F_Cu);t.SetWidth(mm(w));t.SetStart(pt(*a));t.SetEnd(pt(*c));t.SetNet(net(n));b.Add(t)
track('DP',.2,[(13,42.825),(13,48),(42.75,77.75),(42.75,79.2),(42.75,83.07),(42.75,84.25),(43.25,84.75),(43.25,85.93)])
track('DM',.2,[(13.65,42.825),(13.65,48.08),(43.25,77.68),(43.25,80.9),(43.25,83.07),(43.25,83.92),(43.5,84.17)])
track('DM',.2,[(42.5,84.83),(42.75,85.08),(42.75,85.93)])
via('DM',43.5,84.17);via('DM',42.5,84.83)
track('DM',.2,[(43.5,84.17),(43.16,84.17),(42.5,84.83)],1)
for x in (40.25,45.75):
    for y in (83.07,85.93):track('GND',.25,[(x,y),(39 if x<43 else 47,y)])
track('GND',.2,[(9.4,55.75),(7.75,55.75),(7.75,56.9),(7.25,56.9)])
for x,a in [(41.75,41.05),(44.25,44.95)]:
    via('CAM_5V',a,83.15)
    track('CAM_5V',.24,[(x,85.93),(x,83.15),(a,83.15)])
track('CAM_5V',.45,[(41.05,83.15),(44.95,83.15)],1)
track('CAM_5V',.25,[(9.4,54.75),(10.1,54.75),(10.35,54.5),(10.1,54.25),(9.4,54.25)])
via('CAM_5V',10.7,54.5);track('CAM_5V',.4,[(10.35,54.5),(10.7,54.5)])
track('CAM_5V',.5,[(10.7,54.5),(10.7,56.5),(20.3,66.1),(22.2,66.1),(36.8,80.7),(38,80.7),(39.3,82),(39.9,82),(41.05,83.15)],1)
track('CAM_5V',.35,[(41.05,83.15),(41.05,82.4),(40.65,82),(38,82),(36.05,83.95),(36,83.95)])
def dump(path):
    rows=[]
    def emit(*r):rows.append(' '.join(map(str,r)))
    for f in b.GetFootprints():
        ref=f.GetReference()
        for d in f.Pads():
            pin=d.GetNumber();n=d.GetNetname().lstrip('/') or '_'
            if not pin: 
                if d.GetAttribute()==p.PAD_ATTRIB_SMD:continue
            x,y=xy(d.GetPosition());w,h=p.ToMM(d.GetSize())
            if round(d.GetOrientationDegrees())%180:w,h=h,w
            emit('P',n,ref+'.'+(pin or '_'),x,y,w,h,int(d.GetDrillSize().x>0))
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA':emit('V',t.GetNetname().lstrip('/'),*xy(t.GetPosition()),p.ToMM(t.GetWidth(p.F_Cu)))
        else:emit('T',t.GetNetname().lstrip('/'),*xy(t.GetStart()),*xy(t.GetEnd()),p.ToMM(t.GetWidth()),int(t.GetLayer()==p.B_Cu))
    for d in b.GetDrawings():
        if d.GetLayer()==p.Edge_Cuts and d.GetShape()==p.SHAPE_T_CIRCLE:emit('H',*xy(d.GetCenter()),p.ToMM(d.GetRadius()))
    path.write_text('\n'.join(rows)+'\n')
tmp=Path(os.environ['TEMP'])/'roller-8ac3-r08'
dump(tmp/'layout.txt')
if '--route' in sys.argv:
    subprocess.run([tmp/'paths.exe',tmp/'layout.txt',tmp/'paths.txt',here/'links.txt'],check=True)
    for line in (tmp/'paths.txt').read_text().splitlines():
        cmd,n,*rest=line.split()
        if cmd=='V':via(n,*map(float,rest))
        else:track(n,float(rest[1]),[tuple(map(float,i.split(','))) for i in rest[2:]],int(rest[0]))
p.ZONE_FILLER(b).Fill(b.Zones())
p.SaveBoard(str(here/'Hub.kicad_pcb'),b)
