"""R09 additions. Positions from rear left as drawn in KiCad (mm)."""
from pathlib import Path
import csv,uuid,re,json,shutil
here=Path(__file__).resolve().parent
base=here.parent/'hub-r07'
def uid(tag):return str(uuid.uuid5(uuid.NAMESPACE_URL,'roller-300-r08/'+tag))
def read(fn):return (base/fn).read_text('utf-8-sig')
def out(fn,s):(here/fn).write_text(s,encoding='utf8')
def table(fn):return list(csv.DictReader(read(fn).splitlines()))
def writecsv(fn,rows):
    with (here/fn).open('w',encoding='utf8',newline='') as f:csv.writer(f).writerows(rows)
parts={}
def part(ref,val,mpn,fp,x,y,a,nets,names=None,dnp=False):
    pins=nets.split()
    functions=names.split() if names else [str(j+1) for j in range(len(pins))]
    if len(functions)!=len(pins):raise ValueError(ref)
    links={}
    for i,(net,name) in enumerate(zip(pins,functions)):
        num,_,label=name.partition(':')
        links[num if label else str(i+1)]=(label or name,net)
    parts[ref]=(val,mpn,fp,x,y,a,links,dnp)
def res(i,v,u,vv,x,y,a=0,dnp=False):
    part('R'+str(i),v,'RC0603FR-07'+v+'L','Resistor_SMD:R_0603_1608Metric',x,y,a,u+' '+vv,dnp=dnp)
def cap(i,v,net,x,y,a=0):
    size,mpn={'100n':('0603_1608','CL10B104KO8NNNC'),'10u':('0805_2012','CL21A106KAYNNNE')}[v]
    part('C'+str(i),v,mpn,'Capacitor_SMD:C_'+size+'Metric',x,y,a,net+' GND')
ios={32:'PWM_FWD',33:'PWM_FLOOR',36:'USB_EN',37:'USB_FAULT_N',16:'RPM_L',18:'RPM_R'}
for j,(bank,x,xx) in enumerate([('FWD',65,59),('FLOOR',76,70)]):
    gate='G_'+bank
    part('Q'+str(1+j),'AO3400A','AO3400A','Package_TO_SOT_SMD:SOT-23',x,44,0,gate+' GND K_'+bank,'G S D')
    res(8+j*2,'1K','PWM_'+bank,gate,xx,42.5)
    res(9+j*2,'10K',gate,'GND',xx,45.5,180)
for i,(x,y,rx,ry) in enumerate([(14,93.25,10,69),(72,93.25,76,69),(21,64,16,64),(65,64,70,64),(21,84,17,68),(65,84,69,68)],1):
    front=i<=2
    name='APA3010VWF/A' if front else 'APTR3216QWF/D'
    an='A'+str(i)
    part('D'+str(i),name,name,'Roller:Front' if front else 'Roller:Floor',x,y,0,('K_FWD ' if front else 'K_FLOOR ')+an,'K A')
    res(11+i,'220R','SYS_5V',an,rx,ry)
for i,(x,k) in enumerate([(4.5,'L'),(81.5,'R')]):
    part('J'+str(5+i),'RPM_'+k,'BM03B-SRSS-TB','Connector_JST:JST_SH_BM03B-SRSS-TB_1x03-1MP_P1.00mm_Vertical',x,9,90,'GND PI_3V3 TACH_'+k,'GND 3V3 IN',True)
    res(18+i,'1K','TACH_'+k,'RPM_'+k,x,14,0,True)
part('J7','USB-C OUT','USB4145-03-0170-C','Roller:USB4145',43,84.5,0,
     'GND CAM_5V CC1 DP DM NC CAM_5V GND GND CAM_5V NC DM DP CC2 CAM_5V GND GND',
     'A1:GND A4:VBUS A5:CC1 A6:DP A7:DM A8:SBU1 A9:VBUS A12:GND B12:GND B9:VBUS B8:SBU2 B7:DM B6:DP B5:CC2 B4:VBUS B1:GND SH:SH')
part('J8','PI USB IN','105133-0001','Connector_USB:USB_Micro-B_Molex-105133-0001',9.9,38.4,180,
     'OTG_RAW DM DP NC GND GND','VBUS DM DP ID GND SH:SH')
part('U7','TPS25810','TPS25810RVCR','Package_DFN_QFN:Texas_RVC0020A_WQFN-20-1EP_3x4mm_P0.5mm_EP1.6x2.6mm',8,55,0,
     'USB_FAULT_N OTG_LIM OTG_LIM OTG_LIM OTG_LIM OTG_LIM GND GND REF_RTN REF CC1 GND CC2 CAM_5V CAM_5V NC NC NC NC NC GND',
     'FAULT_N IN1 IN1 IN2 AUX EN CHG CHG_HI REF_RTN REF CC1 GND CC2 OUT OUT DEBUG AUDIO POL UFP LD_DET EP')
part('U8','TPS2553-1','TPS2553DBVR-1','Package_TO_SOT_SMD:SOT-23-6',6,44,0,
     'OTG_RAW GND USB_EN USB_FAULT_N ILIM OTG_LIM','IN GND EN FAULT_N ILIM OUT')
res(20,'43K2','ILIM','GND',8.30,46.5,0)
res(21,'100K','REF_RTN','REF',11.5,57.9,0)
res(22,'10K','USB_EN','GND',2.55,45,90)
res(23,'10K','USB_FAULT_N','PI_3V3',16.2,35.2,0)
cap(10,'100n','OTG_RAW',3.55,40.45)
cap(11,'10u','OTG_LIM',4.2,54.6,-90)
cap(12,'10u','CAM_5V',36,83,90)
part('C13','220u 10V','T520V227M010ATE045','Capacitor_Tantalum_SMD:CP_EIA-7343-20_Kemet-V',8,50,180,'OTG_LIM GND','POS NEG')
for i,(n,x,y,a) in enumerate([('DP',42.4,79.2,180),('DM',43.6,80.9,0),('CC1',40.3,80.9,180),('CC2',46,88.1,0)],7):
    part('D'+str(i),'ESD','PESD5V0F1BL,315','Diode_SMD:D_SOD-882',x,y,a,n+' GND','IO GND')
