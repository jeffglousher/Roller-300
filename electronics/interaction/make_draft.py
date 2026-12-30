"""Build a review-only integrated schematic from the live R09 source. No layout edits."""
import csv
import io
from pathlib import Path
import re
from uuid import NAMESPACE_URL, uuid5

HERE = Path(__file__).resolve().parent
R09 = HERE.parent / 'hub-r09'
TITLE = 'Roller 300   /   Stereo capture   +   voice   +   SPI display'
# Physical, BCM, existing pin function, proposed PCB net, assignment.
PINS = [
    (12,18,'IO18','PCM_CK','BCLK to both mics and amp via R29'),
    (35,19,'IO19','PCM_WS','WS to both mics and amp via R30'),
    (38,20,'IO20','MIC_SD','Shared left and right microphone data to Pi'),
    (40,21,'IO21','SPK_SD','Pi audio data to amplifier'),
    (15,22,'IO22','AMP_EN','Active high left channel playback'),
    (29,5,'IO5','MIC_EN','Both microphones and live indicator'),
    (19,10,'MOSI','EP_TX','SPI0 MOSI to display via R31'),
    (23,11,'SCLK','EP_CK','SPI0 SCLK to display via R32'),
    (24,8,'CE0','EP_CS_N','SPI0 CE0'),
    (7,4,'IO4','EP_RST_N','Display reset. Keep 1-Wire off GPIO4'),
    (31,6,'IO6','EP_BUSY','Input from display via R34'),
    (26,7,'CE1','EP_DC','Display command or data. Disable CE1'),
]
MIC = 'MSM261S4030H0R'
AMP = 'MAX98357AETE+T'
MIC_DOC = 'https://dfimg.dfrobot.com/wiki/19409/SEN0526_i2s-mems-microphone_datasheet_v1.0.pdf'
AMP_DOC = 'https://www.analog.com/media/en/technical-documentation/data-sheets/MAX98357A-MAX98357B.pdf'
# Pin order is physical, including the exposed pad. Unqualified packages have no footprint.
TYPES = {
    'Mic': ('U', 'GND NC WS CHIPEN LR SCK SD VDD', '', MIC_DOC),
    'Amp': ('U', 'DIN GAIN GND MODE NC NC VDD VDD OUTP OUTN GND NC NC LRCLK GND BCLK EP', '', AMP_DOC),
    'Speaker': ('J','OUTP OUTN','Connector_JST:JST_PH_B2B-PH-SM4-TB_1x02-1MP_P2.00mm_Vertical',''),
    'Display': ('J','3V3 GND SDI SCK CS_N DC RES_N BUSY','','https://www.good-display.com/blank7.html?productId=516'),
    'Led': ('D','K A','LED_SMD:LED_0603_1608Metric',''),
    'Res': ('R','1 2','Resistor_SMD:R_0603_1608Metric',''),
    'Small': ('C','1 2','Capacitor_SMD:C_0603_1608Metric',''),
    'Bulk': ('C','1 2','Capacitor_SMD:C_0805_2012Metric','')
}
STOCK = {'1k':'RC0603FR-071KL', '10k':'RC0603FR-0710KL', '100k':'RC0603FR-07100KL',
         '33R':'RC0603FR-0733RL', '100n':'CL10B104KO8NNNC', '10u':'CL21A106KAYNNNE'}


def uid(key):
    return f'(uuid "{uuid5(NAMESPACE_URL,"roller300/interaction/"+key)}")'


def fx(size=1.15, flags=''):
    return f'(effects(font(size {size} {size})){flags})'


def prop(name, val, x, y, hidden=False):
    return f'(property "{name}" "{val}"(at {x:g} {y:g} 0){fx(1.16,"(hide yes)" if hidden else "")})'


def label(name, x, y, right, key):
    end = x + (3.81 if right else -3.81)
    angle, align = (0,"left") if right else (180,"right")
    return (f'(wire(pts(xy {x:g} {y:g})(xy {end:g} {y:g}))(stroke(width 0)(type default)){uid(key+"wire")})\n'
            f'(label "{name}"(at {end:g} {y:g} {angle}){fx(1.1,f"(justify {align} bottom)")}{uid(key+"tag")})')


def geometry(kind):
    names = TYPES[kind][1].split()
    cols = 2 if kind in ('Mic','Amp') else 1
    count = (len(names)+cols-1)//cols
    w = 12.7 if len(names)>2 else 5.08
    h = (count+1)*1.27
    pins = [(i+1,name, (w+2.54)*(1 if i>=count else -1),
             (count-1-2*(i%count))*1.27) for i,name in enumerate(names)]
    return pins,w,h


