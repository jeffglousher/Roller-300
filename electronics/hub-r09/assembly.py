"""Replay our R07 cassette in an isolated Limo process with the R09 board and revised optics."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'hub-r07/dock'))
def replace(src,a,b):
    assert a in src,a
    return src.replace(a,b)
if sys.argv[1]=='capture':
    import snap
    snap.run(HERE/sys.argv[2],'assembly.json',{4:'assembled',11:'exploded',12:'wiring',13:'bridge'})
    raise SystemExit
source=(HERE.parent/'hub-r07/dock/cradle.py').read_text('utf8')
for a,b in [
    ("HERE.parents[1]/'hub-r06'","HERE.parent/'hub-r06'"),
    ('HERE/"cradle.py",HERE/"Dock.kicad_pcb",HERE/"Hub.step",HERE/"deck.py"', 'HERE/"assembly.py",HERE/"Hub.kicad_pcb",HERE/"Hub.step",HERE/"layout.py",HERE.parent/"hub-r07/dock/cradle.py"'),
    ('R07 carrier','R09 carrier'),
    ('    a.combine_many(bottom,cut,', '''    for x in (18.05,47.95):
        for y in (-19,19):
            cut.append(a.box(f"Head pocket {x} {y}",[x-6.5,y-6.5,147],[13,13,2.8]))
    a.combine_many(bottom,cut,'''),
    ('ROOT/"design/modular-preload/M4/desktop.json"', 'ROOT/"design/roller-coupon/M5/views.json"'),
    ('z=172.5','z=177.1'),
    ('[88,y-2,171],[4,4,4]','[89.75,y-1.5,176.6],[2,3,1]'),
    ('92,95.15,19,4.2,1.25,y,172.5','92.12,95.15,19,4.2,1.25,y,177.1'),
    ('[x-2,y-2,173],[4,4,2]','[x-.8,y-1.6,176.6],[1.6,3.2,.25]'),
    ('post(f"Rod {x} {y}",6.4,x,y,147.95,173,light)','box(f"Emitter {x} {y}",[x-.8,y-.7,175.8],[1.6,1.4,.8],light)\n            post(f"Rod {x} {y}",6.4,x,y,147.95,174.6,light)'),
    ('m.add("Guide "+str(side),foot,teal)', '''a.combine(foot,a.box("LED nose relief "+str(side),[88,29*side-3.5,176],[4,7,2.6]),"cut")
        a.combine(foot,a.box("LED floor relief "+str(side),[78.5,22*side-3.5,176],[5,7,2.3]),"cut")
        a.combine(foot,a.box("Edge resistor relief "+str(side),[69,33*side-3,176],[3,6,2.2]),"cut")
        m.add("Guide "+str(side),foot,teal)'''),
    ('[50,-37.5,176.6],[4,3,1.1]', '[50,-36.5,176.6],[4,3,1.1]'),
    ('[34,-33,176.6],[10,6,6.7]','[32.4,-37.35,176.6],[6,8.5,6.7]'),
    ('[33,-34,183.3],[12,8,17]','[31.4,-39.1,183.3],[8,12,17]'),
    ('print("Optics finished",flush=True)','''box("Pi socket",[.96,-25.4,166.5],[5.08,50.8,8.5],black)
    from design import parts
    for ref,(val,mpn,fp,u,v,rot,pins,dnp) in parts.items():
        if ref in ("J7","J8","U7") or ref in ["D"+str(i) for i in range(1,7)] or dnp:continue
        dx,dy,dz={"R":(.8,1.6,.5),"C":(1.25,2,1.25),"D":(.6,1,.5),"Q":(3,2.95,1.3),"U":(3,2.95,1.3)}[ref[0]]
        if ref=="C13":dx,dy,dz=4.3,7.3,2
        if ref=="C10":dx,dy,dz=.8,1.6,.8
        if rot%180:dx,dy=dy,dx
        box(ref,[v-3-dx/2,u-43-dy/2,176.6],[dx,dy,dz],edge)
    print("Optics finished",flush=True)'''),
    ('c.call("recall_named_view",dict(name="01 Installed"))','''opt=[i for k,i in ids.items() if k.startswith(("Front LED","Down LED","Emitter","Rod ","Diffuser","PCB","USB C ","Q1","Q2"))]
        view(c,"10 Lighting",opt,[166,-91,70],[46,0,164])
        c.call("recall_named_view",dict(name="01 Installed"))''')]:
    source=replace(source,a,b)
# R09. Roll the Pi about the X axis and clear its USB boots with an offset bridge.
for old,new in [
    ('[36,43,182]','[36,43,196.5]'),
    ('-span/2,185]','-span/2,199.5]'),
    ('x,y,184,188)','x,y,198,202)'),
    ('6.4,x,y,176.6,185,edge)', '6.4,x,y,193.5,199.5,edge)'),
    ('[38,-11,186.6]','[38,-11,201.1]'),
    ('[35,-10,180.5]','[35,-10,195]'),
    ('[39.5,18,187]','[39.5,18,201.5]'),
    ('[52,-32.3,186.6]','[52,-32.3,201.1]'),
    ('[20.7,1,180.5]','[20.7,1,195]'),
    ('box("Pi",[0,-32.5,162.25],[30,65,1.6],pcb)', '''pi=a.box("Pi Zero",[0,-32.5,187.6],[30,65,1.6])
    for x in (3.5,26.5):
        for y in (-29,29):
            a.zhole(pi,f"Pi bore {x} {y}",2.75,x,y,187,190)
    m.add("Pi",pi,pcb)
    rail=a.box("Rear beam",[31.55,-18.45,190.5],[6.4,36.9,3])
    for y in (1,15.25):
        a.combine(rail,cylinder_z(a,"Bridge leg "+str(y),6.4,176.6,191,34.75,y),'join')
    for y in (-15.25,1,15.25):
        a.zhole(rail,"Bridge fixing "+str(y),3.4,34.75,y,176,194)
    m.add("Rear bridge",rail,teal)
    for y in (-15.25,15.25):
        postbody=cylinder_z(a,"Front riser "+str(y),6.4,176.6,193.5,65.25,y)
        a.zhole(postbody,"Riser fixing "+str(y),3.4,65.25,y,176,194)
        m.add("Front post "+str(y),postbody,teal)'''),
    ('box("Pi packages",[8,-30.5,163.85],[21,61,3.6],edge)', '''body=a.box("Pi component gauge",[8,-30.5,184],[21,61,3.6])
    # Model mounting lands explicitly, subject to a 6 mm keepout on the owned Pi.
    for y in (-29,29):
        a.zhole(body,"Mount land "+str(y),6,26.5,y,183,189)
    m.add("Pi packages",body,edge)'''),
    ('[1,-25.5,163.85]','[1,-25.5,185.10]'),
    ('[30,17.5,158.75]','[30,-25.5,182.5]'),
    ('[30,3.9,158.75]','[30,-13.9,182.5]'),
    ('[8,13.14,176.6],[10,15,18]','[11.8,34.2,176.6],[14,7,18]'),
    ('[6.9,-23.37,176.6],[9,10,18]','[38.5,34.8,176.6],[9,6,18]'),
    ('post(f"Pi seat {x} {side}",5.8,x,29*side,152.9,162.25,edge)', '''st=cylinder_z(a,f"Spacer {x} {side}",5,176.6,187.6,x,29*side)
            a.zhole(st,f"Seat bore {x} {side}",2.75,x,29*side,176,188)
            m.add(f"Pi seat {x} {side}",st,edge)'''),
    ('[.96,-25.4,166.5]','[.96,-25.4,176.6]'),
    ('from design import parts','''from design import parts
    # Include occupied original devices under the Pi for envelope checks.
    import csv
    original={"U1":(3,3,1.5),"U3":(5.1,6.6,1.25),"U4":(3.1,3.1,1),"U5":(3,3,1.5)}
    with open(HERE/"positions.csv") as file:
        for row in csv.DictReader(file):
            key=row["Ref"]
            if key in parts or key.startswith("J"):continue
            u=float(row["PosX"])-89.5
            v=-float(row["PosY"])-67
            dx,dy,dz=original.get(key,(1.25,2,1.3) if key in ("C1","C2","R4") else (.8,1.6,.85))
            if float(row["Rot"])%180:dx,dy=dy,dx
            box(key,[v-3-dx/2,u-43-dy/2,176.6],[dx,dy,dz],edge)'''),
    ('HERE/"assembly.py",','HERE/"assembly.py",HERE/"positions.csv",HERE/"design.py",'),
    ('c.call("recall_named_view",dict(name="01 Installed"))','''group=[k for k in ids if k=="Pi" or k.startswith(("Pi header","Pi packages","Power boot","Data boot"))]
        highlights=[k for k in ids if k.startswith(("Pi","Data boot","Power boot","Rear bridge","Front post","GH cable","QT cable","PCB","USB C ","J8 ","OTG end","Front LED","Down LED","Q","Rod ","Diffuser"))]
        view(c,"11 Top mounting",[ids[k] for k in highlights],[-90,-146,307],[43,0,185],{ids[k]:[0,0,26] for k in group})
        view(c,"12 Wiring",[ids[k] for k in highlights],[-97,141,290],[43,0,180])
        view(c,"13 Through bridge",[ids[k] for k in highlights+["Pro","Flight lower parts","Flight processor"]],[56,-208,209],[42,0,186])
        c.call("recall_named_view",dict(name="01 Installed"))''')]:
    source=replace(source,old,new)
exec(compile(source,'R09 mechanical derivative','exec'))
