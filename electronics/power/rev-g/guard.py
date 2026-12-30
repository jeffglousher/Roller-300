"""Offline Pixracer policy example. No driver, GPIO, live vehicle or auto retry.
One tick represents a periodic independent control task. Inputs modeled only.
"""
import csv,json
from pathlib import Path
assert __debug__
root=Path(__file__).resolve().parent
with (root/'../../hub-r09/pins.csv').open(encoding='utf8') as f:
    hub={(r,p):n for r,p,_,n in list(csv.reader(f))[1:]}
for j,s,gpio in [(5,'L',16),(6,'R',18)]:
    assert [hub['J'+str(j),p] for p in '123']==['GND','PI_3V3','TACH_'+s]
    assert [hub['R'+str(13+j),p] for p in '12']==['TACH_'+s,'RPM_'+s]
    assert hub['J1',str(gpio)]=='RPM_'+s

MARKS=24  # proposed pulses per revolution, one qualified edge per mark
MIN_RPM=15
GAP_MS=3*60000/(MARKS*MIN_RPM)
FRESH_MS=150
RESET_MS=200
class Guard:
    def __init__(self):
        self.run=False
        self.down=None
        self.prev=True
        self.last=None
        self.debt=[0,0]
        self.active=[False,False]
        self.good_since=None

    def tick(self,t,arm,healthy,age,commands,pulses):
        rising=arm and not self.prev
        self.prev=arm
        dt=t-self.last if self.last is not None else 0
        good=healthy and (self.last is None or 0<dt<=50) and 0<=age<FRESH_MS
        self.last=t
        if not good:
            self.good_since=self.down=None
            self.run=False
        elif self.good_since is None:self.good_since=t
        if not arm:
            self.run=False
            if good and self.down is None:self.down=t
        elif (rising and good and self.down is not None and t-self.down>=RESET_MS
              and t-self.good_since>=1000 and commands==(0,0)):
            self.run=True
        if arm:self.down=None
        for i,v in enumerate(commands):
            # Charge the previous interval before the command changes. Neutral pauses the
            # clock. Ignore coasting edges in neutral, which must not excuse a future jam.
            if self.active[i]:
                self.debt[i]+=dt
                if self.debt[i]>=GAP_MS:self.run=False
                if pulses[i]:self.debt[i]=0
            if v and not MIN_RPM<=abs(v)<=60:self.run=False
        if not self.run:self.debt=[0,0]
        self.active=[self.run and v!=0 for v in commands]
        return self.run

def trial(case):
    g=Guard()
    stops=[]
    for t in range(0,3401,10):
        arm=1000<=t<2100 or t>=3200
        commands=(15,15) if 1010<=t<2100 else (0,0)
        if case=='pivot' and any(commands):commands=(-15,0)
        if case=='crawl' and any(commands):commands=(5,0)
        if case in ('pulsed','pulsed R') and any(commands):
            on=15 if (t-1010)%60<40 else 0
            commands=(on,0) if case=='pulsed' else (0,on)
        left=t%160==0 and case not in ['left jam','both jam','pulsed']
        right=t%160==0 and case not in ['right jam','both jam','pivot','pulsed R']
        ok=not (case=='bad rail' and t==1100)
        age=t-1000 if case=='lost Pi' and 1000<=t<1800 else 0
        was=g.run
        now=g.tick(t,arm,ok,age,commands,(left,right))
        if was and not now:stops.append(t)
        if t in [1000,3200]:assert now
        if stops and t<3200:assert not now
    assert len(stops)==1
    return stops[0]

expected={'healthy':2100,'pivot':2100,'left jam':1510,'right jam':1510,'both jam':1510,
          'lost Pi':1150,'bad rail':1100,'crawl':1010,'pulsed':1750,'pulsed R':1750}
results={name:trial(name) for name in expected}
assert results==expected,results
for t0,cmd in [(0,(0,0)),(200,(0,0)),(1000,(15,0))]:
    g=Guard()
    for t in range(0,1400,10):assert not g.tick(t,t>=t0,True,0,cmd,(False,False))
# Dead time after an ordinary disarm is independent of cold-start qualification.
g=Guard()
for t in range(0,1410,10):
    assert g.tick(t,1000<=t<1200 or t>=1400,True,0,(0,0),(False,False))==(1000<=t<1200 or t==1400)
(root/'guard.json').write_text(json.dumps(dict(deployed=False,physical_test=False,run_at_ms=1000,
    command_at_ms=1010,stop_request_ms=2100,next_arm_ms=3200,pulses_per_rev=MARKS,
    min_rpm=MIN_RPM,max_pulse_gap_ms=GAP_MS,max_data_age_ms=FRESH_MS,
    first_RUN_low_ms=results,boot_high_inhibited=True,early_arm_inhibited=True,moving_arm_inhibited=True,
    pulsed_jam_ms=results['pulsed']-1010,low_after_stop_ms=200,power_stable_ms=1000),indent=2)+'\n',encoding='utf8')
print('R09 pin paths, power recovery, pulsed and sustained motion faults checked.')
