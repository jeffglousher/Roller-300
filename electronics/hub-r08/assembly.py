"""Replay our R07 cassette in an isolated Limo process with the R08 board and revised optics."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'hub-r07/dock'))
def replace(src,a,b):
    assert a in src,a
    return src.replace(a,b)
if sys.argv[1]=='capture':
    import snap
    snap.run(HERE/sys.argv[2],'assembly.json',{2:'front',3:'floor',4:'cradle',10:'emitters'})
    raise SystemExit
source=(HERE.parent/'hub-r07/dock/cradle.py').read_text('utf8')
for a,b in [
    ("HERE.parents[1]/'hub-r06'","HERE.parent/'hub-r06'"),
    ('HERE/"cradle.py",HERE/"Dock.kicad_pcb",HERE/"Hub.step",HERE/"deck.py"', 'HERE/"assembly.py",HERE/"Hub.kicad_pcb",HERE/"Hub.step",HERE/"layout.py",HERE.parent/"hub-r07/dock/cradle.py"'),
    ('R07 carrier','R08 carrier'),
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
    ('[34,-33,176.6],[10,6,6.7]','[36,-34.25,176.6],[6,8.5,6.7]'),
    ('[33,-34,183.3],[12,8,17]','[35,-36,183.3],[8,12,17]'),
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
exec(compile(source,'R08 mechanical derivative','exec'))
