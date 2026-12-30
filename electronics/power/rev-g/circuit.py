"""Build the E04 schematic with the reviewed monitor sheet in place. KiCad 10."""
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
import re, csv, json, os
HERE=Path(__file__).resolve().parent
os.chdir(HERE)
(HERE/'work').mkdir(exist_ok=True)
def save(path,s):Path(path).write_bytes((s.strip()+'\n').encode())
def uid(key):return str(uuid5(NAMESPACE_URL,'roller/E04B/'+key))
def table(path,rows):
    with open(path,'w',newline='',encoding='utf-8') as f:csv.writer(f,lineterminator='\n').writerows(rows)
spec={}
def part(r,v,mp,fp,nets,names='',typ=''):
    spec[r]=(v,mp,fp,nets.split(),(names or ' '.join(str(i+1) for i in range(len(nets.split())))).split(),typ or 'p'*len(nets.split()))
# removed('J2','BAT 3S','XT30UPB-M','Connector_AMASS:AMASS_XT30UPB-M_1x02_P5.0mm_Vertical','GND PACK_IN','NEG POS','ss')
part('Q1','AO4407A','AO4407A','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm','VBUS_F VBUS_F VBUS_F PASS_GATE PACK_SAFE PACK_SAFE PACK_SAFE PACK_SAFE','S S S G D D D D')
part('J3','PI POWER','USB1130-15-A','RollerBoard:USB1130','PI_OUT NC NC GND GND','5V D- D+ GND CASE')
part('J4','DRIVE LOOP','39-28-1023','Connector_Molex:Molex_Mini-Fit_Jr_5566-02A_2x01_P4.20mm_Vertical','BUS_ALL DR_IN','SEND RETURN')
for i,n in enumerate(('LEFT','RIGHT','IN1','IN2'),5):
    part('J'+str(i),n,'61300311121','Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical',
         ('PWM_L' if i%2 else 'PWM_R')+' '+{5:'L_PWR',6:'R_PWR',7:'NC',8:'NC'}[i]+' GND','PWM '+('DRV' if i<7 else 'OPEN')+' GND')
part('U3','TPS54394','TPS54394PWPR','RollerBoard:PWP0016J',
     'BUS_ALL BT1 SW1 GND BUS_ALL FC_PG FB1 GND VREG3 FB2 NC BUS_ALL GND SW2 BT2 BUS_ALL GND',
     'VIN1 BST1 SW1 PGND1 EN1 PG1 FB1 GND REG5 FB2 PG2 EN2 PGND2 SW2 BST2 VIN2 EP','wpopicigoi c igopwg'.replace(' ',''))
part('U4','TPS56628','TPS56628DDAR','Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.95x4.9mm_Mask2.71x3.4mm','DRV_ENABLE FB3 VREG4 NC GND SW3 BT3 DR_IN GND','EN FB REG5 PG GND SW BST VIN EP','iiocgopwg')
for i,out in enumerate(('FC_RAW','PI_RAW','DRIVE'),1):
    key='332' if i==3 else '472'
    part('L'+str(i),'3u3' if i==3 else '4u7','XAL7030-'+key+'MEC','Inductor_SMD:L_Coilcraft_XAL7030-'+key,'SW'+str(i)+' '+out)
    for j,(val,net) in enumerate(zip((['19K6','10K','20K'][i-1],'2K' if i==2 else '3K32'),(out+' FB'+str(i),'FB'+str(i)+' GND'))):
        if i==2 and j==0:net='COMP FB2'
        part('R'+str(8+i*2+j),val,'RT0603BRD07'+val+'L','Resistor_SMD:R_0603_1608Metric',net)
    part('C'+str(24+i),'120p' if i==2 else '68p','GRM1885C1H121JA01D' if i==2 else 'GRM1885C1H680JA01D','Capacitor_SMD:C_0603_1608Metric',out+' FB'+str(i))
caps={'100n':('CL10B104KB8NNNC','0603_1608'),'1u':('CL10B105KO8NNNC','0603_1608'),
      '10u':('GRM32DR71E106KA12L','1210_3225'),'22u':('GRM32ER71C226KE18L','1210_3225')}
for i,row in enumerate(('100n BT1 SW1','100n BT2 SW2','1u VREG3','10u BUS_ALL','10u BUS_ALL','100n BUS_ALL',
                        '22u FC_RAW','22u FC_RAW','22u PI_RAW','22u PI_RAW','100n BT3 SW3','1u VREG4',
                        '10u DR_IN','10u DR_IN','100n DR_IN','22u DRIVE','22u DRIVE','100n BUS_ALL'),5):
    v,net=row.split(' ',1);mp,sz=caps[v]
    part('C'+str(i),v,mp,'Capacitor_SMD:C_'+sz+'Metric',net if ' ' in net else net+' GND')
