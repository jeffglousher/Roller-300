"""Build a review-only integrated schematic from the live R09 source. No layout edits."""
import csv
import io
from pathlib import Path
import re
from uuid import NAMESPACE_URL, uuid5

HERE = Path(__file__).resolve().parent
R09 = HERE.parent / 'hub-r09'
TITLE = 'Roller 300   /   USB speech array   +   removable status panel'
PINS = [
    (19,10,'MOSI','P_TX','SPI0 write to U9'),
    (23,11,'SCLK','P_CK','SPI0 clock to U9'),
    (24,8,'CE0','P_CS_N','SPI0 CE0 to U9'),
    (7,4,'IO4','P_RST_N','Shared panel reset. Disable 1-Wire'),
    (15,22,'IO22','P_LIGHT','Backlight enable. Software dimming optional'),
    (26,7,'CE1','P_DC','DC. Enable only CE0 on SPI0'),
    (31,6,'IO6','P_IRQ','Touch interrupt input. Disable internal pulls'),
]
TYPES = {
    'Panel':('J','VCC BL GND SCK MOSI MISO DC RST CS NC NC TP_RST SCL SDA INT NC NC NC','',
             'https://files.waveshare.com/wiki/2.8inch-Capacitive-Touch-LCD/2.8inch_Capacitive_Touch_LCD_Sch.pdf'),
    'Driver':('U','OE1_N 1A1 2Y4 1A2 2Y3 1A3 2Y2 1A4 2Y1 GND 2A1 1Y4 2A2 1Y3 2A3 1Y2 2A4 1Y1 OE2_N VCC',
              'Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm','https://www.ti.com/lit/ds/symlink/sn74lvc244a.pdf'),
    'Res': ('R','1 2','Resistor_SMD:R_0603_1608Metric',''),
    'Small': ('C','1 2','Capacitor_SMD:C_0603_1608Metric',''),
    'Bulk': ('C','1 2','Capacitor_SMD:C_0805_2012Metric','')
}
STOCK = {'4k7':'RC0603FR-074K7L', '1k':'RC0603FR-071KL', '10k':'RC0603FR-0710KL', '100k':'RC0603FR-07100KL',
         '33R':'RC0603FR-0733RL', '100n':'CL10B104KO8NNNC', '10u':'CL21A106KAYNNNE'}


def uid(key):
    return f'(uuid "{uuid5(NAMESPACE_URL,"roller300/interaction-02/"+key)}")'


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
    cols = 2 if kind in ('Driver',) else 1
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
        if kind=='Driver':
            mode = ('power_in' if n in (10,20) else 'tri_state' if name[1]=='Y' else 'input')
        body.append(f'(pin {mode} line(at {x:g} {y:g} {180 if x>0 else 0})(length 2.54)'
                    f'(name "{name}"{fx(1)})(number "{n}"{fx(1)}))')
    return ''.join(body)+'))'


