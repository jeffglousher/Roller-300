"""R07 module study. Run in a private installed Limo session with a NEW output directory."""
from pathlib import Path
from itertools import combinations
import json, math, sys, tempfile, zipfile
HERE=Path(__file__).resolve().parent
PREV=HERE.parents[1]/'hub-r06'
sys.path.insert(0,str(PREV))
from assembly_study import (ROOT, Maker, Mock, NativeCadClient, DEFAULT_EXECUTABLE, ref, read, save,
                            load, digest, view, replay, cylinder_z)
from fit_check import occurrence_map

skin=(202,211,216)
edge=(48,61,73)
black=(22,30,38)
teal=(20,146,146)
bronze=(245,160,51)
silver=(167,183,196)
glass=(39,103,135)
blue=(67,161,206)
pcb=(37,118,85)
purple=(101,69,152)
light=(255,229,155)


class Exact(Maker):
    def call(self,name,args):
        r=super().call(name,args)
        if name=="sketch_begin":
            super().call("sketch_set_grid_snap",dict(enabled=False))
        return r

    def front(self,name,x0,x1,width,height,bevel,y=0,z=187):
        a,b=width/2,height/2
        w=bevel
        contour=[(-a+w,-b),(a-w,-b),(a,-b+w),(a,b-w),(a-w,b),(-a+w,b),(-a,b-w),(-a,-b+w)]
        self.rectangle(name,[(-v,u) for u,v in contour],"xy")
        self.call("solid_extrude",dict(sketch_name=name,profile_indices=[0],operation="new_body",
            extent=dict(type="symmetric",distance=x1-x0),taper_angle_deg=0,flip=False,target_body_ids=[]))
        return self.turn(self.added(),[(x0+x1)/2,y,z])

    def turn(self,body,delta):
        self.call("solid_move_copy",dict(body_ids=[body],pivot=dict(x=0,y=0,z=0),
             translation=dict(zip("xyz",delta)),rotation=[0,math.sqrt(.5),0,math.sqrt(.5)],copy=False))
        return body

    def xc(self,name,d,x0,x1,y,z):
        return self.turn(cylinder_z(self,name,d,x0,x1,-z,y),[0,0,0])


def case(a,m):
    # Lower shoe, removable service panel and cover. Retention details pending.
    hood=a.front("Outer skin",-4.5,92.3,94,78,6)
    a.combine(hood,a.front("Through bay",-6,94,89,73,4.75),"cut")
    # Remove the base for service access, preserve side rails.
    a.combine(hood,a.box("Lid joint",[-6,-55,144],[101,110,9]),"cut")
    vents=[a.box("Top louvre "+str(i),[8+5*i,-28,222],[2.6,18,6]) for i in range(8)]
    vents += [a.box("Card side vent "+str(i),[14+5*i,-49,193],[2.5,6,14]) for i in range(7)]
    vents += [a.box("Drive lead exit",[36,43,182],[28,7,18])]
    a.combine_many(hood,vents,"cut")
    # Only the optical bay needs added headroom. Roof is the stop over compliant pads.
    a.combine(hood,a.box("Camera rise",[72,-38.5,225],[18.5,77,5]),'join')
    a.combine(hood,a.box("Camera pocket",[73,-37,222],[16.5,74,6]),'cut')
    m.add("Cover",hood,skin)
    bottom=a.front("Base bevel",-4.5,92.3,94,12,5.9,z=154)
    a.combine(bottom,a.box("Sole plane",[-6,-53,152.9],[101,106,10]),'cut')
    cut=[cylinder_z(a,"Lens bore",16,146,155,70,0)]
    for y in [-22,22]:
        for x in [61,81]:
            cut.append(cylinder_z(a,f"Guide hole {x} {y}",7,146,155,x,y))
    for y in [-38,38]:
        for x in [4,54]:
            cut.append(cylinder_z(a,f"Dock hole {x} {y}",3.4,146,155,x,y))
    a.combine_many(bottom,cut,'cut')
    m.add("Sole",bottom,edge)
    front=a.front("Front mask",92.4,94.9,94,78,6)
    cut=[a.xc("LWIR aperture",26,91,97,13,206),
         a.front("Range window",91,97,14,9,1.6,z=160.8)]
    for side in (-1,1):
        cut.append(a.front("Light slit "+str(side),91,97,20,5,1.4,y=29*side,z=172.5))
    a.combine_many(front,cut,'cut')
    m.add("Face",front,black)
    rear=a.front("Service cap",-7,-4.6,94,78,6)
    a.combine(rear,a.front("Cable slot",-9,-3,58,18,3,z=193),'cut')
    m.add("Back",rear,edge)
    ring=a.xc("Thermal ring",25.6,92.6,95.25,13,206)
    a.combine(ring,a.xc("Ring relief",21.4,92,96,13,206),"cut")
    m.add("Collar",ring,teal)
    for y in [-39,39]:
        for z in (155,219):
            m.add(f"Cap {y} {z}",a.xc(f"Screw {y} {z}",4.5,94.9,95.25,y,z),silver)
            m.add(f"Socket {y} {z}",a.xc(f"Recess {y} {z}",2,95.25,95.3,y,z),edge)
    print("Shell finished",flush=True)

