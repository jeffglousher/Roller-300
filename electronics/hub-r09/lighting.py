"""Pure R08 lighting policy. No hardware access. Values are integer duty percentages."""
from dataclasses import dataclass
PERIOD_NS=50_000    # 20 kHz, candidate. Measure rolling shutter and switching loss.
LEASE_MS=500
@dataclass(frozen=True)
class Output:
    front_ns:int=0     # PWM0 / BCM12 / J1 pin 32
    floor_ns:int=0     # PWM1 / BCM13 / J1 pin 33
def requested(front, floor, *, age_ms, enabled=False, fault=False) -> Output:
    if enabled is not True or fault is not False or type(age_ms)!=int or not 0<=age_ms<LEASE_MS:
        return Output()
    if any(type(v)!=int or not 0<=v<=100 for v in (front,floor)):
        return Output()
    return Output(*(PERIOD_NS*v//100 for v in (front,floor)))
def test():
    assert requested(100,100,age_ms=0)==Output()
    for a in range(101):
        for b in range(101):
            assert requested(a,b,age_ms=499,enabled=True)==Output(500*a,500*b)
    assert requested(50,100,age_ms=500,enabled=True)==Output()
    assert requested(100,100,age_ms=0,enabled=True,fault=True)==Output()
    for v in [-1,101,True,0.5,None,'1']:
        for a,b in [(v,100),(10,v)]:
            assert requested(a,b,age_ms=0,enabled=True)==Output()
    print('PASS: 10,201 independent duty pairs plus startup, fault, expiry and invalid inputs')
if __name__=='__main__':test()
