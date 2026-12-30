"""KiCad net checks and proposed dock acceptance criteria. No hardware I/O."""
import csv
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import sys

import pcbnew

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((HERE/name).read_bytes())


def board(path, refs):
    b = pcbnew.LoadBoard(str(path))
    return {ref: {int(pad.GetNumber()):pad.GetNetname().removeprefix('/')
                  for pad in b.FindFootprintByReference(ref).Pads() if pad.GetNumber().isdigit()}
            for ref in refs}


def requirements():
    # Static truth table of permission requirements, not an implementation,
    # timing proof, sensor failure analysis or test of the physical circuitry.
    results = dict(combinations=0, powered=0, move=0, charge=0)
    for inputs in itertools.product((False,True),repeat=12):
        (seat, pilot, request, off_feedback, disarmed, dock_good, pack_good,
         temperature_ok, voltage_present, dead_verified, fresh_drive, fault) = inputs
        permission = seat and pilot and request and off_feedback and disarmed and not fault
        inconsistent = voltage_present and dead_verified
        source = permission and dock_good and pack_good and temperature_ok and not inconsistent
        charge = source and voltage_present and not dead_verified
        # Depart while seated only with both sensed absence of voltage and an
        # open pilot return. No blind auto-restart after contact loss.
        move = (fresh_drive and not fault and not request and not pilot and not voltage_present
                and dead_verified and not disarmed and pack_good and temperature_ok)
        assert not (source and move)
        assert not (charge and move)
        if fault or inconsistent:
            assert not move and not charge and not source
        if not all([seat,pilot,disarmed,off_feedback,pack_good,temperature_ok]):
            assert not source
        results['combinations']+=1
        results['powered']+=int(source)
        results['charge']+=int(charge)
        results['move']+=int(move)
    assert min(results.values())>0
    return results


def check():
    if not __debug__:
        raise RuntimeError('Assertions required')
    scene, fit, shots = map(read, ['scene.json','fit.json','captures.json'])
    for row in [scene['script'],scene['model'],scene['fit'],shots['model'],*shots['images'].values()]:
        assert sha(ROOT/row['path'])==row['sha256']
    for path,h in fit['sources'].items():
        assert sha(ROOT/path)==h,path
    assert shots['model']==scene['model'] and scene['replayed'] and shots['errors']==0
    g={r['name']:r for r in fit['cases']}
    assert len(g)==26 and all(t['K10_screen'] for t in g.values())
    assert not g['3S reserve']['S31']['clear'] and g['3S reserve']['K10']['gap']==2
    assert g['3S reserve']['E04'][0]==1 and g['3S reserve']['K10_drive'][0]==4
    assert g['3.52 display at 45 deg']['K10_drive'][0]==7.4
    assert g['3.52 display horizontal']['K10_drive'][0]==1.4
    assert (57+15)/math.sqrt(2)<51
    for k in ['LFP-3S9V1100','LF-H1P2S3R1WR','CU-JAS587']:
        inner,outer=g[k+' inset']['xyz'],g['3S reserve']['xyz']
        assert all(a<=b<c<=d for a,b,c,d in zip(outer[0],inner[0],inner[1],outer[1]))
    assert g['01DQ0047-06 inset']['size'][2] > g['3S reserve']['size'][2]
    p=ROOT/'electronics/power/board'
    pc,hub,loads=p/'Power.kicad_pcb',ROOT/'electronics/hub-r09/Hub.kicad_pcb',p/'loads.csv'
    e=board(pc,['J1','J2','J4','U1','U3','U4'])
    assert e['J2']=={1:'GND',2:'PACK_IN'} and e['J4']=={1:'BUS_ALL',2:'DR_IN'}
    assert e['U1'][1]==e['U3'][1]=='BUS_ALL' and e['U1'][14]=='PACK_SAFE'
    assert e['U1'][6]==e['U1'][7]==e['U1'][8]=='GND' and e['U4'][8]=='DR_IN'
    assert [e['J1'][i] for i in (3,4)]==['I_SENSE','V_SENSE']
    h=board(hub,['J1','U2'])
    assert h['J1'][22]==h['U2'][3]=='EN_B' and h['U2'][5]=='V3B'
    assert h['J1'][11]=='MUX_RST' and h['J1'][18]=='RPM_R'
    assert all(h['J1'][pin].startswith('unconnected-') for pin in [7,19,23,24,26,31])
    with loads.open(encoding='utf-8-sig') as fp:
        cases=[r for r in csv.DictReader(fp) if float(r['BUS_ALL V'])==9]
    assert all('hypothetical' in r['Use'] for r in cases)
    electronics,run,jam=[float(row['Output W'])/0.85 for row in cases]
    # Pack/USB and charging examples have different load states.
    assert 12*3<run<jam<20*5*.9 and 20*3.25*.9<jam
    low=12*.98-3*.05
    docked=electronics+3*3.6*1/.90
    assert docked < low*3
    model=dict(approved=False,physical_validation=False,
        sources={path.relative_to(ROOT).as_posix():sha(path)
                 for path in [Path(__file__).resolve(),pc,hub,loads,HERE/'fit.json',
                              HERE/'scene.json',HERE/'captures.json',HERE/'contacts.csv']},
        supply_W=[round(w,2) for w in [electronics,run,jam]],
        loaded_and_jam_A_at_9V=[round(w/9,3) for w in (run,jam)],
        volts_at_3A_low_supply=round(low,3),charge_illustration_input_W=round(docked,3),
        charge_illustration_input_A=round(docked/low,3),loop_heat_at_3A_W=round(9*.05,3),
        four_pins_nominal_force_N=round(4*.060*9.80665,3),
        axial_compression_mm=1.397/2,head_nominal_gap_mm=round(6.934-1.397/2,5),
        permissions=requirements())
    pins=list(csv.DictReader((HERE/'contacts.csv').read_text().splitlines()))
    assert [float(r['y_mm']) for r in pins]==[-18,-7,5,18]
    assert len(set(r['job'] for r in pins))==4
    for row in pins:
        assert row['job']+' land' in scene['parts']
    return model


if __name__=='__main__':
    current=check()
    if '--write' in sys.argv:
        (HERE/'checks.json').write_text(json.dumps(current,indent=2)+'\n',encoding='utf8')
    for link in re.findall(r'\]\(([^)]+)\)',(HERE/'README.md').read_text(encoding='utf8')):
        if not link.startswith('https:'):
            assert (HERE/link.split('#')[0]).is_file(),link
    assert current==read('checks.json')
    print('PASS   2 KiCad boards, 26 gauge results, 3 native renders, contact plan, local links and 4096 permission combinations')