def stack(a,m):
    box=m.box
    for key,span,d,color in [('Pro',36.6,4.1,purple),('Original',36,3.25,edge)]:
        fc=a.box(key,[50-span/2,-span/2,185],[span,span,1.6])
        for x in [34.75,65.25]:
            for y in [-15.25,15.25]:
                a.zhole(fc,f"{key} bore {x} {y}",d,x,y,184,188)
        m.add(key,fc,color)
    def post(name,d,x,y,z,t,col):
        m.add(name,cylinder_z(a,name,d,z,t,x,y),col)
    for x in [34.75,65.25]:
        for y in [-15.25,15.25]:
            post(f"Isolator {x} {y}",6.4,x,y,176.6,185,edge)
    box("Flight processor",[38,-11,186.6],[24,22,7.4],black)
    box("Flight lower parts",[35,-10,180.5],[30,20,4.5],silver)
    box("Servo leads",[39.5,18,187],[21,24,9],bronze)
    box("Serial 2",[52,-32.3,186.6],[11,14,5],teal)
    box("Power GH6",[20.7,1,180.5],[11,10,4.5],bronze)
    box("Pi",[0,-32.5,162.25],[30,65,1.6],pcb)
    box("Pi packages",[8,-30.5,163.85],[21,61,3.6],edge)
    box("Pi header",[1,-25.5,163.85],[5,51,2.5],silver)
    box("Power boot",[30,17.5,158.75],[26,8,7],black)
    box("Data boot",[30,3.9,158.75],[26,10,7],silver)
    box("GH cable",[8,13.14,176.6],[10,15,18],silver)
    box("QT cable",[6.9,-23.37,176.6],[9,10,18],silver)
    for side in (-1,1):
        y=side*38
        box("IO "+str(side),[2,y-2,176.6],[8,4,11],bronze)
        for x in (31,70):
            post(f"Deck post {x} {y}",6,x,y,152.9,175,teal)
        for x in (3.5,26.5):
            post(f"Pi seat {x} {side}",5.8,x,29*side,152.9,162.25,edge)
        y=side*14
        yy=9.5 if side==1 else -38.5
        foot=a.box("Cradle rail "+str(side),[69.5,yy,176.6],[21,29,8.4])
        a.combine(foot,a.box("Upright "+str(side),[74,35.8 if side==1 else -38.5,184.8],[15,2.7,37]),"join")
        a.combine(foot,a.box("Rear guide "+str(side),[71.5,20 if side==1 else -31,184.8],[2.7,11,27]),"join")
        a.combine(foot,a.box("Front guide "+str(side),[88.8,24 if side==1 else -31,184.8],[1.7,7,22]),"join")
        for x in (73,87):
            t=f"{x} {side}"
            a.zhole(foot,"Clearance "+t,2.9,x,y,175,186)
            a.zhole(foot,"Head seat "+t,5.6,x,y,181.8,186)
            post("M2.5 head "+t,4.8,x,y,181.8,184.3,silver)
            post("M2.5 stem "+t,2.5,x,y,172,181.8,silver)
            post("Nut gauge "+t,5.7,x,y,172.7,174.95,edge)
        m.add("Guide "+str(side),foot,teal)
        box("Lid pad "+str(side),[77,25*side-4,227],[9,8,1],edge)
        box("Depth stop "+str(side),[88,12.7 if side==1 else -15.7,152.9],[4.3,3,18],edge)
        for x in (59,81):
            post(f"Camera seat {x} {side}",3.6,x,9.5*side,152.9,158.18,edge)
    print("Stack finished",flush=True)
    # A full-height case is a conservative gauge until the actual unit is measured.
    box("TOPDON",[74.5,-35.5,185],[14,71,42],edge)
    sock=a.box("J7 outer",[79,-5.25,176.6],[5,10.5,7.46])
    a.combine(sock,a.box("J7 opening",[79.8,-4.5,178],[3.4,9,7]),'cut')
    m.add("USB C socket",sock,silver)
    box("USB C tongue",[81.25,-3.25,178],[.5,6.5,4.6],black)
    plug=a.box("Type C stem",[80,-4.3,178.4],[3,8.6,6.6])
    a.combine(plug,a.box("Tongue pocket",[80.7,-3.8,178],[1.6,7.6,5.5]),'cut')
    m.add("Type C plug",plug,bronze)
    box("J8 Micro B",[34,-33,176.6],[10,6,6.7],silver)
    box("OTG end",[33,-34,183.3],[12,8,17],black)
    box("Cable notch",[20.5,-42,164],[4,4,35],edge)
    box("U7 controller",[50,-37.5,176.6],[4,3,1.1],black)
    m.lens("Barrel",88.5,13,206,21,6.4,edge)
    m.lens("Optic",94.9,13,206,17,0.22,black)
    m.lens("Thermal lens",95.12,13,206,13,0.18,glass)
    box("Depth PCB",[90.2,-12.7,153.1],[1.6,25.4,17.78],pcb)
    box("Depth lens",[91.8,-5,158.3],[3.4,10,5],teal)
    for s in (-1,1):
        m.lens("Zone "+str(s),95.2,2.5*s,160.8,3,.15,glass)
        y=s*29
        box("Front LED "+str(s),[88,y-2,171],[4,4,4],light)
        m.add("Diffuser "+str(s),a.front("Light guide "+str(s),92,95.15,19,4.2,1.25,y,172.5),light)
        for x in (61,81):
            y=s*22
            box(f"Down LED {x} {y}",[x-2,y-2,173],[4,4,2],light)
            post(f"Rod {x} {y}",6.4,x,y,147.95,173,light)
    box("Camera PCB",[57.5,-11.93,158.18],[25,23.86,1.12],pcb)
    box("Camera ribbon",[61,-11.93,159.3],[18,5.71,2.75],silver)
    box("Camera module",[64.6,-5.4,152.9],[10.8,10.8,5.28],black)
    post("Floor collar",15,70,0,148,152.9,black)
    post("Floor lens",8,70,0,147.8,148,glass)
    print("Optics finished",flush=True)

