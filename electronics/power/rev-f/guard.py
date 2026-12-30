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
        self.edges=[None,None]
        self.started=[None,None]

    def tick(self,t,arm,healthy,age,commands,pulses):
        # arm is a deliberate maintained request, pulses are qualified edge events.
        rising=arm and not self.prev
        self.prev=arm
        valid=(self.last is None or 0<t-self.last<=50) and healthy and 0<=age<FRESH_MS
        self.last=t
        if not valid or not arm:
            self.run=False
            if not valid:self.down=None
            elif self.down is None:self.down=t
        elif rising and self.down is not None and t-self.down>=RESET_MS and commands==(0,0):
            self.run=True
        if arm:self.down=None
        for i,v in enumerate(commands):
            if not self.run or v==0:
                self.edges[i]=self.started[i]=None
                continue
            # This example rejects unqualified crawl speeds. Reversals do not reset a stalled timer.
            if not MIN_RPM<=abs(v)<=60:
                self.run=False
                break
            if self.started[i] is None:self.started[i]=t
            last=self.edges[i] if self.edges[i] is not None else self.started[i]
            if t-last>=GAP_MS:
                self.run=False
                break
            if pulses[i]:self.edges[i]=t
        return self.run

def trial(case):
    g=Guard()
    falls=[]
    for t in range(0,1501,10):
        arm=200<=t<1200 or t>=1400
        commands=(15,15) if 210<=t<1200 else (0,0)
        if case=='pivot' and any(commands):commands=(-15,0)
        if case=='crawl' and any(commands):commands=(5,0)
        left=t%160==0 and case not in ['left jam','both jam']
        right=t%160==0 and case not in ['right jam','both jam','pivot']
        ok=not (case=='bad rail' and t==300)
        age=t-200 if case=='lost Pi' and 200<=t<800 else 0
        was=g.run
        now=g.tick(t,arm,ok,age,commands,(left,right))
        if was and not now:falls.append(t)
        if t in [200,1400]:assert now
        if falls and t<1400:assert not now
    assert len(falls)==1
    return falls[0]

expected={'healthy':1200,'pivot':1200,'left jam':710,'right jam':710,'both jam':710,
          'lost Pi':350,'bad rail':300,'crawl':210}
results={name:trial(name) for name in expected}
assert results==expected
for initial,cmd in [(True,(0,0)),(False,(15,0))]:
    g=Guard()
    for t in range(0,400,10):assert not g.tick(t,initial or t>=200,True,0,cmd,(False,False))
(root/'guard.json').write_text(json.dumps(dict(deployed=False,physical_test=False,run_at_ms=200,
    command_at_ms=210,stop_request_ms=1200,next_arm_ms=1400,pulses_per_rev=MARKS,
    min_rpm=MIN_RPM,max_pulse_gap_ms=GAP_MS,max_data_age_ms=FRESH_MS,
    first_RUN_low_ms=results,boot_high_inhibited=True,moving_arm_inhibited=True),indent=2)+'\n',encoding='utf8')
print('R09 wheel pin paths and offline motion interlock cases checked.')

