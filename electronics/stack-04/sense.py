"""Verify the existing Pixracer monitor against KiCad's schematic netlist and the routed board's pads."""
import csv,re,hashlib,json
from pathlib import Path
import tempfile,subprocess,xml.etree.ElementTree as ET,os
exe=Path(os.environ['LOCALAPPDATA'])/'Programs/KiCad/10.0/bin/kicad-cli.exe'
d=Path(__file__).resolve().parent
g=d.parent/'power/rev-g'
with tempfile.TemporaryDirectory(dir=d) as tmp:
    net=Path(tmp)/'g.xml'
    subprocess.run([exe,'sch','export','netlist','--format','kicadxml','-o',net,g/'Power.kicad_sch'],check=True)
    tree=ET.parse(net)
vals={i.attrib['ref']:i.findtext('value') for i in tree.findall('.//components/comp')}
pins={(v.get('ref'),v.get('pin')):n.get('name').lstrip('/') for n in tree.findall('.//nets/net') for v in n.findall('node')}
wanted={
    'J1':'FC_5V3 FC_5V3 I_SENSE V_SENSE GND GND',
    'U1':'BUS_ALL BUS_ALL BUS_ALL Net-(U1-SH-) Net-(U1-SH-) GND GND GND I_RAW FC_5V3 GND Net-(U1-SH+) Net-(U1-SH+) PACK_SAFE PACK_SAFE PACK_SAFE',
    'U2':'I_DIV Net-(U2-D1) FC_PG GND V_DIV Net-(U2-D2) FC_PG FC_5V3 GND',
    'R1':'I_RAW I_DIV','R2':'I_DIV GND','R3':'BUS_ALL Net-(R3-Pad2)','R4':'Net-(R3-Pad2) V_DIV',
    'R5':'V_DIV GND','R6':'V_DIV GND','R8':'Net-(U2-D1) I_SENSE','R9':'Net-(U2-D2) V_SENSE',
}
assert __debug__
table={(r['Ref'],r['Pin']):r['Net'] for r in csv.DictReader((g/'pins.csv').read_text(encoding='utf-8-sig').splitlines())}
pcb=(g/'Power.kicad_pcb').read_text(encoding='utf8')
pads={}
for part in pcb.split('\n\t(footprint ')[1:]:
    ref=re.search(r'\(property "Reference" "([^"]+)"',part)[1]
    if ref not in wanted:continue
    for pad in part.split('\n\t\t(pad "')[1:]:
        pin=pad.split('"',1)[0]
        net=re.search(r'\(net "([^"]+)"',pad.split('\n\t\t)',1)[0])
        if pin and net:
            key=ref,pin
            v=net[1].lstrip('/')
            assert pads.setdefault(key,v)==v
for ref,names in wanted.items():
    for i,v in enumerate(names.split(),1):
        key=ref,str(i)
        assert pins[key]==v==pads[key]==table[key],(key,pins[key],pads[key],table[key],v)
assert vals['U1']=='INA250A2PWR' and vals['U2']=='TMUX2821DSGR'
def r(n):return float(vals['R'+str(n)].replace('k','.')) # kilohms
iv=(r(1)+r(2))/r(2)/.500
vm=1+(r(3)+r(4))*(1/r(5)+1/r(6))
assert abs(iv-4)<1e-6 and abs(vm-10.27273)<1e-5
data=dict(kicad=subprocess.check_output([exe,'version'],text=True).strip(),
    sha256={file:hashlib.sha256((g/file).read_bytes()).hexdigest() for file in ['Power.kicad_sch','Power.kicad_pcb','pins.csv']},
    checked_pins=sum(len(l.split()) for l in wanted.values()),components={n:vals[n] for n in wanted},
    pin_order=wanted,current_A_per_V=iv,voltage_multiplier=vm,pin3_at_5A_V=5/iv,pin4_at_14V_V=14/vm,
    scope='Board-side PD draw. FC_PG must enable the switches. Nominal divider values, before ADC and load error. No pack SOC or dock current.')
(d/'sense.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
print(data['kicad'],data['checked_pins'],iv,vm)