def build(folder):
    inputs=[HERE/"cradle.py",HERE/"Dock.kicad_pcb",HERE/"Hub.step",HERE/"deck.py",PREV/"assembly_study.py",
            ROOT/"design/modular-preload/M4/desktop.json",ROOT/"parameters.json"]
    app=digest(DEFAULT_EXECUTABLE)
    assert app==load(PREV/'layout.json')['application']
    ids={}
    out=dict(application=app,inputs=[ref(p) for p in inputs],parts=ids,release=False)
    with NativeCadClient(timeout_seconds=190) as c:
        a=Exact(c)
        m=Mock(c,a,ids)
        case(a,m)
        stack(a,m)
        card=a.import_ref("R07 carrier",HERE/"Hub.step")
        c.call("solid_move_copy",dict(body_ids=[card],pivot=dict(x=0,y=0,z=0),
            rotation=[0,0,math.sqrt(.5),math.sqrt(.5)],translation=dict(x=0,y=-32.5,z=175),copy=False))
        m.add("PCB",card,pcb)
        print("Imported",len(ids),flush=True)
        pro=[i for k,i in ids.items() if k!='Original']
        original=[i for k,i in ids.items() if k!='Pro']
        mask=[i for k,i in ids.items() if k in ('Cover','Face','Back','Collar') or k.startswith(('Cap ','Socket '))]
        core=[i for i in pro if i not in mask]
        center=[44,0,186]
        camera=[k for k in ids if k in ("TOPDON","Type C plug","Barrel","Optic","Thermal lens")]
        fixture=[i for k,i in ids.items() if k.startswith(("Guide ","M2.5 ","USB C ","Nut gauge ")) or k in ("PCB","J8 Micro B","U7 controller")]
        opened=[i for k,i in ids.items() if i in core and not k.startswith("Lid pad ")]
        view(c,"01 Installed",pro,[252,-147,277],center)
        view(c,"02 Front",pro,[317,0,193],center)
        view(c,"03 Floor",pro,[199,128,5],center)
        view(c,"04 Docked",opened,[209,-134,338],[51,0,192])
        view(c,"05 Release",opened,[208,-135,326],[51,0,216],{ids[k]:[0,0,43] for k in camera})
        view(c,"06 Cradle",fixture,[200,-145,404],[47,0,183])
        view(c,"07 Original",[i for i in original if i not in mask],[-92,174,336],center)
        view(c,"08 Deck",[card],[194,-115,388],center)
        view(c,"09 Socket",[ids[k] for k in ("USB C socket","USB C tongue","Type C plug")],[104,-19,214],[81.5,0,185],{ids["Type C plug"]:[0,0,10]})
        c.call("recall_named_view",dict(name="01 Installed"))
        c.call('project_set_visibility',dict(hidden_body_ids=[ids['Original']],
               hidden_sketch_names=[s['name'] for s in json.loads(c.call('cad_project_model',{})['value'])['sketches']],
               hidden_datum_plane_ids=[]))
        path=folder/'Dock.limo'
        doc=json.loads(a.save(path))
        out.update(model=ref(path),features=len(doc['document']['history']['features']))
        print("Saved",out['model'],out['features'],flush=True)
        c.call('cad_new_project',{})
        replay(c,path)
        poses={b['id']:b for b in a.bodies()}
        assert set(poses)==set(ids.values())
        out['poses']=poses
        save(folder/'assembly.json',out)
        print('Replayed',poses[card],flush=True)


