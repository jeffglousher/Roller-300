# Executed by circuit.py. Pin numbers follow the QFN version of DS15023.
pinmap={'J2':dict(enumerate('A1 A4 A5 A6 A7 A8 A9 A12 B1 B4 B5 B6 B7 B8 B9 B12 SH'.split(),1))}
pdloc={};pos={}
def add(r,v,mp,fp,nets,loc,p,names='',types=''):
    part(r,v,mp,fp,nets,names,types);pdloc[r]=loc;pos[r]=p
add('J2','USB-C PD IN','USB4105-GF-A','Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal',
    'GND VBUS CC1 NC NC NC VBUS GND GND VBUS CC2 NC NC NC VBUS GND GND',(47,467),(3.675,14,-90),
    'GND VBUS CC1 DP DM SB1 VBUS GND GND VBUS CC2 DP DM SB2 VBUS GND SHIELD','ss'+'p'*15)
add('U5','STUSB4531','STUSB4531QTR','RollerBoard:ST4531',
    'VBUS_F CC1 CC2 PPS_N NC PD_SCL PD_SDA ALERT_N GND SINK_N DISCH GND VSENSE NC V1V2 V2V7',(125,467),(12,14,0),
    'VDD CC1 CC2 GPOD HVO2 SCL SDA ALERT ADD0 VBUS_EN DISCH GND VBUS_VS HVO1 VREG12 VREG27','wppccipcipcgpcoo')
add('J9','PD I2C','BM04B-SRSS-TB','Connector_JST:JST_SH_BM04B-SRSS-TB_1x04-1MP_P1.00mm_Vertical',
    'GND HOST_3V3 PD_SDA PD_SCL',(458,434),(12.5,3,180),'GND HOST SDA SCL')
add('J10','RUN GPIO','61300311121','Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical',
    'RUN_CMD NC GND',(535,434),(9.4,52,90),'RUN OPEN GND')
