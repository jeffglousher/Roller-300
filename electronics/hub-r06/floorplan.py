"""Reproduce the archived outline in a new file. Never overwrite the R06 project."""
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
src = (HERE.parent / 'pi-sensing-r05/RollerPi.kicad_pcb').read_text('utf8')
src, n = re.subn(r'\n\t\(gr_(?:arc|line)\n.*?\n\t\)', '', src, flags=re.S)
assert n == 8
with tempfile.TemporaryDirectory(dir=HERE) as d:
    file = Path(d) / 'Hub.kicad_pcb'
    file.write_text(src, encoding='utf8')
    b = p.LoadBoard(str(file))

mm = p.FromMM
def point(x, y):
    # x forward, y to robot left. Retain the R05 KiCad / S31 transform.
    return p.VECTOR2I(mm(157 + y), mm(77 + x))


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


def hole(x,y):
    s = p.PCB_SHAPE(b)
    s.SetLayer(p.Edge_Cuts)
    s.SetShape(p.SHAPE_T_CIRCLE)
    s.SetCenter(point(x,y))
    s.SetEnd(point(x+1.5,y))
    s.SetWidth(mm(.05))
    b.Add(s)


outline([(-7,-57,3),(-7,8,3),(36,8,3),(36,41,3),(80,41,3),(80,-57,3)])
outline([(52,-11,2),(72,-11,2),(72,11,2),(52,11,2)])
for y in [-53.5,4.5]:
    hole(19.5,y)
for x in [43,73]:
    for y in [-29,29]:
        hole(x,y)
for d in b.GetDrawings():
    if hasattr(d,'GetText') and 'R05' in d.GetText():
        d.SetText('ROLLER 300   /   R06')
label(23,-24.5,'PI   /   SENSOR HUB',2.0)
label(28,-24.5,'MECHANICAL STUDY    +    DO NOT FAB',1.1)
label(46,0,'THERMAL LEAD',1.35)
label(77,0,'FORWARD   /   ToF',1.25)
label(63,-40,'LIGHT  R',1.3)
label(63,29,'LIGHT  L',1.3)
for x,y in [(77,-36),(77,36),(67,-36),(67,36)]:
    pts=[(x-1.5,y-2),(x+1.5,y-2),(x+1.5,y+2),(x-1.5,y+2)]
    for a,c in zip(pts[-1:]+pts[:-1],pts):
        shape(a,c,layer=p.Dwgs_User)
p.ZONE_FILLER(b).Fill(b.Zones())
p.SaveBoard(str(output),b)
