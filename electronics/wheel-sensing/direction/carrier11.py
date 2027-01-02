"""Local R11 timing study. Derive solely from R10. Use KiCad 10's Python."""
from pathlib import Path
import json,csv,re,hashlib,uuid,shutil,subprocess,tempfile,os
import pcbnew as p
D=Path(__file__).resolve().parent
E=D.parents[1]
R=E/'installed-s05/hub-r10'
H=D/'hub-r11'
ROOT='cf973736-7906-59fa-8444-718ba402e491'
mm=p.FromMM
def pt(x,y):return p.VECTOR2I(mm(x+89.5),mm(y+67))
def xy(v):return (round(p.ToMM(v.x)-89.5,5),round(p.ToMM(v.y)-67,5))
def ident(s):return str(uuid.uuid5(uuid.UUID(ROOT),'R11-'+s))
def save(f,s):f.write_text(s,encoding='utf8',newline='\n')

def update_symbols(s):
    def edit(line):
        if not re.match(r'^\(symbol "(R300:)?J[56]"',line):return line
        assert '(name "IN"' in line
        pin=line[line.rindex('(pin passive line'):].rstrip()[:-2]
        pin=pin.replace('-2.54','-5.08').replace('"IN"','"B"').replace('(number "3"','(number "4"')
        return line[:-2].replace('(end 5.08 -5.08)','(end 5.08 -6.35)').replace('"IN"','"A"')+pin+'))'
    return '\n'.join(edit(l)for l in s.splitlines()).replace('BM03B-SRSS-TB','BM04B-SRSS-TB').replace('1x03-1MP_P1.00mm_Vertical','1x04-1MP_P1.00mm_Vertical')+'\n'

def schematic():
    H.mkdir(exist_ok=True)
    for n in ['Hub.kicad_pro','fp-lib-table','sym-lib-table']:shutil.copyfile(R/n,H/n)
    shutil.copytree(R/'Roller.pretty',H/'Roller.pretty',dirs_exist_ok=True)
    save(H/'R300.kicad_sym',update_symbols((R/'R300.kicad_sym').read_text(encoding='utf8')))
    sch=update_symbols((R/'Hub.kicad_sch').read_text(encoding='utf8'))
    sch=sch.replace('R10 single placement','R11 single placement').replace('(rev "10")','(rev "11")').replace('10     /     ALL PARTS ON TOP','11     /     ALL PARTS ON TOP')
    sch=sch.replace('OPTICAL TACH INPUTS    /    FIT BOTH','WHEEL ENCODERS    /    A + B').replace('Left J5 to BCM24. Right J6 to BCM23. 3.3 V only.','J5 L 24/22   J6 R 23/5     3V3 only     A/B   No audio enables')
    for i,side,pos,y in [(0,'L','71.12','328.93'),(1,'R','88.9','359.41')]:
        j='J'+str(5+i)
        n='R'+str(35+i)
        def line(q):
            found=[l for l in sch.splitlines() if q in l];assert len(found)==1,(q,len(found));return found[0]
        old=line('(no_connect(at 40.64 '+pos+')')
        new=line('(label "RPM_'+side+'"(at 459.74')
        new=re.sub(r'\(at [^)]*\)',f'(at 40.64 {pos} 180)',new)
        new=re.sub(r'\(uuid "[^"]+"\)',f'(uuid "{ident(n+"pi")}")',new)
        sch=sch.replace(old,new.replace('RPM_'+side+'"','RPM_'+side+'B"'))
        old=line('(symbol(lib_id "R300:'+j+'")')
        new=old.replace('(instances',f'(pin "4"(uuid "{ident(j+"4")}"))(instances')
        b=line('(label "TACH_'+side+'"(at 535.94')
        b=re.sub(r'\(at [^)]*\)',f'(at 535.94 {y} 180)',b.replace('TACH_'+side+'"','TACH_'+side+'B"'))
        b=re.sub(r'\(uuid "[^"]+"\)',f'(uuid "{ident(j+"b")}")',b)
        sch=sch.replace(old,b+'\n'+new)
        old=line('(property "Reference" "R'+str(18+i)+'"')
        new=old.replace('467.36','500.38').replace('"R'+str(18+i)+'"','"'+n+'"')
        for k,token in enumerate(re.findall(r'\(uuid "([^"]+)"\)',new)):
            new=new.replace(token,ident(n+str(k)))
        labels=[]
        for stem in ('TACH_','RPM_'):
            b=line('(label "'+stem+side+'"(at 459.74')
            b=b.replace('459.74','492.76').replace(stem+side+'"',stem+side+'B"')
            labels.append(re.sub(r'\(uuid "[^"]+"\)',f'(uuid "{ident(n+stem)}")',b))
        sch=sch.replace(old,'\n'.join([old,*labels,new]))
    save(H/'Hub.kicad_sch',sch)