part('F1','1.5A','046701.5NRHF','Fuse:Fuse_0603_1608Metric','FC_RAW FC_5V3')
exec(Path('input.py').read_text(encoding='utf8'))
def gen():
    sch=Path('../Monitor.kicad_sch').read_text(encoding='utf8').replace('CL10B104KO8NNNC','CL10B104KB8NNNC')
    root=re.search(r'uuid "([^"]+)',sch)[1]
    # Remove virtual off-sheet interface X1 and exactly its five stubs.
    sch=sch.replace('INA250A1','INA250A2').replace('200 mV/A at U1  /  100 mV/A at pin 3  /  10.00 A/V','500 mV/A at U1  /  250 mV/A at pin 3  /  4.00 A/V').replace('AMP_PERVLT = 10.00','AMP_PERVLT = 4.00').replace('Pin 3 = 0.500 V','Pin 3 = 1.250 V')
    x=sch.index('(symbol(lib_id "RollerPower:Board_nets"')
    y=sch.index('\n',sch.index('(text "X1 represents',x))
    assert sch[x:y].count('(wire(')==5
    sch=(sch[:x]+sch[y:]).replace('"A3"','"User" 594 814').replace('project "Monitor"','project "Power"').replace('Battery sensing','USB-C power distribution').replace('Draft A','Layout G').replace('(rev "A")','(rev "G")').replace('2026-12-28','2026-12-29')
    sch=sch.replace('12.6 V and 5 A','14 V and 5 A').replace('1.227 V','1.363 V')
    sch=sch.replace('BATTERY MONITOR','POWER DISTRIBUTION').replace('Analog POWER interface','Three regulated rails')
    syms={};draw=[]
    def title(x,y,s,h=2):
        draw.append(f'(text "{s}"(exclude_from_sim no)(at {x} {y} 0)(effects(font(size {h} {h})(bold yes))(justify left))(uuid "{uid(s)}"))')
    def line(x,y,x1,y1):
        draw.append(f'(polyline(pts(xy {x} {y})(xy {x1} {y1}))(stroke(width 0.25)(type default))(fill(type none))(uuid "{uid(str((x,y,x1,y1)))}"))')
    title(19,150,'Gated USB input    /    see section 09')
    title(19,203,'No direct 20 V input. 14 V PPS target only.',1.6)
    title(420,20,'05    Controller and Pi   /   3 A per channel IC',2.6)
    title(420,168,'06    Drive regulator    /    6 A IC',2.6)
    title(420,288,'07    JR outputs and isolated positive contacts',2.25)
    title(420,341,'IN1 / IN2 center pins open. Only signal and return from FC.',1.6)
    title(16,286,'08    Regulator filters     /     local feedback and branch protection',2.45)
    title(16,382,'F1 to FC POWER    /    U6 to Pi PWR IN    /    U11 and U12 to the wheel plugs',2.0)
    title(16,393,'J4 carries switched positive out and back. Neither pin is ground. Use an independent latching cutoff.',1.8)
    for pts in [(410,14,410,399),(16,278,403,278),(418,156,576,156),(418,278,576,278)]:line(*pts)
    loc={**pdloc,'Q1':(72,176),'U3':(460,66),'J3':(550,50),'U4':(460,202),'J4':(550,188)}
    for k,r in enumerate(['J5','J6','J7','J8']):loc[r]=(449+k%2*87,304+k//2*23)
    for k,r in enumerate(['C8','C9','C10','C22','C7','C5','C6']):loc[r]=(452+k%2*88,102+k//2*15)
    for k,r in enumerate(['C17','C18','C19','C16','C15']):loc[r]=(452+k%2*88,233+k//2*16)
    for k in range(3):
        for j,r in enumerate(['L'+str(1+k),'C'+str([11,13,20][k]),'C'+str([12,14,21][k]),'R'+str(10+2*k),'R'+str(11+2*k),'C'+str(25+k),'F'+str(1+k)]):
            if r in spec:loc[r]=(42+j*53,304+k*26)

    line(16,405,577,405)
    title(17,414,'09    USB-C sink    /    STUSB4531    /    14 V PPS at 5 A requires programmed NVM',2.65)
    title(430,414,'10    Inhibit and service',2.55)
    title(18,512,'Bench hold   /   Block 5 V startup. Never use the default sink profiles. Verify acceptance and current before arm.',1.8)
    title(18,522,'J9    Host-side 3.3 V Qwiic, 0x28.   J10    Dedicated active-high GPIO only. Never use an ordinary servo PWM output.',1.8)
    title(18,532,'U1 measures regulated bus demand. Cell capacity and dock detection require separate evidence. Disarm after any reboot.',1.8)
    line(16,539,577,539)
    title(18,548,'11    Pi current limit     /     lead compensation',2.35)
    title(222,548,'12    Both wheels    /    fresh rising edge plus maintained RUN',2.35)
    title(19,661,'J1    Controller only. Limit total FC branch demand to 0.75 A pending thermal and contact tests.',1.8)
    title(19,670,'J3    Use only the qualified fixed-length power cable. Test the Pi and downstream USB under load and at release.',1.8)
    title(19,679,'FAULT_N clears U7 on a low rail or PPS loss. R38 / R39 / C40 delay the two wheel checks. Keep RUN low during negotiation.',1.8)
    title(19,688,'No heartbeat detector. Independent cutoff J4 required. HOLD for PD programming, fault injection and thermal tests.',1.8)
    line(16,696,577,696)
    title(19,705,'13   Left and right latching breakers   /   TPS259474L   /   RPW0010A',2.5)
    title(19,782,'1.65k sets about 2 A per wheel. 100 nF gives about 84 ms for a continuous overload after startup. Use only the L suffix.',1.8)
    title(19,790,'PG sinks each monitor tap on a breaker trip. PERMIT low clears both eFuses. RUN must return low before a fresh arm.',1.8)
    title(419,753,'U13    Schmitt input for RUN',1.8)
    title(419,762,'After power recovery hold RUN low for 1 s.',1.65)
    title(19,798,'Pulsed or low-current stalls require separate wheel motion feedback. Keep J4 in series. Engineering sample only.',1.8)
    def prop(n,s,x,y,h=False):
        return f'(property "{n}" "{s}"(at {x} {y} 0)(effects(font(size 1.26 1.26)){"(hide yes)" if h else ""}))'
    for ref,(val,mp,foot,ns,names,types) in spec.items():
        assert len(types)==len(names)==len(ns),(ref,types)
        x,y=[round(round(f/1.27)*1.27,3) for f in loc[ref]]
        small=len(ns)==2 and ref[0]!='J'
        w,h=(3.81,1.27) if small else (11.43,round(2.54*(len(ns)+1)/2,2))
        name='E04_'+ref
        a=f'(symbol "{name}" (pin_names(offset 1.02)'+ ('(hide yes))(pin_numbers(hide yes))' if small else ')')+'(in_bom yes)(on_board yes)'
        a+=prop('Reference',ref[0],0,h+4)+prop('Value',name,0,h+1.9)+prop('Footprint',foot,0,0,True)
        rect=f'(rectangle(start {-w} {h})(end {w} {-h})(stroke(width 0.25)(type default))(fill(type background)))'
        if ref[0]=='C':
            rect=''.join(f'(polyline(pts(xy {q} 1.9)(xy {q} -1.9))(stroke(width 0.4)(type default))(fill(type none)))' for q in [-.635,.635])
        if ref in ('D4','D5'):
            # K on pin 1, A on pin 2. Explicit Schottky bar to aid assembly review.
            shapes=['-3.81 0|-1.27 0','1.27 0|3.81 0','-2.03 1.02|-2.03 1.52|-1.27 1.52|-1.27 -1.52|-0.51 -1.52|-0.51 -1.02',
                    '1.27 1.52|-1.27 0|1.27 -1.52|1.27 1.52']
            rect=''.join('(polyline(pts'+''.join('(xy '+p+')' for p in shape.split('|'))+')(stroke(width 0.25)(type default))(fill(type none)))' for shape in shapes)
        a+=f'(symbol "{name}_0_1"{rect})(symbol "{name}_1_1"'
        b=f'(symbol(lib_id "E04:{name}")(at {x} {y} 0)(unit 1)(exclude_from_sim no)(in_bom yes)(on_board yes)(dnp no)(uuid "{uid(ref)}")'
        b+=prop('Reference',ref,x,round(y-h-4,3))+prop('Value',val,x,round(y-h-1.9,3))+prop('Footprint',foot,x,y,True)+prop('MPN',mp,x,y,True)
        for i,(net,nm,t) in enumerate(zip(ns,names,types),1):
            d=1 if small and i==2 else -1
            dy=0 if small else round(h-i*2.54,3)
            ex=d*(w+2.54);l=round(w+2.54-.635,3) if ref[0]=='C' else 2.54
            kind=dict(w='power_in',g='power_in',s='power_out',o='output',i='input',p='passive',c='open_collector')[t]
            if ref=='Q1' and i==5 or ref in ('L2','L3') and i==2 or ref=='U1' and i==1 or ref=='J4' and i==2 or ref in ('F1','F5') and i==2:kind='power_out'
            num=pinmap.get(ref,{}).get(i,str(i))
            a+=f'(pin {kind} line(at {ex:.3f} {dy} {180 if d==1 else 0})(length {l})(name "{nm}"(effects(font(size 1.25 1.25))))(number "{num}"(effects(font(size 1 1)))))'
            key=ref+'.'+str(i)
            b+=f'(pin "{num}"(uuid "{uid(key)}"))'
            px,py=round(x+ex,3),round(y-dy,3)
            if net=='NC': draw.append(f'(no_connect(at {px} {py})(uuid "{uid(key+"nc")}"))')
            else:
                tx=round(px+2.54*d,3)
                draw.append(f'(wire(pts(xy {px} {py})(xy {tx} {py}))(stroke(width 0)(type default))(uuid "{uid(key+"w")}"))')
                draw.append(f'(label "{net}"(at {tx} {py} {180 if d==-1 else 0})(effects(font(size 1.18 1.18))(justify {"right" if d==-1 else "left"} bottom))(uuid "{uid(key+"l")}"))')
        if ref.startswith('TP'): b=b.replace('(in_bom yes)','(in_bom no)')
        syms[ref]=a+'))'
        draw.append(b+f'(instances(project "Power"(path "/{root}"(reference "{ref}")(unit 1)))))')
    # The integrated shunt's output is a passive conductor. Flag the measured bus as fed.
    flag='(symbol "BusFlag"(pin_numbers(hide yes))(pin_names(offset 0)(hide yes))(in_bom no)(on_board no)'+prop('Reference','#FLG',0,2,True)+prop('Value','BusFlag',0,0,True)+'(symbol "BusFlag_1_1"(pin power_out line(at 0 0 90)(length 0)(name "pwr"(effects(font(size 1 1))))(number "1"(effects(font(size 1 1)))))))'
    syms['flag']=flag
    draw.append(f'(symbol(lib_id "E04:BusFlag")(at 107.95 73.66 0)(unit 1)(exclude_from_sim yes)(in_bom no)(on_board no)(dnp no)(uuid "{uid("flag")}")'+prop('Reference','#FLG01',107.95,73.66,True)+prop('Value','BusFlag',107.95,73.66,True)+f'(pin "1"(uuid "{uid("flag1")}"))(instances(project "Power"(path "/{root}"(reference "#FLG01")(unit 1)))))')
    save('E04.kicad_sym','(kicad_symbol_lib(version 20241209)(generator "roller")\n'+'\n'.join(syms.values())+')')
    emb='\n'.join(s.replace('(symbol "','(symbol "E04:',1) for s in syms.values())
    save('Power.kicad_sch',sch.replace('(lib_symbols','(lib_symbols\n'+emb).replace('(sheet_instances','\n'.join(draw)+'\n(sheet_instances'))
    save('RollerPower.kicad_sym',Path('../RollerPower.kicad_sym').read_text(encoding='utf8').replace('INA250A1','INA250A2'))
    save('sym-lib-table',Path('../sym-lib-table').read_text().rstrip()[:-1]+' (lib (name "E04")(type "KiCad")(uri "$'+'{KIPRJMOD}/E04.kicad_sym")(options "")(descr "Regulators and connectors"))\n)')
    save('fp-lib-table','(fp_lib_table (version 7)\n (lib (name "RollerBoard")(type "KiCad")(uri "$'+'{KIPRJMOD}/RollerBoard.pretty")(options "")(descr "GCT power receptacle"))\n)')
    pro=json.loads(Path('../../hub-r09/Hub.kicad_pro').read_bytes())
    pro['meta']['filename']='Power.kicad_pro'
    pro['board']['design_settings']['rules'].update(min_track_width=.15,min_clearance=.16,min_hole_clearance=.19,min_copper_edge_clearance=.4,min_via_diameter=.55,min_through_hole_diameter=.3)
    pro['net_settings']['classes'][0].update(clearance=.16,track_width=.2)
    pro['sheets']=[[root,'Root']]
    for key in ['footprint_filters_mismatch','footprint_type_mismatch','missing_courtyard','track_not_centered_on_via']:
        pro['board']['design_settings']['rule_severities'][key]='warning'
    save('Power.kicad_pro',json.dumps(pro,indent=2).replace('base.kicad_sch','Power.kicad_sch').replace('"name": "base"','"name": "Power"').replace('00000000-0000-0000-0000-000000000000',root))
if __name__=='__main__':gen()
