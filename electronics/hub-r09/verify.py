"""Read native KiCad sources, validate, and emit a local HOLD manufacturing review set."""
from design import *
import subprocess,os,sys,tempfile,hashlib,xml.etree.ElementTree as ET
import pcbnew as p
from collections import Counter,defaultdict
assert __debug__
os.chdir(here)
cli=Path(sys.executable).with_name("kicad-cli.exe")
def run(*a):subprocess.run([str(cli),*a],check=True,stdout=subprocess.DEVNULL)
def sha(file):return hashlib.sha256(Path(file).read_bytes()).hexdigest()
def rows(name):
    with open(name,encoding='utf-8-sig') as f:return list(csv.DictReader(f))

def check_cable_ports(actual, board):
    # DS-009 straight cable. Reference directions are at the controller.
    # The Pi is the peripheral. J2 has the distinct STEMMA QT pin order.
    paths = {
        'J4': {1:'NC', 2:'FC_TX', 3:'FC_RX', 4:'NC', 5:'NC', 6:'GND'},
        'R6': {1:'PI_RX', 2:'FC_TX'},
        'R5': {1:'PI_TX', 2:'FC_RX'},
        'J1': {2:'SYS_5V', 4:'SYS_5V', 3:'SDA', 5:'SCL', 8:'PI_TX', 10:'PI_RX',
               11:'MUX_RST', 13:'EN_A', 17:'PI_3V3', 32:'PWM_FWD', 33:'PWM_FLOOR',
               36:'USB_EN', 37:'USB_FAULT_N'},
        'J2': {1:'GND', 2:'V3A', 3:'SDA_A', 4:'SCL_A'},
        'R4': {1:'SYS_5V', 2:'OPT_5V'},
        'U1': {1:'OPT_5V', 3:'EN_A', 5:'V3A'},
        'U3': {3:'MUX_RST', 5:'SDA_A', 6:'SCL_A', 12:'SCL', 13:'SDA', 14:'PI_3V3'},
        'U4': {1:'SDA', 5:'PI_3V3', 6:'SCL'},
        'U5': {1:'SYS_5V', 2:'OPT_5V', 4:'PI_3V3', 5:'SCL', 6:'SDA'},
        'J8': {1:'OTG_RAW', 2:'DM', 3:'DP', 5:'GND'},
        'U8': {1:'OTG_RAW', 3:'USB_EN', 4:'USB_FAULT_N', 6:'OTG_LIM'},
        'U7': {1:'USB_FAULT_N', 2:'OTG_LIM', 11:'CC1', 13:'CC2', 14:'CAM_5V', 15:'CAM_5V'},
        'J7': {'A4':'CAM_5V', 'A5':'CC1', 'B5':'CC2', 'A6':'DP', 'B6':'DP',
               'A7':'DM', 'B7':'DM', 'B9':'CAM_5V'},
    }
    for ref, pins in paths.items():
        footprint = board.FindFootprintByReference(ref)
        assert footprint and not footprint.IsDNP(), ref
        for pin, net in pins.items():
            key = ref, str(pin)
            assert actual[key] == net, key
            pad_net = footprint.FindPadByNumber(str(pin)).GetNetname().lstrip('/')
            if net == 'NC':
                assert pad_net.startswith('unconnected-(J4-') and pad_net.endswith(f'-Pad{pin})'), key
            else:
                assert pad_net == net, (key, pad_net, net)
    fitted_ports = {f.GetReference():str(f.GetFPID().GetLibItemName()) for f in board.GetFootprints()
                    if f.GetReference().startswith('J') and not f.IsDNP()}
    assert fitted_ports == {
        'J1':'PinSocket_2x20_P2.54mm_Vertical',
        'J2':'JST_SH_BM04B-SRSS-TB_1x04-1MP_P1.00mm_Vertical',
        'J4':'JST_GH_BM06B-GHS-TBT_1x06-1MP_P1.25mm_Vertical',
        'J7':'USB4145', 'J8':'USB_Micro-B_Molex-105133-0001'
    }, fitted_ports
    assert board.FindFootprintByReference('U1').GetValue().startswith('AP2112K-3.3')

