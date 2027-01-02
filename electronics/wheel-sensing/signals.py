"""Offline tests only. No device interface, arming or change to Rev G."""
from pathlib import Path
import math,tempfile,sys,runpy
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'installed-s05'))
import compare
class Reader:
    """Exercise a timestamped level stream at 1 ms resolution, with either initial state."""
    def __init__(self,level):
        self.value=self.raw=level
        self.since=0
        self.last=None
        self.rises=0
        self.edges=0
        self.fault=False
    def tick(self,t,raw):
        if raw!=self.raw:
            self.raw=raw
            self.since=t
        if raw==self.value or t-self.since<3:return False
        self.value=raw
        if self.last is not None and t-self.last<12:self.fault=True
        self.last=t
        self.rises+=int(raw)
        self.edges+=1
        return not self.fault
def trial(G,rpm,mode,phase):
    g=G()
    r=[Reader(phase>=.5),Reader(phase<.5)]
    for t in range(0,1001,10):
        armed=g.tick(t,t==1000,True,0,(0,0),(False,False))
    assert armed
    cmds=(rpm,rpm) if mode!='pivot' else (-rpm,0)
    edges=[False,False]
    for u in range(0,2011):
        for j,s in enumerate(r):
            v=((phase+u*abs(cmds[j])*24/60000)%1>=.5)^bool(j)
            if mode=='left stuck' and j==0:v=phase>=.5
            if mode=='right stuck' and j==1:v=phase<.5
            if mode=='spikes' and j==1:v=(phase<.5)^(u%33<2)
            if mode=='fast' and j==1:v=(phase<.5)^(u%18<9)
            if s.tick(u,v):edges[j]=True
        if u%10:continue
        ok=g.tick(1010+u,True,not any(s.fault for s in r),u if mode=='stale' else 0,cmds,edges)
        if not ok:return u
        edges=[False,False]
    return None
def run():
    assert __debug__
    with tempfile.TemporaryDirectory(dir=D)as td:
        temp=Path(td)
        nets=compare.temporary_net(compare.R/'Hub.kicad_sch',temp,'hub')
        for i,side,pin in [(5,'L',18),(6,'R',16)]:
            assert [nets[f'J{i}',p]for p in '123']==['GND','PI_3V3','TACH_'+side]
            assert [nets[f'R{i+13}',p]for p in '12']==['TACH_'+side,'RPM_'+side]
            assert nets['J1',str(pin)]=='RPM_'+side
            for k in ['TACH_','RPM_']:assert list(nets.values()).count(k+side)==2
        original=compare.guard(temp,nets)
        source=temp/'check/power/rev-g/guard.py'
        ns=runpy.run_path(str(source))
        assert ns['MARKS']==24 and ns['MIN_RPM']==15 and ns['GAP_MS']==500
        G=ns['Guard']
        assert trial(G,5,'healthy',.1)==0
        # Only in this separate offline instance. Keep 500 ms, 150 ms and all arming tests.
        G.tick.__globals__['MIN_RPM']=5
        assert G.tick.__globals__['GAP_MS']==500 and G.tick.__globals__['FRESH_MS']==150
        n=0
        for speed in [5,6,10,15,30,45,60]:
            for phase in range(16):
                for mode,stop in [('healthy',None),('pivot',None),('left stuck',500),('right stuck',500),('stale',150),('spikes',500),('fast',20)]:
                    delay=trial(G,speed,mode,phase/16)
                    assert delay==stop,(speed,phase,mode,delay)
                    n+=1
        rates={}
        for rpm in [5,15,60,61]:
            period=60000/rpm
            s=Reader(False)
            for t in range(round(period)+5):s.tick(t,(t*24/period)%1>=.5)
            assert (s.edges,s.rises)==(48,24)
            rates[str(rpm)]=dict(rising_hz=rpm*24/60,edge_ms=round(period/48,3),rising_ms=round(period/24,3))
        return dict(original=original,synthetic_only=dict(cases=n,minimum_command_rpm=5,watch='both edges',stable_ms=3,invalid_interval_below_ms=12,
                    latched_stuck_ms=500,stale_ms=150,latched_fast_ms=20,tick_ms=10,sample_ms=1,
                    limits='Ideal square waves with no transport delay except forced stale cases. No mechanical acceleration, creep, slips or noise certification.'),
                    rates=rates,nominal_mm_per_rise=round(math.pi*246/24,3))
if __name__=='__main__':print(run())

