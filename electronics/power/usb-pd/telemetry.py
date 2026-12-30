"""Offline USB PD 3.x examples for E04 D. No bus access, arming or UI.
Inputs are already decoded unsigned data objects from the SAME live transaction.
ST AN6466 tables 1/9, USB PD battery status data object and battery capabilities.
"""
from pathlib import Path
import json, math
HERE=Path(__file__).resolve().parent

def word(x):
    return type(x) is int and 0 <= x < 2**32

def pps_request(pdo, rdo, *, fresh=False, explicit=False):
    # Never use this parser alone as a drive permit. It decodes a request, not actual draw.
    if not (fresh and explicit and word(pdo) and word(rdo)):
        return None
    if pdo >> 28 != 0xC or not 1 <= rdo >> 28 <= 7 or (rdo >> 26) & 1:
        return None
    lo, hi = ((pdo >> 8) & 255)*100, ((pdo >> 17) & 255)*100
    mv, ma = ((rdo >> 9) & 4095)*20, (rdo & 127)*50
    if not 3300 <= lo <= mv <= hi <= 21000 or not 0 < ma <= (pdo & 127)*50 <= 5000:
        return None
    # PPS power-limited flag means current can depend on source PDP. Fail closed.
    limited=bool(pdo & (1 << 27))
    return dict(mV=mv,requested_mA=ma,nominal_W=mv*ma/1e6,power_limited=limited,
                target_request=(mv==14000 and ma==5000 and not limited))

def battery(status, last_full_dwh, *, fresh=False, same_reference=False):
    # Only call for Battery_Status and a matched Get_Battery_Cap response.
    if not fresh or not word(status) or status & 0xf1ff or not (status & 0x200):
        return None
    state=(status >> 10) & 3
    if state==3:return None
    dwh=status >> 16
    full_known=same_reference and type(last_full_dwh) is int and 0 < last_full_dwh < 0xffff
    fraction=None
    if dwh!=0xffff and full_known and dwh<=last_full_dwh:
        fraction=round(100*dwh/last_full_dwh,1)
    return dict(state=('charging','discharging','idle')[state],
                Wh=None if dwh==0xffff else dwh/10,percent=fraction)

def check():
    assert __debug__
    pdo=(12<<28)|(210<<17)|(45<<8)|100
    rdo=(6<<28)|(700<<9)|100
    def request(p=pdo,r=rdo,live=True,contract=True):
        return pps_request(p,r,fresh=live,explicit=contract)
    def bat(d=350,flags=6,full=700,live=True,same=True):
        return battery((d<<16)|(flags<<8),full,fresh=live,same_reference=same)
    assert request()['target_request'] and request()['nominal_W']==70
    assert request(r=rdo-40)['target_request'] is False and not request(p=pdo|1<<27)['target_request']
    for q in [request(live=False),request(contract=False),request(p=(300<<10)|300),
              request(p=pdo-40),request(r=rdo|(1<<26)),request(p=pdo|(1<<28)),request(r=0),request(r=None)]:
        assert q is None
    assert bat()==dict(state='discharging',Wh=35.0,percent=50.0)
    assert bat(0)['percent']==0 and bat(flags=2)['state']=='charging' and bat(flags=10)['state']=='idle'
    for q in [bat(flags=0),bat(flags=3),bat(flags=14),bat(live=False),battery(None,700,fresh=True)]:
        assert q is None
    for q in [bat(65535),bat(full=65535),bat(full=0),bat(701),bat(same=False)]:
        assert q['percent'] is None
    assert bat(65535)['Wh'] is None
    for flags in range(256):
        assert (bat(flags=flags) is not None)==(flags in (2,6,10))
    # Row from each load scenario. Thresholds for selected NVM settings, no transient claim.
    import csv
    with (HERE/'../board/loads.csv').open() as f:
        watts=sorted({round(float(r['Output W'])/.85,2) for r in csv.DictReader(f)})
    assert watts==[18.35,41.12,59.34]
    data=dict(synthetic=True,hardware_test=False,release=False,status_flag_cases=256,
              example_request=request(),example_battery=bat(),unknown_capacity=bat(65535),
              estimated_bus_W=watts,estimated_jam_A=round(watts[-1]/14,3),
              vbus_low_nominal=round(14*.95-.85,3),vbus_high_nominal=round(14*1.05*1.1,3),
              vbus_high_plus_2pct=round(14*1.05*1.1*1.02,3),
              pitch_moment_Nm=round(.510*9.80665*.105,3),
              vertical_loss_front_at_3_deg_mm=round(127*math.sin(math.radians(3))-90*(1-math.cos(math.radians(3))),2))
    (HERE/'checks.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
    print(data)
if __name__=='__main__':check()
