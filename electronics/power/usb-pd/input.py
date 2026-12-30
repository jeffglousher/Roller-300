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
add('Q2','MMBT3904','MMBT3904-7-F','Package_TO_SOT_SMD:SOT-23','PPS_N GND DRV_ENABLE',(535,461),(11,41.8,0),'B E C')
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
 ('1u','CL10B105KO8NNNC','DRV_ENABLE GND',11.8,46,0)],28):
    row('C'+str(i),val,mp,'Capacitor_SMD:C_'+('0805_2012' if i==30 else '0402_1005' if i in (31,32) else '0603_1608')+'Metric',n,(x,y,a))
for i,(v,m,n,x,y,a) in enumerate([
 ('1K','1001','VBUS_F VSENSE',14.14,9.60,-90),
 ('1K','1001','PACK_SAFE DISCH',14.6,21.65,90),
 ('100K','1003','VBUS_F PASS_GATE',14.55,17.8,-90),
 ('22K','2202','SINK_N PASS_GATE',12,18.3,0),
 ('100R','1000','PASS_GATE SLEW',11.4,20.2,180),
 ('10K','1002','HOST_3V3 ALERT_N',10.5,24,0),
 ('10K','1002','RUN_CMD DRV_ENABLE',11.7,48.2,0),
 ('47K','4702','DRV_ENABLE GND',14.1,45.5,90),
 ('22K','2202','RUN_CMD PPS_N',7.8,41.7,90),
 ('100K','1003','PPS_N GND',8,45.5,0)],16):
    row('R'+str(i),v,'RC0603FR-07'+{'1000':'100R','1001':'1K','1002':'10K','2202':'22K','4702':'47K','1003':'100K'}[m]+'L' if i!=16 else 'RC0402FR-071KL','Resistor_SMD:R_0603_1608Metric' if i!=16 else 'Resistor_SMD:R_0402_1005Metric',n,(x,y,a))
for i,(net,x,y,a) in enumerate([('CC1',3.5,21.1,180),('CC2',2.75,23.3,180),('VBUS',7,22.1,-90)],1):
    row('D'+str(i),'PESD24','PESD24VL1BA','Diode_SMD:D_SOD-323',net+' GND',(x,y,a))
add('TP1','ALERT','PCB land','TestPoint:TestPoint_Pad_D1.0mm','ALERT_N',(458,462),(13.42,25.1,0),'IRQ')
add('TP2','PPS','PCB land','TestPoint:TestPoint_Pad_D1.0mm','PPS_N',(458,484),(5.4,41.4,0),'PPS')