def draft():
    source = (R09/'Hub.kicad_sch').read_text(encoding='utf8')
    root = re.search(r'\(uuid "([^"]+)"',source)[1]
    source = source.replace('(paper "A2")','(paper "User" 594 558)')
    source = re.sub(r'^\(title_block.*$', f'(title_block(title "{TITLE}")(rev "I2")(date "2026-12-29")'
                    '(company "Engineering draft   /   NO PCB   /   DO NOT ORDER"))',source,flags=re.M)
    source = source.replace('(project "Hub"', '(project "Interaction2"')
    for ref in ('U2','C3','C4','R2'):
        source,n=re.subn(r'\(dnp yes\)(?=\(uuid "[^"]+"\)\n\(property "Reference" "'+ref+'")',
                         '(dnp no)',source)
        assert n==1, ref
    for old,new in [
        ('PI SENSOR CARRIER                                            09     /     ALL PARTS ON TOP',
         'PI SENSOR CARRIER                                            I2     /     PROPOSAL ONLY'),
        ('Pi pull-ups. GPIO27 enables A. B unpopulated.',
         'GPIO27 enables depth. GPIO25 enables the panel.'),
        ('Each breakout must provide local pull-ups. Verify rise time, bus capacitance and power sequencing.',
         'Depth A needs local pull-ups. B has R29/R30. Check rise times and power sequencing.'),
        ('Use one stock SH4 cable per optical module.',
         'J2 uses SH4. Panel uses J9 only.'),
        ('B    /    DNP with U2 R2 C3 C4     •     0x29','B   /   J3 empty. Bus assigned to touch.'),
        ('06    /    RANGE B     •     DNP GROUP','06    /    DISPLAY SUPPLY    +    TOUCH'),
        ('08     RANGE SUPPLY     /     0x41','08     DEPTH + PANEL     /     0x41'),
        ('10    USB 2.0     /     PI HOST TO CAMERA','10    USB 2.0     /     HUB TO CAMERA'),
        ('J8 host end at Pi. Keep OTG_RAW separate from SYS_5V.',
         'J8 from powered hub. Isolate OTG_RAW from SYS_5V.')]:
        assert old in source,old
        source=source.replace(old,new)
    for pin,bcm,old,net,use in PINS:
        x = 40.64 if pin%2 else 76.2
        y = 53.34 + ((pin-1)//2)*2.54
        match = re.escape(f'(no_connect(at {x:g} {y:g})') + r'\(uuid "[^"]+"\)\)'
        source,n = re.subn(match, label(net,x,y,pin%2==0,'J1.'+str(pin)),source)
        assert n==1, ('R09 J1 pin no longer available',pin)
    library = [symbol(k) for k in TYPES]
    library.append('(symbol "Return"(power)(in_bom no)(on_board no)'
                   +prop('Reference','#FLG',0,0,True)+prop('Value','Return',0,2.54)
                   +'(symbol "Return_1_1"(pin power_out line(at 0 0 90)(length 0)'
                   +'(name "GND" (effects(font(size 1 1))(hide yes)))'
                   +'(number "1"(effects(font(size 1 1))(hide yes))))))')
    embedded = '\n'.join(sym.replace('(symbol "', '(symbol "PanelIO:', 1) for sym in library)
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
        parts=[f'(symbol(lib_id "PanelIO:{kind}")(at {x} {y} 0)(unit 1)'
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
        parts.append(f'(instances(project "Interaction2"(path "/{root}"(reference "{ref}")(unit 1)))))')
        drawing.append(''.join(parts))

    # The Pi supplies the common return via the socket. R09 treats ground contacts as passive.
    drawing.append(f'(symbol(lib_id "PanelIO:Return")(at 353.06 477.52 0)(unit 1)'
                   f'(exclude_from_sim no)(in_bom no)(on_board no)(dnp no){uid("return")}'
                   +prop("Reference","#FLG01",353.06,477.52,True)+prop("Value","Return",353.06,474.98)
                   +f'(pin "1"{uid("return-pin")})(instances(project "Interaction2"'
                   f'(path "/{root}"(reference "#FLG01")(unit 1)))))')
    drawing.append(label("GND",353.06,477.52,True,"J1return"))
    line(16,390,578,390)
    note(18,397,"14    FULL DUPLEX AUDIO     /     OFF BOARD",2.1)
    note(200,397,"15    POWERED DOWN ISOLATION    /    SPI0",2.1)
    note(403,397,"16    REMOVABLE PANEL    /    3.3 V",2.1)
    line(192,395,192,511)
    line(394,395,394,511)
    for i,t in enumerate([
        "Pi Zero 2 W     /     USB data port in host role",
        "      OTG adapter to self-powered high-speed USB hub",
        "      A    /    J8 Micro-B input to protected J7 thermal port",
        "      B    /    USB-C to reSpeaker XVF3800 44 mm",
        "                 Vendor USB audio + DOA_VALUE. No I2S jumper.",
        "                 JST to floating 4 ohm speaker. Limit output.",
        "                 Mute LED lights when muted. Boots live.",
        "Power    /    New regulated 5 V hub feed still unqualified",
        "Verify port current, no backfeed, camera start and reset.",
        "Thermal and voice can both drop on hub failure.",
        "No USB audio connection to Pixracer or servo rails.",
        "Leave BCM 18, 19, 20, 21 and 5 unassigned."
    ]):
        note(19,409+8*i,t,1.57)
    place('U9','Driver',259.08,426.72,'SN74LVC244APWR',
          'GND P_TX NC P_CK P_IRQ P_CS_N DISP_BL P_DC DISP_RST_N GND '
          'P_RST_N DISP_DC P_LIGHT DISP_CS_N TP_IRQ SCK_SRC GND TX_SRC GND V3B')
    place('C14','Small',347.98,421.64,'100n','V3B GND')
    place('R24','Res',347.98,440.69,'10k','PI_3V3 P_CS_N')
    place('R25','Res',242.57,463.55,'33R','SCK_SRC DISP_CK')
    place('R26','Res',335.28,463.55,'33R','TX_SRC DISP_TX')
    place('R27','Res',242.57,485.14,'10k','P_LIGHT GND')
    place('R28','Res',335.28,485.14,'10k','V3B TP_IRQ')
    note(200,503,"U2 via BCM25. Configure idle levels before V3B. Confirm R28 with panel IRQ type.")
    place('J9','Panel',443.23,431.80,'18P 0.5 mm HOLD',
          'V3B DISP_BL GND DISP_CK DISP_TX NC DISP_DC DISP_RST_N DISP_CS_N '
          'NC NC DISP_RST_N SCL_B SDA_B TP_IRQ NC NC NC')
    place('C15','Bulk',528.32,417.83,'10u','V3B GND')
    place('C16','Small',528.32,438.15,'100n','V3B GND')
    place('R29','Res',441.96,474.98,'4k7','V3B SDA_B')
    place('R30','Res',528.32,474.98,'4k7','V3B SCL_B')
    note(404,491,"J9 to Waveshare 2.8 capacitive L3. Confirm 1:1 flex and shared reset.")
    note(404,497,"Isolate U3.B before power off. Check pull-ups and flex rise time.")
    note(404,503,"No MISO. Only one panel. No spare range port on channel B.")
    line(16,511,578,511)
    note(18,518,"I2   /   Architecture review only. No board routing, production footprints or power release.")
    note(200,518,"U5 now measures depth and panel together. Panel power counts against the Pi budget.")
    note(404,518,"Touch cannot drive Roller.")
    source = source.replace('(sheet_instances','\n'.join(drawing)+'\n(sheet_instances')
    lib='(kicad_symbol_lib(version 20241209)(generator "roller_panel")\n'+'\n'.join(library)+'\n)\n'
    def csv_text(header, data):
        stream=io.StringIO()
        csv.writer(stream,lineterminator='\n').writerows([header,*data])
        return stream.getvalue()
    return {'Interaction2.kicad_sch':source,'PanelIO.kicad_sym':lib,
            'gpio.csv':csv_text(['J1','BCM','R09_function','proposed_net','use'],PINS),
            'additions.csv':csv_text(['reference','candidate_mpn','pin','name','net','footprint'],rows)}


if __name__=='__main__':
    import sys
    for filename, data in draft().items():
        dest=HERE/filename
        if '--write' in sys.argv:
            dest.write_bytes(data.encode())
        assert dest.read_text(encoding='utf8')==data, filename
