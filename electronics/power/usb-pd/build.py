"""Rev D, extension of the routed E04 Rev C in ../board. All positions in mm."""
from pathlib import Path
import os,sys,subprocess
HERE=Path(__file__).resolve().parent
os.chdir(HERE)
C=HERE.parent/'board'
def read(name):
    return (C/name).read_text(encoding='utf8')
def save(name,s):
    Path(name).write_text(s,encoding='utf8',newline='\n')
def variant(name,patches):
    s=read(name)
    for a,b in patches:
        assert a in s,a
        s=s.replace(a,b)
    save(name,s)
def generate():
    save('.gitignore',read('.gitignore'))
    # Keep the original A2 drawing's main grid, extend the paper below for the new input.
    variant('circuit.py',[
        ("part('J2','BAT 3S'", "# removed('J2','BAT 3S'"),
        ("'PACK_SAFE PACK_SAFE PACK_SAFE GND PACK_IN PACK_IN PACK_IN PACK_IN'", "'VBUS_F VBUS_F VBUS_F PASS_GATE PACK_SAFE PACK_SAFE PACK_SAFE PACK_SAFE'"),
        ("'DR_IN FB3","'DRV_ENABLE FB3"),
        ("def gen():", "exec(Path('input.py').read_text(encoding='utf8'))\ndef gen():"),
        ("'Layout C'","'Layout D'"), ('(rev "C")','(rev "D")'),('"A2"','"User" 594 552'),
        ("min_clearance=.16","min_clearance=.16,min_hole_clearance=.19"),
        ("or ref=='F1' and i==2","or ref in ('F1','F5') and i==2"),
        ("        syms[ref]=", """        if ref.startswith('TP'): b=b.replace('(in_bom yes)','(in_bom no)')
        syms[ref]=""" ),
        ("    title(19,150,'Entry    /    keyed XT30 from fused pack')","    title(19,150,'Gated USB input    /    see section 09')"),
        ("Require a protected 3S source and master disconnect.","No direct 20 V input. 14 V PPS target only."),
        ("'J2':(58,176),'Q1':(115,176)","**pdloc,'Q1':(72,176)"),
        ("    def prop(n,s,x,y,h=False):","""    line(16,405,577,405)
    title(17,414,'09    USB-C sink    /    STUSB4531    /    14 V PPS at 5 A requires programmed NVM',2.65)
    title(430,414,'10    Inhibit and service',2.55)
    title(18,512,'Bench hold   /   Block 5 V startup. Never use the default sink profiles. Verify acceptance and current before arm.',1.8)
    title(18,522,'J9    Host-side 3.3 V Qwiic, 0x28.   J10    Dedicated active-high GPIO only. Never use an ordinary servo PWM output.',1.8)
    title(18,532,'U1 measures regulated bus demand. Cell capacity and dock detection require separate evidence. Disarm after any reboot.',1.8)
    def prop(n,s,x,y,h=False):"""),
        ("            a+=f'(pin {kind}","            num=pinmap.get(ref,{}).get(i,str(i))\n            a+=f'(pin {kind}"),
        ('(number "{i}"','(number "{num}"'),('b+=f\'(pin "{i}"','b+=f\'(pin "{num}"'),
        ("if ref=='Q1' and i==1","if ref=='Q1' and i==5"),
        ("'Power distribution'","'USB-C power distribution'")])
    variant('layout.py',[
        ("'J2':(5.5,11.75,-90),'Q1':(18.7,13,180)","'Q1':(18.7,13,0)"),
        ("pads={}; bodies={}","from circuit import pos\nP.update(pos)\npads={}; bodies={}"),
        ("if r in ('J2','J4')","if r=='J4'"),("}/models/","}/../board/models/"),
        ("id!='J1.MP'","id not in ['J1.MP','J9.MP']"),
        ("if 'pads' in sys.argv:", """if 'pads' in sys.argv:
    import json
    save('work/pads.json',json.dumps(pads,indent=2))""")])
    x=read('copper.py')
    x=x[x.index("rect('BUS_ALL'"):]
    x=x.replace("tr('GND',.35,'Q1.4',(19.48,11.095))","").replace(",(19.48,11.095),(7.6,11.1),(7.6,12.4)","")
    x=x.replace("tr('DR_IN',.6,'U4.1',(20.22,39.1),(22.6,36.72))","")
    x=x.replace("silk(11.25,14.25,'3S BAT',1.1,90)","").replace("silk(5.5,22.75,'J2',.9)","")
    x=x.replace("POWER    /    C","POWER    /    D").replace("POWER C","POWER D").replace('FUSED 3S INPUT ONLY','USB-C 14V PPS / HOLD').replace('REV C   /','REV D   /')
    save('copper.py',x+"\nexec(Path('routes.py').read_text(encoding='utf8'))\n")
    Path('RollerBoard.pretty').mkdir(exist_ok=True)
    # ST DS15023 Fig. 14. Four rows, 4.0 mm outer span, no central paddle.
    s='''(footprint "ST4531" (version 20241229)(generator "roller")(layer "F.Cu")(attr smd)
    (property "Reference" "REF**"(at 0 -3 0)(layer "F.SilkS")(effects(font(size 1 1)(thickness 0.15))))
    (property "Value" "STUSB4531"(at 0 3 0)(layer "F.Fab")(effects(font(size 1 1)(thickness 0.15))))
    (fp_rect(start -2.25 -2.25)(end 2.25 2.25)(stroke(width 0.05)(type default))(fill none)(layer "F.CrtYd"))
    (fp_rect(start -1.5 -1.5)(end 1.5 1.5)(stroke(width 0.1)(type default))(fill none)(layer "F.Fab"))
    (fp_circle(center -1.57 -1.54)(end -1.39 -1.54)(stroke(width 0.12)(type default))(fill solid)(layer "F.SilkS"))'''
    for i in range(16):
        t=(i%4-1.5)*.5
        x,y=[(-1.5,t),(t,1.5),(1.5,-t),(-t,-1.5)][i//4]
        s+=f'(pad "{i+1}" smd roundrect(roundrect_rratio .22)(at {x} {y} {(i//4)*90})(size 1 .30)(layers "F.Cu" "F.Paste" "F.Mask"))\n'
    save('RollerBoard.pretty/ST4531.kicad_mod',s+'(model "${KICAD10_3DMODEL_DIR}/Package_DFN_QFN.3dshapes/MPS_QFN-16_3x3mm_P0.5mm.step" (offset(xyz 0 0 0))(scale(xyz 1 1 1))(rotate(xyz 0 0 0))))')
def run(*args):
    subprocess.run(args,check=True)
if __name__=='__main__':
    cli=Path(sys.executable).with_name('kicad-cli.exe')
    generate()
    run(sys.executable,'-B','circuit.py')
    run(cli,'sch','export','netlist','--format','kicadxml','-o','work/n.xml','Power.kicad_sch')
    run(sys.executable,'-B','layout.py',*sys.argv[1:])

