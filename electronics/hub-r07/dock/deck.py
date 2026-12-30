"""Reproduce the R07 reservation study in a new file. Never overwrite the R06 project."""
import argparse
from pathlib import Path
import math
import re
import pcbnew as p
import tempfile

HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('output', type=Path, help='New scratch .kicad_pcb file')
output = parser.parse_args().output.resolve()
if output.exists() or output == HERE / 'Hub.kicad_pcb' or output.suffix != '.kicad_pcb':
    parser.error('Choose a new scratch .kicad_pcb path')
source=(HERE.parents[1]/'hub-r06/Hub.kicad_pcb').read_text('utf8')
def retain(m):
    text=m.group(0)
    if 'gr_text' not in text or any(k in text for k in ('MECHANICAL STUDY','FORWARD   /   ToF','LIGHT  L','LIGHT  R','THERMAL LEAD','PI   /   SENSOR HUB')):
        return ''
    return text.replace('R06','R07')
source=re.sub(r'\n\t\(gr_.*?\n\t\)',retain,source,flags=re.S)
with tempfile.TemporaryDirectory() as tmp:
    file=Path(tmp)/'Hub.kicad_pcb'
    file.write_text(source,encoding='utf8')
    b=p.LoadBoard(str(file))

mm = p.FromMM
def point(x, y):
    # x forward, y to robot left. Internal Pi edge is X0, Y -32.5.
    return p.VECTOR2I(mm(132.5 + y), mm(70 + x))


def shape(start, end, middle=None, layer=p.Edge_Cuts):
    s = p.PCB_SHAPE(b)
    s.SetLayer(layer)
    s.SetWidth(mm(0.05 if layer == p.Edge_Cuts else 0.15))
    if middle:
        s.SetShape(p.SHAPE_T_ARC)
        s.SetArcGeometry(point(*start), point(*middle), point(*end))
    else:
        s.SetShape(p.SHAPE_T_SEGMENT)
        s.SetStart(point(*start))
        s.SetEnd(point(*end))
    b.Add(s)


def outline(corners):
    arcs = []
    for i,(x,y,r) in enumerate(corners):
        def side(other):
            u,v = other[0]-x,other[1]-y
            return (u/math.hypot(u,v),v/math.hypot(u,v))
        a,c = side(corners[i-1]),side(corners[(i+1)%len(corners)])
        t = r*(1-math.sqrt(.5))
        arcs.append(((x+r*a[0],y+r*a[1]),(x+r*c[0],y+r*c[1]),
                     (x+t*(a[0]+c[0]),y+t*(a[1]+c[1]))))
    for i,(a,c,m) in enumerate(arcs):
        shape(arcs[i-1][1],a)
        shape(a,c,m)


def label(x,y,s,size=1.25):
    txt = p.PCB_TEXT(b)
    txt.SetText(s)
    txt.SetLayer(p.F_SilkS)
    txt.SetTextSize(p.VECTOR2I(mm(size), mm(size)))
    txt.SetTextThickness(mm(.19))
    txt.SetPosition(point(x,y))
    b.Add(txt)


def hole(x,y,r=1.5):
    s = p.PCB_SHAPE(b)
    s.SetLayer(p.Edge_Cuts)
    s.SetShape(p.SHAPE_T_CIRCLE)
    s.SetCenter(point(x,y))
    s.SetEnd(point(x+r,y))
    s.SetWidth(mm(.05))
    b.Add(s)



# The thermal dock needs a continuous deck. Route the Pi cable through a side notch before stacking.
outline([(-3,-43,3),(-3,43,3),(92,43,3),(92,-43,3),(26,-43,1),(26,-36,2),(19,-36,2),(19,-43,1)])
for side in (-1,1):
    for x in (73,87):
        hole(x,14*side,1.45)
    hole(26.5,29*side)
    for x in (31,70):
        hole(x,38*side,1.65)
    for x in (34.75,65.25):
        hole(x,15.25*side,1.7)
def reserve(cx,cy,w,h):
    pts=[(cx+i*w/2,cy+j*h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for a,c in zip(pts[-1:]+pts[:-1],pts):
        shape(a,c,layer=p.Dwgs_User)
for side in (-1,1):
    reserve(90,side*29,4,4)
    reserve(6,side*38.5,8,5)
    for x in (61,81):
        reserve(x,side*22,4,4)
    label(86,side*29,'FWD',1)
    label(14,side*38.5,'RPM ?',1)
    for x in (61,81):
        label(x,side*27,'DOWN',1)
reserve(50,0,36.6,36.6)
reserve(81.5,0,8,14)
reserve(39,-30,12,10)
reserve(52,-36,8,7)
label(81.5,0,'J7 C',1.0)
label(39,-30,'J8 OTG',1.0)
label(52,-36,'U7',1.0)
label(42,0,'R07   /   DOCK',2.2)
label(49,0,'PI + PIXRACER',1.4)
label(55,0,'FIT STUDY    /    NO FAB',1.2)
label(61,0,'30.5',1.2)
filler=p.ZONE_FILLER(b)
filler.Fill(b.Zones())
p.SaveBoard(str(output),b)