def contacts(folder):
    s=load(folder/'assembly.json')
    read(s['model'])
    with NativeCadClient(timeout_seconds=160) as c:
        replay(c,folder/'Dock.limo')
        occ=occurrence_map(c)
        ids=s['parts']
        pairs=[]
        for u,w in combinations(ids,2):
            if {u,w}=={'Original','Pro'}:continue
            i,j=ids[u],ids[w]
            p,q=[s['poses'][str(k)] for k in (i,j)]
            gap=max(max(l-h,b-t) for l,t,b,h in zip(p['bbox_min'],p['bbox_max'],q['bbox_min'],q['bbox_max']))
            if gap>0.51:continue
            result=c.call('assembly_interference_check',dict(
                occurrence_ids=[occ[i],occ[j]],clearance_threshold_mm=1000))
            assert result['exact'] and len(result['pairs'])==1
            pair=result['pairs'][0]
            assert {pair['body_a'],pair['body_b']}=={i,j}
            pairs.append([u,w,round(pair['minimum_clearance_mm'],4),pair['interfering']])
            if pair['interfering']:print('CLASH',pairs[-1],flush=True)
        print('Checked',len(pairs),'pairs',flush=True)
        save(folder/'contacts.json',dict(model=s['model'],pairs=pairs))

if __name__=='__main__':
    folder=HERE/sys.argv[2]
    assert __debug__ and folder.resolve().parent==HERE and folder.name==sys.argv[2]
    if sys.argv[1]=='build':
        folder.mkdir()
        build(folder)
    elif sys.argv[1]=='check':
        contacts(folder)
