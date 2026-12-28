"""Build R09 from the checked R08 copper. Keep the USB dock, rear crossover and lighting geometry."""
from design import *
import pcbnew as p,os,sys,math,subprocess,hashlib
mm=p.FromMM
def pt(x,y):return p.VECTOR2I(mm(x+89.5),mm(y+67))
def xy(v):return (round(p.ToMM(v.x)-89.5,5),round(p.ToMM(v.y)-67,5))

prev=here.parent/'hub-r08'
src=prev/'Hub.kicad_pcb'
assert hashlib.sha256(src.read_bytes()).hexdigest()==json.loads((prev/'checks.json').read_bytes())['source'][src.name]
tmp=Path(os.environ['TEMP'])/'roller-8ac3-r09'
tmp.mkdir(exist_ok=True)
shutil.copyfile(src,tmp/'base.kicad_pcb')
shutil.copyfile(here/'Hub.kicad_pro',tmp/'base.kicad_pro')
b=p.LoadBoard(str(tmp/'base.kicad_pcb'))
def net(n):
    obj=b.FindNet('/'+n)
    assert obj,n
    return obj
def place(ref,u,v,angle):
    f=b.FindFootprintByReference(ref)
    if ref=='J1':
        f.Flip(f.GetPosition(),p.FLIP_DIRECTION_LEFT_RIGHT)
        f.SetValue('Pi Zero 2 W   /   inverted on top')
    f.SetPosition(pt(u,v));f.SetOrientationDegrees(angle)
    assert f.GetLayer()==p.F_Cu
place('J1',67.13,7.77,-90)
place('J4',80.7,21.8,90)
place('J2',80.8,46,90)
place('R19',76.5,10.9,90)
for r in ['J8','C10','R20','R23']:place(r,*parts[r][3:6])
place('R7',39.95,11,180)
place('R5',60.5,12,0)
place('R6',60.5,14,0)
for item in list(b.GetDrawings()):
    if hasattr(item,'GetText'):
        s=item.GetText()
        if s in ['J8  OTG','1','PIX   TELEM2','TOF A','PI BELOW     PIXRACER ABOVE','SD    <     HEADER THIS SIDE     >    CSI','SINGLE SMT FACE','3V3','Q2'] or 'ROLLER 300' in s:
            b.Delete(item)
    elif item.GetShape()==p.SHAPE_T_CIRCLE and xy(item.GetCenter())==(27.75,37.75):
        item.Move(p.VECTOR2I(mm(16.25),0))
def silk(x,y,s,h=.92):
    t=p.PCB_TEXT(b);t.SetText(s);t.SetLayer(p.F_SilkS);t.SetTextSize(p.VECTOR2I(mm(h),mm(h)));t.SetTextThickness(mm(.15));t.SetPosition(pt(x,y));b.Add(t)

for x,y,s in [(43,33,'ROLLER 300    /    R09'),(43,44,'ALL PARTS TOP'),(43,48,'PI FACE DOWN    /    SD RIGHT'),(67.13,10.1,'1'),(17.7,38.5,'J8 OTG'),(81,29,'T2'),(80.8,51.8,'TOF'),(75,48,'Q2')]:
    silk(x,y,s)
jobs=(here/'links.txt').read_text().strip().splitlines()
rebuild={j.split()[0] for j in jobs}-{'GND'}
for t in list(b.GetTracks()):
    x,y=xy(t.GetStart());u,v=xy(t.GetEnd())
    n=t.GetNetname().lstrip('/')
    if n in ('DP','DM') and min(y,v)<49: b.Delete(t)
    elif n=='GND' and 37<y<47 and 6.4<x<12:b.Delete(t)
    elif n in rebuild or (n=='GND' and (x,y) in [(23.13,17.24),(60.3,12.7)]) or (n=='SYS_5V' and min(y,v)<18.35):
        b.Delete(t)
def via(n,x,y):
    t=p.PCB_VIA(b);t.SetPosition(pt(x,y));t.SetWidth(mm(.55));t.SetDrill(mm(.3));t.SetViaType(p.VIATYPE_THROUGH);t.SetLayerPair(p.F_Cu,p.B_Cu);t.SetNet(net(n));b.Add(t)
def track(n,w,pts,l=0):
    for a,c in zip(pts,pts[1:]):
        if a==c:continue
        t=p.PCB_TRACK(b);t.SetLayer(p.B_Cu if l else p.F_Cu);t.SetWidth(mm(w));t.SetStart(pt(*a));t.SetEnd(pt(*c));t.SetNet(net(n));b.Add(t)

track('DP',.2,[(9.90,39.225),(9.90,44.90),(42.75,77.75)])
track('DM',.2,[(10.55,39.225),(10.55,44.98),(43.25,77.68)])
def dump(path):
    rows=[]
    def emit(*r):rows.append(' '.join(map(str,r)))
    for f in b.GetFootprints():
        ref=f.GetReference()
        for d in f.Pads():
            pin=d.GetNumber();n=d.GetNetname().lstrip('/') or '_'
            if not pin: 
                if d.GetAttribute()==p.PAD_ATTRIB_SMD and ref not in ('J2','J4'):continue
            x,y=xy(d.GetPosition());w,h=p.ToMM(d.GetSize())
            if round(d.GetOrientationDegrees())%180:w,h=h,w
            emit('P',n,ref+'.'+(pin or '_'),x,y,w,h,int(d.GetDrillSize().x>0))
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA':emit('V',t.GetNetname().lstrip('/'),*xy(t.GetPosition()),p.ToMM(t.GetWidth(p.F_Cu)))
        else:emit('T',t.GetNetname().lstrip('/'),*xy(t.GetStart()),*xy(t.GetEnd()),p.ToMM(t.GetWidth()),int(t.GetLayer()==p.B_Cu))
    for d in b.GetDrawings():
        if d.GetLayer()==p.Edge_Cuts and d.GetShape()==p.SHAPE_T_CIRCLE:emit('H',*xy(d.GetCenter()),p.ToMM(d.GetRadius()))
    path.write_text('\n'.join(rows)+'\n')
tmp=Path(os.environ['TEMP'])/'roller-8ac3-r09'
dump(tmp/'layout.txt')
if '--route' in sys.argv:
    subprocess.run([tmp/'paths.exe',tmp/'layout.txt',tmp/'paths.txt',here/'links.txt'],check=True)
    for line in (tmp/'paths.txt').read_text().splitlines():
        cmd,n,*rest=line.split()
        if cmd=='V':via(n,*map(float,rest))
        else:track(n,float(rest[1]),[tuple(map(float,i.split(','))) for i in rest[2:]],int(rest[0]))
p.ZONE_FILLER(b).Fill(b.Zones())
p.SaveBoard(str(here/'Hub.kicad_pcb'),b)

