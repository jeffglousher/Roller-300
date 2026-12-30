"""Offline mission estimates and separate transient/overload screens. Run after screen.py."""
import csv, json, math
from pathlib import Path
from xml.etree import ElementTree as ET
assert __debug__
here=Path(__file__).resolve().parent
def read(path):return json.loads((here/path).read_bytes())
def write(name, rows):
    with (here/name).open('w',newline='',encoding='utf8') as f:
        csv.writer(f,lineterminator='\n').writerows(rows)
s=read('screen.json')
hub=read('../../hub-r09/power-budget.json')
parts={c.get('ref'):c.findtext('value') for c in ET.parse(here/'work/n.xml').findall('./components/comp')}
assert [parts[k] for k in ('R46','R47','C44','C45','U11','U12')]==['1K65']*2+['100n']*2+['TPS259474L']*2
# Explicit engineering allowances, mA at each supply, no claim of measured duty.
states=['stationary','rolling','hard pull']
mix=[.20,.55,.25]
factor=1.25
assert math.isclose(sum(mix),1)
pi={
    'pi_radio_sd_and_csi':[300,500,800],
    'leds':[0,45,100],
    'depth_head':[20,90,150],
    'carrier_conversion_and_logic':[20,25,30],
    'usb_switches':[4,6,8],
    'thermal_usb':[0,90,200],
}
fc={'original':[180,220,300],'M10064C':[220,290,380]}
control=[25,30,40]  # shared FC monitor, interlock and small auxiliary loads
motor=[100,700,1400]  # per servo, includes wheel branch bias
eta=.88
low_eta=.85
aux=.30  # input-side electronics allowance (W)
pd_v=14.
pd_a=5.
def mean(x):return sum(i*j for i,j in zip(x,mix))
def rms(x):return mean([i*i for i in x])**.5
def load(rail,item,x,capacity=''):
    if capacity:assert max(x)*factor<=capacity
    return [rail,item,*x,round(mean(x),3),factor,max(x)*factor,capacity]
limits=hub['pi_screen_mA']
assert set(limits)==set(pi)
pi_cap=(sum(limits.values())+hub['unallocated_mA'])/1000
assert pi_cap==2.5 and s['fc_design_A']==.75
rows=[['Supply','Load','Idle mA','Rolling mA','Hard mA','Weighted mA','Factor','Factored hard mA','Reference mA']]
rows.extend(load('J3',k,x,limits[k]) for k,x in pi.items())
rows.extend(load('J1 alternative',k,x) for k,x in fc.items())
rows.append(load('FC_5V3','monitor and interlock',control))
rows.extend(load(k,'one wheel incl. bias',motor,3000) for k in ['J5','J6'])
write('loads.csv',rows)
drive=s['drive_V']
def power(pi_a,fc_a,left,right,eff,margin,stress=False):
    # Pi cable compensation and switch loss are upstream of J3, eFuse loss is within drive * current.
    vp=s['pi_no_load_V'][1]+pi_a*s['pi_slope_mOhm']/1000
    vf=s['fc_raw_V'][1]
    if stress:
        vp=s['pi_no_load_V'][2]+pi_a*.080*1.3*1.001
        vf=s['fc_raw_V'][2]
    return (vp*pi_a+vf*fc_a+drive*(left+right))/eff+aux*margin
def line(label,variant,p,f,l,r,eff,margin=1,stress=False):
    assert p<=pi_cap and f<=s['fc_design_A'] and max(l,r)<=3 and l+r<=6
    w=power(p,f,l,r,eff,margin,stress)
    assert w<pd_a*pd_v
    return [label,variant,p,f,l,r,eff,w,w/pd_v,pd_v*pd_a-w]
