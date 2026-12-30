"""Editable R08 KiCad sheet. Preserve existing root and pin UUIDs."""
from design import *
root='cf973736-7906-59fa-8444-718ba402e491'
def prop(n,v,x,y,hide=False):
    return f'(property "{n}" "{v}"(at {x} {y} 0)(effects(font(size 1.18 1.18))'+('(hide yes)' if hide else '')+'))'
def label(x,y,net,key):
    if net=='NC':return f'(no_connect(at {x} {y})(uuid "{uid(key)}"))'
    return f'(label "{net}"(at {x} {y} 180)(effects(font(size 1.08 1.08))(justify right bottom))(uuid "{uid(key)}"))'
def title(x,y,name,h=1.65):
    return f'(text "{name}" (exclude_from_sim no)(at {x} {y} 0)(effects(font(size {h} {h})(bold yes))(justify left))(uuid "{uid(name)}"))'
def generate():
    sch=read('Hub.kicad_sch').replace('"A3"','"A2"').replace('R07 common core - lights and IO pending','R08 single SMT face / USB host and dual PWM').replace('(rev "07")','(rev "08")').replace('07     •     CORE ONLY','08     /     SINGLE SMT FACE').replace('Lighting pending. Verify plugs and clearance.','Check connector fit and stack before release.')
    pins=table('core-pin-map.csv')
    for i,n in ios.items():
        x=76.2 if i%2==0 else 40.64
        y=round(53.34+2.54*((i-1)//2),2)
        lead=1 if i%2==0 else -1
        xx=round(x+lead*3.81,2)
        s=f'(wire(pts(xy {x} {y})(xy {xx} {y}))(stroke(width 0)(type default))(uuid "{uid(n+"wire")}"))\n'
        lab=label(xx,y,n,n)
        if lead==1:lab=lab.replace(' 180)',' 0)').replace('right','left')
        sch,k=re.subn(r'\(no_connect\(at '+str(x)+' '+str(y)+r'\).*',s+lab,sch)
        assert k==1,(i,x,y)
        assert pins[i-1]['pin']==str(i)
        pins[i-1]['net']=n
    placement={'J8':(458,52),'U8':(458,91),'U7':(458,147),'J7':(542,147),'C13':(548,88),'C10':(549,38),'C11':(549,63),'C12':(550,200),
               'R20':(505,87),'R21':(462,198),'R22':(505,39),'R23':(505,63)}
    for i in range(4):placement['D'+str(i+7)]=(460+i%2*74,224+i//2*24)
    for i in range(2):
        for j,k in enumerate(['R'+str(8+i*2),'R'+str(9+i*2),'Q'+str(i+1)]):placement[k]=(52+60*j,324+30*i)
        placement['R'+str(18+i)]=(467,324+30*i)
        placement['J'+str(5+i)]=(543,324+30*i)
    for j in range(6):
        for i,k in enumerate(['R'+str(12+j),'D'+str(1+j)]):placement[k]=(224+j%3*70+33*i,324+j//3*30)
    inst=[title(427,17,'10    USB 2.0     /     PI HOST TO CAMERA'),title(427,272,'J8 host end at Pi. Keep OTG_RAW separate from SYS_5V.',1.33),
          title(427,280,'U8 latches off. Drive BCM16 low before deliberate restart.',1.33),title(18,301,'11    TWO PWM BANKS     /     GPIO12 + GPIO13'),
          title(203,301,'12    WHITE   /   D1–2 FORWARD    D3–6 THROUGH BOARD'),title(427,301,'13    OPTICAL TACH INPUTS    /    OPTIONAL'),
          title(18,381,'Pins 32 and 33 each control a low-side switch. External gate pull-downs. Keep PWM off at boot.',1.35),
          title(427,368,'Populate in pairs with R18 and R19. 3.3 V only.',1.3)]
    for x,y,u,v in [(427,24,574,24),(414,29,414,371),(18,291,574,291),(191,298,191,370),(18,373,402,373)]:
        inst.append(f'(polyline(pts(xy {x} {y})(xy {u} {v}))(stroke(width 0.25)(type default))(fill(type none))(uuid "{uid(str((x,y,u,v)))}"))')
    lib={}
    for ref,(val,mpn,fp,x,y,a,links,dnp) in parts.items():
        name={'R':'Series','C':'Ceramic','Q':'NMOS','D':'White'}.get(ref[0],ref)
        if ref=='C13':name='Bulk'
        if ref[0]=='D' and int(ref[1:])>6:name='ESD'
        if ref=='D3' or val=='APTR3216QWF/D':name='Reverse'
        if ref=='U7':name='TPS25810'
        if ref=='U8':name='TPS2553_1'
        h=(len(links)+1)*1.27
        w=8.89 if len(links)>3 else 5.08
        sx,sy=placement[ref]
        sx,sy=(round(round(t/1.27)*1.27,3) for t in (sx,sy))
        s=f'(symbol "{name}"(in_bom yes)(on_board yes)'+prop('Reference',ref[0],0,h+4.5)+prop('Value',name,0,h+2)+prop('Footprint',fp,0,0,True)
        s+=f'(symbol "{name}_0_1"(rectangle(start {-w} {h})(end {w} {-h})(stroke(width 0.254)(type default))(fill(type background))))(symbol "{name}_1_1"'
        t=f'(symbol(lib_id "R300:{name}")(at {sx} {sy} 0)(unit 1)(exclude_from_sim no)(in_bom yes)(on_board yes)(dnp {"yes" if dnp else "no"})(uuid "{uid(ref)}")'
        t+=prop('Reference',ref,sx,sy-h-4.5)+prop('Value',val,sx,sy-h-2)+prop('Footprint',fp,sx,sy,True)+prop('MPN',mpn,sx,sy,True)
        for j,(num,(func,n)) in enumerate(links.items()):
            dy=round(h-2.54*(j+1),3)
            et='open_collector' if func=='FAULT_N' else 'passive'
            s+=f'(pin {et} line(at {-w-2.54} {dy} 0)(length 2.54)(name "{func}"(effects(font(size 1 1))))(number "{num}"(effects(font(size 1 1)))))'
            t+=f'(pin "{num}"(uuid "{uid(ref+"."+num)}"))'
            inst.append(label(round(sx-w-2.54,3),round(sy-dy,3),n,'label'+ref+'.'+num))
            pins.append(dict(reference=ref,pin=num,function=func,net=n))
        lib[name]=s+'))'
        inst.append(t+f'(instances(project "Hub"(path "/{root}"(reference "{ref}")(unit 1)))))')
    symbols='\n'.join(lib.values())
    out('R300.kicad_sym',read('R300.kicad_sym').rstrip()[:-1]+symbols+')')
    out('sym-lib-table',read('sym-lib-table'))
    out('Hub.kicad_sch',sch.replace('(lib_symbols','(lib_symbols\n'+'\n'.join(s.replace('(symbol "','(symbol "R300:',1) for s in lib.values())).replace('(sheet_instances','\n'.join(inst)+'\n(sheet_instances'))
    writecsv('pins.csv',[list(pins[0])]+[list(p.values()) for p in pins])
    pro=json.loads(read('Hub.kicad_pro'))
    rules=pro['board']['design_settings']['rules']
    rules.update(min_track_width=.15,min_clearance=.15,min_copper_edge_clearance=.3)
    pro['net_settings']['classes'][0]['clearance']=.16
    out('Hub.kicad_pro',json.dumps(pro,indent=2))
if __name__=='__main__':generate()
