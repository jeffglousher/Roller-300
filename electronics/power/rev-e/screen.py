"""Offline design screens. Inputs come from KiCad's netlist. No live PD or GPIO access."""
import json, csv, itertools, math
from pathlib import Path
from xml.etree import ElementTree as ET

def dump(filename,obj):
    Path(filename).write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n',encoding='utf8')
def write(filename,rows):
    with open(filename,'w',newline='',encoding='utf8') as f:
        csv.writer(f,lineterminator='\n').writerows(rows)
assert __debug__
parts={p.get('ref'):p for p in ET.parse('work/n.xml').findall('./components/comp')}
def val(r):return parts[r].findtext('value')
def R(i):return float(val('R'+str(i)).replace('K','.')) # kohm
def parallel(x,y):return x*y/(x+y)
assert [R(i) for i in range(10,16)]==[19.6,3.32,10,2,20,3.32]
assert [R(i) for i in range(26,28)]==[1.30,19.1]
assert [R(i) for i in range(29,46)]==[10,2.2,4.7,15,10,4.7,1,12,10,15,10,15,10,82,15,10,82]
assert [val(i) for i in ['C26','C34','C40','C41','C42','C43']]==['120p','10n','2u2','100n','47u','47u']
for ref,mpn in [('U6','TPS2549RTER'),('U7','74HCT74PW,118'),('U8','LM339BIPWR'),('U9','MAX803LEXR+T'),('U10','SN74AHCT1G08DBVR')]:
    assert parts[ref].findtext('fields/field[@name="MPN"]')==mpn

# TPS54394 at the datasheet test points. Conservative bias sign in both directions.
def buck(top,bottom):
    return (.758*(1+top*.999/(bottom*1.001))-.0004*top*1.001,
            .765*(1+top/bottom),
            .773*(1+top*1.001/(bottom*.999))+.0004*top*1.001)
pmin,pnom,pmax=buck(R(12)+R(26),R(13))
fmin,fnom,fmax=buck(R(10),R(11))
drive=.765*(1+R(14)/R(15))
csmin=buck(R(12),R(13))[0]
# Use a wide 70..80 uA/A sensitivity band, including interpolation for 2.50 A.
# The table is discrete. Zero current offset, small loads, temperature and transients need tests.
rows=[['A','PI_RAW_low_V','PI_RAW_nom_V','PI_RAW_high_V','min_total_mOhm','max_total_mOhm',
       'PWR_IN_low_at_100mOhm','PWR_IN_high_at_88mOhm']]
for a in [0,1,2.1,2.4,2.5]:
    lo=pmin+.070*a*R(26)*.999
    hi=pmax+.080*a*R(26)*1.001
    nom=pnom+.075*a*R(26)
    rows.append([a,round(lo,5),round(nom,5),round(hi,5),
                 round(1e3*(hi-5.20)/a,3) if a else '',
                 round(1e3*(lo-5.00)/a,3) if a else '',
                 round(lo-.100*a,5),round(hi-.088*a,5)])
    assert lo-.100*a>=5 and hi-.088*a<=5.20
write('pi-window.csv',rows)
assert csmin>2.5 and pmax+.080*R(26)*1.001*3<6.5
assert 5.0<=fmin-.75*.20 and fmax<=5.5
assert 0.75<1.5*.75*.8
# Screening only. Model ideal latch state, approximate delays, no propagation, rail discharge or switch model.
vref=fnom*R(33)/(R(32)+R(33))
cut=vref*(1+R(34)/R(35))
pi=vref*(1+R(36)/R(37))
def sense(v,fc=fnom,r=15,g=10,b=82):
    return (v/r+fc/b)/(1/r+1/g+1/b)
def trip(fc,r,g,b,h,l,qdrop=0,offset=0):
    ref=(fc-qdrop)*l/(h+l)+offset
    return (ref*(1/r+1/g+1/b)-fc/b)*r
wheel=trip(fnom,R(40),R(41),R(42),R(38),R(39))
variants=list(itertools.product([.99,1.01],repeat=5))
corners=[trip(fc,15*a,10*b,82*c,15*d,10*e,loss,off)
         for a,b,c,d,e in variants for fc in [5.0,5.36] for loss in [0,.15] for off in [-.006,.006]]