def symbol(kind):
    ref,_,fp,doc = TYPES[kind]
    pins,w,h = geometry(kind)
    body = [f'(symbol "{kind}"(in_bom yes)(on_board yes)', prop("Reference",ref,0,h+5.08),
            prop("Value",kind,0,h+2.54), prop("Footprint",fp,0,0,True),prop("Datasheet",doc,0,0,True),
            f'(symbol "{kind}_0_1"(rectangle(start {-w:g} {h:g})(end {w:g} {-h:g})'
            '(stroke(width 0.254)(type default))(fill(type background))))',f'(symbol "{kind}_1_1"']
    for n,name,x,y in pins:
        mode = 'passive'
        if kind=='Mic' and n==7:
            mode='tri_state'
        elif (kind=='Amp' and n in (9,10)) or (kind=='Display' and n==8):
            mode='output'
        elif (kind=='Mic' and n in (3,4,5,6)) or (kind=='Amp' and n in (1,4,14,16)):
            mode='input'
        body.append(f'(pin {mode} line(at {x:g} {y:g} {180 if x>0 else 0})(length 2.54)'
                    f'(name "{name}"{fx(1)})(number "{n}"{fx(1)}))')
    return ''.join(body)+'))'


def draft():
    source = (R09/'Hub.kicad_sch').read_text(encoding='utf8')
    root = re.search(r'\(uuid "([^"]+)"',source)[1]
    source = source.replace('(paper "A2")','(paper "User" 594 558)')
    source = re.sub(r'^\(title_block.*$', f'(title_block(title "{TITLE}")(rev "I1")(date "2026-12-29")'
                    '(company "Engineering draft   /   NO PCB   /   DO NOT ORDER"))',source,flags=re.M)
    source = source.replace('(project "Hub"', '(project "Interaction"')
    for pin,bcm,old,net,use in PINS:
        x = 40.64 if pin%2 else 76.2
        y = 53.34 + ((pin-1)//2)*2.54
        match = re.escape(f'(no_connect(at {x:g} {y:g})') + r'\(uuid "[^"]+"\)\)'
        source,n = re.subn(match, label(net,x,y,pin%2==0,'J1.'+str(pin)),source)
        assert n==1, ('R09 J1 pin no longer available',pin)
    library = [symbol(k) for k in TYPES]
    embedded = '\n'.join(sym.replace('(symbol "', '(symbol "Voice:', 1) for sym in library)
    marker = ')))\n(no_connect(at 40.64 53.34)'
    assert source.count(marker)==1
    source = source.replace(marker,'))\n'+embedded+'\n)\n(no_connect(at 40.64 53.34)')
    drawing,rows = [],[]

    def note(x,y,text,size=1.45):
        drawing.append(f'(text "{text}"(exclude_from_sim no)(at {x} {y} 0)'
                       f'{fx(size,"(justify left)")}{uid(text)})')

    def line(x,y,x2,y2):
        drawing.append(f'(polyline(pts(xy {x} {y})(xy {x2} {y2}))(stroke(width 0.27)'
                       f'(type default))(fill(type none)){uid(f"line{x}.{y}")})')

    def place(ref,kind,x,y,value,nets):
        mpn=STOCK.get(value,value)
        coords,w,h=geometry(kind)
        fp,doc=TYPES[kind][2:]
        nets=nets.split()
        assert len(nets)==len(coords)
        assert ref[0]==TYPES[kind][0]
        parts=[f'(symbol(lib_id "Voice:{kind}")(at {x} {y} 0)(unit 1)'
               f'(exclude_from_sim no)(in_bom yes)(on_board yes)(dnp no){uid(ref)}',
               prop('Reference',ref,x,y-h-5.08),prop('Value',value,x,y-h-2.54),
               prop('Footprint',fp,x,y,True),prop('Datasheet',doc,x,y,True),prop('MPN',mpn,x,y,True)]
        for (i,name,dx,dy),net in zip(coords,nets):
            key=f'{ref}.{i}'
            parts.append(f'(pin "{i}"{uid(key)})')
            if net=='NC':
                drawing.append(f'(no_connect(at {x+dx:g} {y-dy:g}){uid(key+"nc")})')
            else:
                drawing.append(label(net,x+dx,y-dy,dx>0,key))
            rows.append([ref,mpn,i,name,net,fp or 'HOLD'])
        parts.append(f'(instances(project "Interaction"(path "/{root}"(reference "{ref}")(unit 1)))))')
        drawing.append(''.join(parts))

    line(16,390,578,390)
    note(18,397,"14     STEREO CAPTURE     /     SHARED DATA",2.25)
    note(209,397,"15     SPEAKER     /     FLOATING PAIR",2.25)
    note(390,397,"16     E-PAPER     /     ONE SPI DEVICE",2.25)
    line(200,395,200,505)
    line(380,395,380,505)
    for i,(x,lr) in enumerate([(66.04,'GND'),(151.13,'PI_3V3')]):
        place(f'U{9+i}','Mic',x,421.64,MIC,f'GND NC WS MIC_EN {lr} BCLK MIC_SD PI_3V3')
        note(x-17,434,'LEFT    /    LR low' if not i else 'RIGHT    /    LR high')
        place(f'C{14+i}','Small',x,449.58,'100n','PI_3V3 GND')
    place('R24','Res',55.88,471.17,'1k','MIC_EN GND')
    place('R25','Res',107.95,471.17,'100k','MIC_SD GND')
    place('R26','Res',55.88,492.76,'1k','MIC_EN LAMP_A')
    place('D11','Led',107.95,492.76,'APT1608SURCK','GND LAMP_A')
    place('R29','Res',163.83,471.17,'33R','PCM_CK BCLK')
    place('R30','Res',163.83,492.76,'33R','PCM_WS WS')
    place('U11','Amp',257.81,427.99,AMP,
          'SPK_SD GAIN GND AMP_EN NC NC SYS_5V SYS_5V SPK_P SPK_N GND NC NC WS GND BCLK GND')
    place('J9','Speaker',345.44,425.45,'B2B-PH-SM4-TB','SPK_P SPK_N')
    note(315,439,"8 ohm     /     Neither lead grounded")
    place('R27','Res',257.81,464.82,'10k','AMP_EN GND')
    place('R28','Res',341.63,464.82,'100k','SYS_5V GAIN')
    place('C16','Small',257.81,488.95,'100n','SYS_5V GND')
    place('C17','Bulk',341.63,488.95,'10u','SYS_5V GND')
    place('J10','Display',447.04,429.26,'2.54-8PLT',
          'PI_3V3 GND EP_SDI EP_SCK EP_CS_N EP_DC EP_RST_N BUSY_RAW')
    note(473,415,"GDEM0189T61    /    200 x 152")
    note(473,421,"DESPI-C02    /    3.3 V only")
    note(473,427,"P2 order provisional. Key both ends.")
    note(473,433,"SPI0    /    CE0 only    /    no MISO")
    note(473,439,"J1.31 reads BUSY via R34.")
    place('R31','Res',433.07,464.82,'33R','EP_TX EP_SDI')
    place('R32','Res',499.11,464.82,'33R','EP_CK EP_SCK')
    place('R33','Res',557.53,464.82,'10k','PI_3V3 EP_CS_N')
    place('C18','Small',433.07,488.95,'100n','PI_3V3 GND')
    place('C19','Bulk',499.11,488.95,'10u','PI_3V3 GND')
    place('R34','Res',557.53,488.95,'1k','EP_BUSY BUSY_RAW')
    line(16,505,578,505)
    note(18,512,"U9 and U10 share GPIO20. GPIO5 controls capture and the red indicator.")
    note(18,518,"Clocks from GPIO18 and GPIO19. Two 32-bit slots at 48 kHz.")
    note(210,512,"GPIO21 sends mono. GPIO22 enables U11. Keep GPIO16 for USB.")
    note(210,518,"Footprints and assembly review pending. No layout release.")
    note(390,512,"Keep the screen away from the mic ports and compass.")
    note(390,518,"Status is retained without power. D11 follows MIC_EN.")
    source = source.replace('(sheet_instances','\n'.join(drawing)+'\n(sheet_instances')
    lib='(kicad_symbol_lib(version 20241209)(generator "roller_voice")\n'+'\n'.join(library)+'\n)\n'
    def csv_text(header, data):
        stream=io.StringIO()
        csv.writer(stream,lineterminator='\n').writerows([header,*data])
        return stream.getvalue()
    return {'Interaction.kicad_sch':source,'Voice.kicad_sym':lib,
            'gpio.csv':csv_text(['J1','BCM','R09_function','proposed_net','use'],PINS),
            'additions.csv':csv_text(['reference','candidate_mpn','pin','name','net','footprint'],rows)}


if __name__=='__main__':
    import sys
    for filename, data in draft().items():
        dest=HERE/filename
        if '--write' in sys.argv:
            dest.write_bytes(data.encode())
        assert dest.read_text(encoding='utf8')==data, filename