def board(tmp):
    shutil.copyfile(R/'Hub.kicad_pcb',tmp/'Hub.kicad_pcb')
    shutil.copyfile(H/'Hub.kicad_pro',tmp/'Hub.kicad_pro')
    b=p.LoadBoard(str(tmp/'Hub.kicad_pcb'))
    def net(n):
        v=b.FindNet('/'+n)
        if not v:
            v=p.NETINFO_ITEM(b,'/'+n);b.Add(v)
        return v
    def duplicate(ref,base,pos,angle,path,value,links):
        clone=b.FindFootprintByReference(base).Duplicate(False)
        f=p.Cast_to_FOOTPRINT(clone)
        f.SetReference(ref);f.SetValue(value);f.SetPosition(pt(*pos));f.SetOrientationDegrees(angle)
        f.SetPath(p.KIID_PATH('/'+ROOT+'/'+path))
        if ref in ('J5','J6'):
            f.SetField('MPN','BM04B-SRSS-TB')
            prop=f.GetField('MPN')
            prop.SetVisible(False)
            prop.SetLayer(p.F_Fab)
            prop.SetPosition(f.GetPosition())
        b.Add(f)
        for pad in f.Pads():
            if pad.GetNumber() in links:
                fun,n=links[pad.GetNumber()];pad.SetPinFunction(fun);pad.SetNet(net(n))
        return f
    for i,side,io,loc,a in [(0,'L','15',(76.5,7.0),180),(1,'R','29',(9.2,7.0),0)]:
        j='J'+str(5+i); r='R'+str(35+i)
        old=b.FindFootprintByReference(j)
        x,y=xy(old.GetPosition())
        path=old.GetPath().AsString().split('/')[-1]
        v=old.GetValue()
        b.Delete(old)
        duplicate(j,'J2',(x,y-.5),90,path,v,{'1':('GND','GND'),'2':('3V3','PI_3V3'),'3':('A','TACH_'+side),'4':('B','TACH_'+side+'B')})
        duplicate(r,'R18',loc,a,ident(r+'0'),'1K',{'1':('1','TACH_'+side+'B'),'2':('2','RPM_'+side+'B')})
        pad=b.FindFootprintByReference('J1').FindPadByNumber(io)
        assert pad.GetNetname().startswith('unconnected-')
        pad.SetNet(net('RPM_'+side+'B'))
    for t in b.GetDrawings():
        if not hasattr(t,'GetText'):continue
        text=t.GetText()
        if text in ['R RPM','L RPM']:
            t.SetText(text[0]+' AB')
            x,y=xy(t.GetPosition());t.SetPosition(pt(x,y-.9))
        elif 'ROLLER 300' in text:t.SetText(text.replace('R10','R11'))
    # Reuse the local R09 grid router for only the four B nets. Keep all existing traces.
    rows=[]
    def emit(*r):rows.append(' '.join(map(str,r)))
    for f in b.GetFootprints():
        for pad in f.Pads():
            pn=pad.GetNumber()
            if not pn and pad.GetAttribute()==p.PAD_ATTRIB_SMD:continue
            w,h=p.ToMM(pad.GetSize())
            if round(pad.GetOrientationDegrees())%180:w,h=h,w
            emit('P',pad.GetNetname().lstrip('/') or '_',f.GetReference()+'.'+(pn or '_'),*xy(pad.GetPosition()),w,h,int(pad.GetDrillSize().x>0))
    for t in b.GetTracks():
        n=t.GetNetname().lstrip('/')
        if t.GetClass()=='PCB_VIA':emit('V',n,*xy(t.GetPosition()),p.ToMM(t.GetWidth(p.F_Cu)))
        else:emit('T',n,*xy(t.GetStart()),*xy(t.GetEnd()),p.ToMM(t.GetWidth()),int(t.GetLayer()==p.B_Cu))
    for t in b.GetDrawings():
        if t.GetLayer()==p.Edge_Cuts and t.GetShape()==p.SHAPE_T_CIRCLE:emit('H',*xy(t.GetCenter()),p.ToMM(t.GetRadius()))
    save(tmp/'layout.txt','\n'.join(rows)+'\n')
    save(tmp/'links.txt','TACH_LB 0.18 J5.4 R35.1\nTACH_RB 0.18 J6.4 R36.1\nRPM_LB 0.18 R35.2 J1.15\nRPM_RB 0.18 R36.2 J1.29\n')
    router=tmp/'paths.exe'
    subprocess.run(['rustc','--edition=2021','-O',E/'hub-r09/paths.rs','-o',router],cwd=tmp,check=True)
    subprocess.run([router,tmp/'layout.txt',tmp/'out.txt',tmp/'links.txt'],check=True)
    routes=(tmp/'out.txt').read_text()
    for line in routes.splitlines():
        cmd,n,*v=line.split()
        if cmd=='V':
            t=p.PCB_VIA(b);t.SetPosition(pt(*map(float,v)));t.SetWidth(mm(.55));t.SetDrill(mm(.3));t.SetViaType(p.VIATYPE_THROUGH);t.SetLayerPair(p.F_Cu,p.B_Cu)
        else:
            t=p.PCB_TRACK(b);t.SetLayer(p.B_Cu if int(v[0]) else p.F_Cu);t.SetWidth(mm(float(v[1])))
            t.SetStart(pt(*map(float,v[2].split(','))));t.SetEnd(pt(*map(float,v[3].split(','))))
        t.SetNet(net(n));b.Add(t)
    save(H/'routes.txt',routes)
    p.ZONE_FILLER(b).Fill(b.Zones())
    p.SaveBoard(str(H/'Hub.kicad_pcb'),b)

if __name__=='__main__':
    assert __debug__
    schematic()
    with tempfile.TemporaryDirectory(dir=D)as tmp:board(Path(tmp))
    cli=Path(os.environ['LOCALAPPDATA'])/'Programs/KiCad/10.0/bin/kicad-cli.exe'
    for args in [['sch','erc','-o','erc.rpt','Hub.kicad_sch'],['pcb','drc','--schematic-parity','--refill-zones','-o','drc.rpt','Hub.kicad_pcb']]:
        subprocess.run([cli,*args],cwd=H,check=True)