scenarios=[['Mode','Controller','Pi A','FC A','Left A','Right A','Efficiency','USB W','USB A at 14V','Headroom W at 70W']]
report={}
for variant,board in fc.items():
    group={}
    for label,k,eff in [('expected',1,eta),('design',factor,low_eta)]:
        data=[]
        for i,state in enumerate(states):
            p=sum(values[i] for values in pi.values())*k/1000
            f=(board[i]+control[i])*k/1000
            a=motor[i]*k/1000
            data.append(line(label+' '+state,variant,p,f,a,a,eff,k))
        group[label]=dict(weighted_W=mean([x[7] for x in data]),hard_W=data[2][7],
                          input_rms_A=rms([x[8] for x in data]),hard_pi_A=data[2][2],hard_fc_A=data[2][3],
                          hard_per_wheel_A=data[2][4],wheel_rms_A=rms(motor)*k/1000)
        scenarios.extend(data)
    report[variant]=group
# No averaging or extra 25% on fault values. Max electronics allocations and sensitivity to both wheels jammed.
stress={}
for title,left,right in [('one jam',3,1.75),('two jams low',2.5,2.5),('two jams high',3,3)]:
    row=line(title,'either',pi_cap,s['fc_design_A'],left,right,low_eta,factor,True)
    scenarios.append(row)
    stress[title]=dict(usb_W=row[7],usb_A=row[8],reserve_W=row[9],servo_bus_A=left+right)
write('scenarios.csv',[[round(x,5) if isinstance(x,float) else x for x in row] for row in scenarios])
# TI SLVSFC9C pp 9-11, 30, 33. Listed ILIM test point @ 1.65k + inverse R sensitivity.
threshold=[1.8/1.001,2.028,2.2/.999]
# nF * V / uA = ms. Effective capacitance range is an assumption, not a component guarantee.
timer=[80*1.286/2.5,100*1.51/1.8,120*1.741/1.2]
assert motor[-1]*factor/1000<threshold[0] and threshold[2]<2.5
assert 30<timer[0] and timer[2]<175
def pulse_droop(on_ms,off_ms,c_nf=100):
    # Sum repeated discharge/recharge cycles to their steady-cycle peak voltage drop.
    return 1.8*on_ms/c_nf/(1-math.exp(-off_ms/(.001*15*c_nf)))
d=pulse_droop(9,1)
assert d<1.51 and pulse_droop(90,10)>1.51
# U4 data sheet p3, extrapolate VFB test limits to this divider as a sensitivity screen.
# Include 0.1% feedback resistors, 25 C bias magnitude and 45 mOhm per breaker.
# Common drive R budget is shared by both loads. Allocate 15 mOhm incl. return as a design target.
assert [parts[k] for k in ('R14','R15')]==['20K','3K32']
vmin=.751*(1+20*.999/(3.32*1.001))-.00015*20*1.001
vmax=.779*(1+20*1.001/(3.32*.999))+.00015*20*1.001
assert 4.8<vmin<drive<vmax<s['drive_ovlo_V'][0]
path={}
for a in [1.75,2.5,3.0]:
    max_r=(vmin-4.8-.015*(a*2))/a-.045
    assert max_r>0
    path[str(a)]=dict(max_other_loop_mOhm=max_r*1000,volts_with_70mOhm=vmin-.015*(a*2)-(.045+.070)*a)
trip=dict(drive_screen_V=[vmin,vmax],common_loop_target_mOhm=15,per_wheel_path=path,
          assumed_jam_A=[2.5,3.0],threshold_A=threshold,itimer_ms=timer,
          eFuse_drop_V_at_3A=[3*.0282,3*.045],eFuse_loss_W_at_3A=[9*.0282,9*.045],
          single_wheel_J_during_slow_timer_at_3A=drive*3*timer[2]/1000,
          design_heavy_margin_A=threshold[0]-motor[-1]*factor/1000,
          nominal_3A_9ms_on_1ms_off=dict(mean_A=2.7,rms_A=3*.9**.5,peak_timer_drop_V=d,trip=d>=1.51),
          shared_6A_reserve_at_3A_each_A=0,header_reserve_at_3A_A=0)
result=dict(measured=False,release=False,duty=dict(zip(states,mix)),factor=factor,efficiencies=[eta,low_eta],
            aux_W=aux,pps_target_V=pd_v,pps_target_A=pd_a,mission=report,faults=stress,breaker=trip)
(here/'budget.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf8')
print('Mission assumptions, electronics envelopes, jam and periodic overload screens checked.')