assert min(corners)>0 and 4.6<wheel<4.8
tau=parallel(R(38),R(39))*2.2
dead=-tau*math.log(1-sense(0)/vref)
# Maximum allowed EN pulldown load and example TTL gate high.
pulldown=parallel(R(23),200)
enmax=4.4*pulldown/(R(22)+pulldown)
en_tau=.01*parallel(R(22),pulldown)
enable=-en_tau*math.log(1-1.6/enmax)
disable=en_tau*math.log((5.5*47/57)/.6)
assert enmax>1.6 and enable+1.3<dead
# Active low wired reset dominates. The hardware never knows the accepted PDO current.
def step(q,old,run,healthy):
    state=bool(healthy and (q or (run and not old)))
    return state,bool(state and run)
cases=[]
def record(case,run,good,q,en):
    cases.append([case,int(run),int(good),int(q),int(en)])
for q0,old,run,valid in itertools.product([False,True],repeat=4):
    q,en=step(q0,old,run,valid)
    if not valid:assert not q and not en
    if not run:assert not en
    if not q0 and old:assert not en
    if valid and run and not old:assert en
for fault in ['FC reset','PPS absent','J4 voltage below threshold','Pi output low','Pi switch fault','left rail low','right rail low']:
    q=False;old=False
    for name,run,ok,expect in [('high during reset',1,0,0),('restored high',1,1,0),('idle',0,1,0),
           ('arm',1,1,1),('fault',1,0,0),('restored high',1,1,0),('idle',0,1,0),('new arm',1,1,1),('stop',0,1,0)]:
        q,en=step(q,old,run,ok);old=run
        assert en==expect,(fault,name)
        record(fault+' / '+name,run,ok,q,en)
write('fault-sequences.csv',[['Scenario','RUN','FAULT_N','Q','PERMIT']]+cases)
# Time-domain check of the nominal RC blanking interval, including asymmetric failures.
# These are imposed rail waveforms, not predictions of mechanical stopping time.
def trial(failed_at=None,side=None):
    q=False;last=False;v=0.;dt=.01;v_enable=0.;on_at=None;tripped=None
    for j in range(10001):
        t=dt*j
        rail=0 if on_at is None else drive*min(1,(t-on_at)/1.3)
        l,r=[0 if failed_at is not None and t>=failed_at and side==x else rail for x in ['L','R']]
        ok=min(sense(l),sense(r))>v
        q,permit=step(q,last,True,ok);last=True
        if not permit and tripped is None:tripped=t
        if tripped is not None:assert not permit
        v+=(vref*q-v)*(1-math.exp(-dt/tau))
        v_enable+=(enmax*permit-v_enable)*(1-math.exp(-dt/en_tau))
        if v_enable>=1.6 and on_at is None:on_at=t
    return tripped
assert trial() is None
assert trial(0,'L')==trial(0,'R') and 2<trial(0,'L')<5
assert trial(60,'L')==trial(60,'R')==60
assert step(True,True,True,True)[1] # stuck high with no detectable fault is NOT caught
report=dict(physical_test=False,release=False,pi_no_load_V=[pmin,pnom,pmax],pi_slope_mOhm=R(26)*75,
            pi_cs_min_V=csmin,pi_window_full_path_mOhm=rows[-1][4:6],pi_limit_datasheet_A=[2.62,2.80,2.975],
            switch_loss_W_2A5_47_to_72mOhm=[2.5**2*i for i in [.047,.072]],
            fc_raw_V=[fmin,fnom,fmax],fc_floor_V_750mA_200mOhm=fmin-.75*.2,fc_design_A=.75,
            drive_V=drive,trip_nominal_V=dict(cut=cut,pi=pi,wheel=wheel),wheel_sensitivity_V=[min(corners),max(corners)],
            blank_tau_ms=tau,dead_output_trip_ms=trial(0,'L'),enable_ms_screen=enable,disable_ms_screen=disable,
            truth_rows=16,scripted_steps=len(cases),rail_trials=5,missing_watchdog=True,
            input_W_at_85pct_6A_drive=(drive*6+fmax*.75+rows[-1][3]*2.5)/.85)
dump('screen.json',report)
print('DC windows, arm state and nominal rail waveforms checked. Bench release remains false.')