add('Q2','MMBT3904','MMBT3904-7-F','Package_TO_SOT_SMD:SOT-23','PPS_N GND FAULT_N',(535,461),(11,41.8,0),'B E C')
def row(r,v,mp,foot,pair,xy):
    i=sum(ref[0] in 'FRCD' for ref in pos)
    add(r,v,mp,foot,pair,(190+(i//6)*57,432+(i%6)*13),xy)
row('F5','7A HOLD','SF-1206F700-2','Fuse:Fuse_1206_3216Metric','VBUS VBUS_F',(11.1,7,0))
for i,(val,mp,n,x,y,a) in enumerate([
 ('1u','CL10B105KO8NNNC','V2V7 GND',10.8,10,90),
 ('1u','CL10B105KO8NNNC','V1V2 GND',12.65,10,90),
 ('1u','GRM21BR71H105KA12L','VBUS_F GND',16,7,0),
 ('330p','GRM1555C1H331JA01D','CC1 GND',9.05,12.3,90),
 ('330p','GRM1555C1H331JA01D','CC2 GND',9.05,16.1,-90),
 ('100n','CL10B104KB8NNNC','SLEW PACK_SAFE',11.4,22.1,0),
 ('10n','CL10B103KB8NNNC','DRV_ENABLE GND',11.8,46,0)],28):
    row('C'+str(i),val,mp,'Capacitor_SMD:C_'+('0805_2012' if i==30 else '0402_1005' if i in (31,32) else '0603_1608')+'Metric',n,(x,y,a))
for i,(v,m,n,x,y,a) in enumerate([
 ('1K','1001','VBUS_F VSENSE',14.14,9.60,-90),
 ('1K','1001','PACK_SAFE DISCH',14.6,21.65,90),
 ('100K','1003','VBUS_F PASS_GATE',14.55,17.8,-90),
 ('22K','2202','SINK_N PASS_GATE',12,18.3,0),
 ('100R','1000','PASS_GATE SLEW',11.4,20.2,180),
 ('10K','1002','HOST_3V3 ALERT_N',10.5,24,0),
 ('10K','1002','PERMIT DRV_ENABLE',11.7,48.2,0),
 ('47K','4702','DRV_ENABLE GND',14.1,45.5,90),
 ('22K','2202','FC_5V3 PPS_N',7.8,41.7,90),
 ('100K','1003','PPS_N GND',8.35,45.5,0)],16):
    row('R'+str(i),v,'RC0603FR-07'+{'1000':'100R','1001':'1K','1002':'10K','2202':'22K','4702':'47K','1003':'100K'}[m]+'L' if i!=16 else 'RC0402FR-071KL','Resistor_SMD:R_0603_1608Metric' if i!=16 else 'Resistor_SMD:R_0402_1005Metric',n,(x,y,a))
for i,(net,x,y,a) in enumerate([('CC1',3.5,21.1,180),('CC2',2.75,23.3,180),('VBUS',7,22.1,-90)],1):
    row('D'+str(i),'PESD24','PESD24VL1BA,115','Diode_SMD:D_SOD-323',net+' GND',(x,y,a))
add('TP1','ALERT','PCB land','TestPoint:TestPoint_Pad_D1.0mm','ALERT_N',(458,462),(13.42,25.1,0),'IRQ')
add('TP2','PPS','PCB land','TestPoint:TestPoint_Pad_D1.0mm','PPS_N',(458,484),(5.4,41.4,0),'PPS')
# Rev F, all populated top. No additional user harness or local firmware.
sot='Package_TO_SOT_SMD:'
tss='Package_SO:TSSOP-14_4.4x5mm_P0.65mm'
cap='Capacitor_SMD:C_0603_1608Metric'
res='Resistor_SMD:R_0603_1608Metric'
add('U6','TPS2549','TPS2549RTER','Package_DFN_QFN:WQFN-16-1EP_3x3mm_P0.5mm_EP1.68x1.68mm',
    'PI_RAW NC NC COMP PI_RAW GND GND PI_RAW NC NC NC PI_OUT FAULT_N GND NC ILIM GND',
    (55,579),(73.575,18.96,90),
    'IN DMOUT DPOUT CS EN CTL1 CTL2 CTL3 STATUS DPIN DMIN OUT FAULT GND ILIM_LO ILIM_HI EP','wppciiiicppscgipg')
add('R26','1K30','RT0603BRD071K3L',res,'PI_RAW COMP',(133,562),(67.1,36.28,180))
add('R27','19K1','RT0603BRD0719K1L',res,'ILIM GND',(133,576),(69.4,19.71,180))
add('C35','100n',caps['100n'][0],cap,'PI_RAW GND',(133,590),(69.4,21.57,180))
for i,y in [(42,16.7),(43,20.6)]:
    add('C'+str(i),'47u','GRM32ER71A476KE15L','Capacitor_SMD:C_1210_3225Metric','PI_OUT GND',
        (134,604+(i-42)*13),(80, y,0))
add('U7','74HCT74','74HCT74PW,118',tss,
    'FAULT_N FC_5V3 EDGE FC_5V3 ARMED NC GND NC NC FC_5V3 GND GND FC_5V3 FC_5V3',
    (247,581),(79.4,41.25,0),'1RD 1D 1CP 1SD 1Q 1QN GND 2QN 2Q 2SD 2CP 2D 2RD VCC','iiiioogooiiiiw')
add('U8','LM339B','LM339BIPWR',tss,
    'FAULT_N FAULT_N FC_5V3 RAMP L_MON RAMP R_MON REF40 CUT_MON REF40 PI_MON GND FAULT_N FAULT_N',
    (331,581),(69.1,43,0),'OUT1 OUT2 VCC IN2- IN2+ IN1- IN1+ IN3- IN3+ IN4- IN4+ GND OUT4 OUT3','ccwiiiiiiiigcc')
add('U9','ADM803L','ADM803LAKSZ-REEL7',sot+'SOT-323_SC-70',
    'GND FAULT_N FC_5V3',(414,574),(79,35.2,0),'GND RESET VCC','gcw')
add('U10','AHCT1G08','SN74AHCT1G08DBVR',sot+'SOT-23-5',
    'EDGE ARMED GND PERMIT FC_5V3',(503,574),(75.5,48.4,0),'A B GND Y VCC','iigow')
# Offset the wheel sense legs so they pass the zero-output state during start.
for i,(v,n,x,y,a) in enumerate([
    ('10K','RUN_CMD GND',8.55,48,180),
    ('2K2','RUN_CMD RUN_IN',5.91,46.42,90),
    ('10K','FC_5V3 FAULT_N',75.3,35,90),
    ('15K','FC_5V3 REF40',72,36.75,0),
    ('10K','REF40 GND',72,38.5,180),
    ('4K7','DR_IN CUT_MON',14.525,34,0),
    ('1K','CUT_MON GND',73.5,54.2,0),
    ('12K','PI_OUT PI_MON',71.85,32.86,0),
    ('10K','PI_MON GND',71.85,34.66,180),
    ('15K','ARMED RAMP',69.3,47.45,180),
    ('10K','RAMP GND',69.3,49.25,0),
    ('10K','L_PG L_MON',63.1,42.1,0),
    ('9K1','L_MON GND',63.1,43.9,180),
    ('47K','FC_5V3 L_MON',63.1,40.3,0),
    ('10K','R_PG R_MON',63.8,49.4,0),
    ('9K1','R_MON GND',63.8,51.2,180),
    ('47K','FC_5V3 R_MON',63.8,47.6,0)],29):
    add('R'+str(i),v,'RC0603FR-07'+v+'L',res,n,(218+60*((i-29)%6),615+14*((i-29)//6)),(x,y,a))
for i,(x,y,a) in enumerate([(82.4,36.8,180),(67.8,38.25,180),(82.6,34.9,0),(79.45,47.65,0)],36):
    add('C'+str(i),'100n',caps['100n'][0],cap,'FC_5V3 GND',(64,614+12*(i-36)),(x,y,a))
add('C40','4u7','GRM21BR71E475KA73L','Capacitor_SMD:C_0805_2012Metric','RAMP GND',(122,630),(69.5,51.45,0))
add('C41','100n',caps['100n'][0],cap,'CUT_MON GND',(122,643),(73.5,52.45,0))
# TPS259474L, positive power path and conditioned open-drain PG on each side.
# Pairs use the same local placement for timing and current sensing.
for j,(side,x) in enumerate([('L',49.0),('R',57.0)]):
    y=44.6
    sy=727+34*j
    add('U'+str(11+j),'TPS259474L','TPS259474LRPWR','RollerBoard:RPW0010A',
        f'EF_EN EF_OV {side}_PG EF_EN DRIVE {side}_PWR NC GND {side}_ILM {side}_TMR',
        (54,sy),(x,y,0),'EN OVLO PG PGTH IN OUT DVDT GND ILM ITIMER','iiciwspgpp')
    add('R'+str(46+j),'1K65','RT0603BRD071K65L',res,side+'_ILM GND',(118,sy-7),(x+2.99,y+.05,0))
    add('R'+str(48+j),'5K1','RC0603FR-075K1L',res,side+'_PWR '+side+'_PG',(118,sy+7),(x-2.51,y+2.4,90))
    add('C'+str(44+j),'100n',caps['100n'][0],cap,side+'_TMR GND',(181,sy-7),(x+2.99,y-1.75,0))
    add('C'+str(46+j),'1u',caps['1u'][0],cap,side+'_PWR GND',(181,sy+7),(x+1.16,47.08,0))
    add('C'+str(48+j),'1u',caps['1u'][0],cap,'DRIVE GND',(244,sy-7),(x-1.7,41.55,180) if j==0 else (57.48,41.1,0))
    add('D'+str(4+j),'PMEG3030CER','PMEG3030CERX','Diode_SMD:Nexperia_CFP3_SOD-123W',
        side+'_PWR GND',(244,sy+7),(x+1.21,49.0,0),'K A')
for i,(v,n,xy) in enumerate([
    ('10K','PERMIT EF_EN',(38.2,51.2,0)),
    ('10K','EF_EN GND',(38.2,53,180)),
    ('38K3','DRIVE EF_OV',(50.7,41.1,0)),
    ('10K','EF_OV GND',(53.95,41.1,0))],50):
    add('R'+str(i),v,'RT0603BRD07'+v+'L' if i>=52 else 'RC0603FR-07'+v+'L',res,n,
        (322+75*((i-50)//2),729+16*((i-50)%2)),xy)
add('C50','33n','CL10B333KB8NNNC',cap,'PI_RAW COMP',(186,562),(67.1,32.6,180))
add('U13','74AHCT1G17','74AHCT1G17GVH',sot+'SOT-23-5',
    'NC RUN_IN GND EDGE FC_5V3',(452,732),(3.12,44.45,180),'NC A GND Y VCC','pigow')
add('C51','100n',caps['100n'][0],cap,'FC_5V3 GND',(503,732),(3.35,47.15,0))