def validate():
    run('sch','erc','--exit-code-violations','-o','erc.rpt','Hub.kicad_sch')
    run('pcb','drc','--refill-zones','--schematic-parity','--exit-code-violations','-o','drc.rpt','Hub.kicad_pcb')
    run('pcb','export','pos','--units','mm','--exclude-dnp','--format','csv','-o','positions.csv','Hub.kicad_pcb')
    scratch=Path(os.environ['TEMP'])/'roller-8ac3-r09'
    scratch.mkdir(exist_ok=True)
    run('sch','export','netlist','--format','kicadxml','-o',str(scratch/'pins.xml'),'Hub.kicad_sch')
    doc=ET.parse(scratch/'pins.xml')
    actual={}
    for n in doc.findall('./nets/net'):
        v=n.get('name').lstrip('/')
        for node in n.findall('node'):
            k=(node.get('ref'),node.get('pin'))
            assert k not in actual,k
            actual[k]='NC' if v.startswith('unconnected-') else v
    pins=rows('pins.csv')
    expected={(r['reference'],r['pin']):r['net'] for r in pins}
    assert len(actual)==len(pins) and actual==expected,set(actual.items())^set(expected.items())
    def check(r,*nets):
        for i,n in enumerate(nets,1):assert actual[r,str(i)]==n,(r,i)
    for q,bank,signal,pin,a,b in [(1,'FWD','PWM_FWD','32',8,9),(2,'FLOOR','PWM_FLOOR','33',10,11)]:
        assert actual['J1',pin]==signal
        check('R'+str(a),signal,'G_'+bank);check('R'+str(b),'G_'+bank,'GND')
        check('Q'+str(q),'G_'+bank,'GND','K_'+bank)
    for i in range(1,7):
        check('D'+str(i),'K_FWD' if i<=2 else 'K_FLOOR','A'+str(i))
        check('R'+str(i+11),'SYS_5V','A'+str(i))
    check('J8','OTG_RAW','DM','DP','NC','GND')
    for k in ['A','B']:
        assert [actual['J7',k+str(i)] for i in [1,4,5,6,7,8,9,12]]==['GND','CAM_5V','CC1' if k=='A' else 'CC2','DP','DM','NC','CAM_5V','GND']
    check('U8','OTG_RAW','GND','USB_EN','USB_FAULT_N','ILIM','OTG_LIM')
    check('U7','USB_FAULT_N',*['OTG_LIM']*5,'GND','GND','REF_RTN','REF','CC1','GND','CC2','CAM_5V','CAM_5V',*['NC']*5,'GND')
    for j in (5,6):check('J'+str(j),'GND','PI_3V3','TACH_'+('L' if j==5 else 'R'))
    for name in ['SYS_5V','CAM_5V','OTG_RAW','OTG_LIM']:
        print(name,sorted(r+'.'+i for (r,i),v in actual.items() if v==name))
    b=p.LoadBoard(str(here/'Hub.kicad_pcb'))
    assert b.GetCopperLayerCount()==4
    check_cable_ports(actual,b)
    header=['Designator','Manufacturer part number','Package','Qty','Position','SMT joints','Plated joints']
    basepn={r:t['part'] for t in table('core-base-bom.csv') for r in t['references'].split()}
    fitted={**basepn,**{r:t[1] for r,t in parts.items() if not t[7]}}
    pos=rows('positions.csv')
    assert set(fitted)=={r['Ref'] for r in pos} and len(pos)==52
    top=[r for r in pos if r['Side']=='top']
    assert len(top)==52 and set(fitted)=={r['Ref'] for r in top}
    original=p.LoadBoard(str(here.parent/'hub-r08/Hub.kicad_pcb'))
    j1=b.FindFootprintByReference('J1')
    for q in j1.Pads():
        u=original.FindFootprintByReference('J1').FindPadByNumber(q.GetNumber())
        assert q.GetPosition().x+u.GetPosition().x==p.FromMM(265)
        assert q.GetPosition().y==u.GetPosition().y and q.GetNetname()==u.GetNetname()
        assert q.GetDrillSize().x==p.FromMM(1)
    assert j1.GetLayer()==p.F_Cu
    # KiCad uses the first pad as the pick origin for this socket. Center its
    # housing for insertion. Pin one is at 156.63,-74.77 in the exported frame.
    cpl=[['Designator','Mid X','Mid Y','Layer','Rotation']]
    for part in top:
        x,y=part['PosX'],part['PosY']
        if part['Ref']=='J1':x,y=132.5,-73.5
        cpl.append([part['Ref'],str(x)+'mm',str(y)+'mm','Top',part['Rot']])
    writecsv('factory-cpl.csv',cpl)
    bom=defaultdict(list);dnp=[];stencil=0
    for ft in b.GetFootprints():
        r=ft.GetReference()
        if ft.IsDNP():
            dnp.append(r)
            for d in ft.Pads():
                layers=d.GetLayerSet()
                if layers.Contains(p.F_Paste):
                    layers.RemoveLayer(p.F_Paste);d.SetLayerSet(layers)
            continue
        if r in ('H1','H2'):continue
        smt=th=0
        for d in ft.Pads():
            ls=d.GetLayerSet()
            assert not ls.Contains(p.B_Paste)
            if ls.Contains(p.F_Paste):stencil+=1
            if d.GetAttribute()==p.PAD_ATTRIB_PTH:th+=1
            elif d.GetAttribute()==p.PAD_ATTRIB_SMD and ls.Contains(p.F_Cu):smt+=1
        assert (smt>0)==(r!='J1')
        bom[(fitted[r],str(ft.GetFPID().GetLibItemName()),'top',smt,th)].append(r)
    assert set(dnp)==set('J3 U2 R2 C3 C4 U6 C8 C9 J5 J6 R18 R19'.split())
    summary=[[' '.join(sorted(refs)),mpn,pk,len(refs),face,s*len(refs),t*len(refs)] for (mpn,pk,face,s,t),refs in sorted(bom.items())]
    writecsv('bom.csv',[header]+summary)
    writecsv('factory-bom.csv',[['Comment','Designator','Footprint']]+[[r[1],','.join(r[0].split()),r[2]] for r in summary])
    assert all(r[4]=='top' for r in summary)
    assert len(summary)==25
    assert sum(row[-1] for row in summary)==47
    length=Counter();vias=Counter()
    for t in b.GetTracks():
        n=t.GetNetname().strip('/')
        if t.GetClass()=='PCB_VIA':vias[n]+=1
        else:
            assert t.GetLayer() in [p.F_Cu,p.B_Cu]
            length[n]+=p.ToMM(t.GetLength())
    assert abs(length['DP']-length['DM'])<1 and vias['DP']==0 and vias['DM']==2
    folder=here/'HOLD'
    folder.mkdir(exist_ok=True)
    # Copy only for plotting. DNP stencil apertures are omitted, copper remains intact.
    p.SaveBoard(str(scratch/'Hub.kicad_pcb'),b)
    run('pcb','export','gerbers','--no-protel-ext','--layers','F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts,F.Paste','-o',str(folder),str(scratch/'Hub.kicad_pcb'))
    run('pcb','export','drill','--excellon-separate-th','--format','excellon','-o',str(folder),str(scratch/'Hub.kicad_pcb'))
    g=list(folder.glob('*.gbr'));assert len(g)==10,[f.name for f in g]
    assert len(list(folder.glob('*.drl')))==2
    paste=next(folder.glob('*Paste.gbr')).read_text()
    assert not any('%TO.C,'+r+'*%' in paste for r in dnp+['J1'])
    assert set(re.findall(r'%TO.C,([A-Z]+[0-9]+)\*%',paste))==set(fitted)-{'J1'}
    report=dict(release=False,source={n:sha(n) for n in ['Hub.kicad_pcb','Hub.kicad_sch','Hub.kicad_pro','pins.csv','bom.csv','positions.csv','factory-cpl.csv','factory-bom.csv','Hub.step']},
                electrical_pins=len(pins),populated=len(pos),unfitted=sorted(dnp),front=len(top),smt_types=len(bom)-1,types=len(bom),smt_parts=len(top)-1,
                smt=sum(r[-2] for r in summary),through=sum(r[-1] for r in summary),paste_apertures=stencil,
                usb={n:dict(copper_mm=round(length[n],4),vias=vias[n]) for n in ['DP','DM']},
                plots={f.name:sha(f) for f in sorted(folder.glob('Hub*'))})
    print({k:v for k,v in report.items() if k not in ('source','plots')})
    out('checks.json',json.dumps(report,indent=2))
if __name__=='__main__':validate()
