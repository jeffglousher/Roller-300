"""Recompute the low-power planning numbers and verify the Pi pin budget on real KiCad layouts."""
import csv
import hashlib
import json
from pathlib import Path
import sys

import pcbnew

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HUB = ROOT / 'electronics/hub-r09'
POWER = ROOT / 'electronics/power/board'
I2 = ROOT / 'electronics/interaction-02'
sources = {}


def take(file):
    data = file.read_bytes()
    sources[file.relative_to(ROOT).as_posix()] = hashlib.sha256(data).hexdigest()
    return data


def rows(file):
    return list(csv.DictReader(take(file).decode('utf-8-sig').splitlines()))


def native(file, refs):
    take(file)
    board = pcbnew.LoadBoard(str(file))
    return {ref: {int(pad.GetNumber()):pad.GetNetname().lstrip('/')
                  for pad in board.FindFootprintByReference(ref).Pads() if pad.GetNumber().isdigit()}
            for ref in refs}


def main():
    assert __debug__
    take(Path(__file__).resolve())
    fit = json.loads(take(HERE / 'fit.json'))
    for path,sha in fit['source'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == sha
    shell = json.loads(take(HERE / 'shell.json'))
    assert shell['source'] == sources['electronics/low-power/fit.json']
    assert shell['method'] == hashlib.sha256(take(HERE / 'shell.py')).hexdigest()
    assert shell['step_sha256'] == hashlib.sha256(take(
        ROOT/'design/indoor-wheel-2026-10-17/native/source-s31-frame.step')).hexdigest()
    assert shell['s31'] == fit['source']['Roller-300.nbcad']
    assert shell['native_sha256'] == fit['native_sha256']
    assert len(fit['trials']) == 12 and len(shell['trials']) == 6
    for trial in fit['trials']:
        if trial['gauge']=='81x42x27 limit':
            assert 'K9 frame' in trial['blockers']
        elif trial['path']=='up 140':
            assert {'Tray','E04','R09 perimeter','J3'} <= set(trial['blockers'])
        else:
            assert not trial['blockers']
            assert trial['native']['Tray']['gap'] == (3 if trial['gauge']=='58x30x25 body' else 1)
            case, = [r for r in shell['trials'] if (r['gauge'],r['path'])==(trial['gauge'],trial['path'])]
            assert case['interfering'] == (case['path']=='rear 100')
            assert (case['overlap_mm3']>0) == case['interfering']
    hub = native(HUB/'Hub.kicad_pcb', ['J1','J4','U1','U2','U8'])
    power = native(POWER/'Power.kicad_pcb',['J1','J2','J3','J4'])
    assert power['J2']=={1:'GND',2:'PACK_IN'} and power['J4']=={1:'BUS_ALL',2:'DR_IN'}
    assert power['J1'][3]=='I_SENSE' and power['J1'][4]=='V_SENSE' and power['J3'][1]=='PI_OUT'
    assert hub['J4'][1].startswith('unconnected-') and hub['J4'][2]=='FC_TX' and hub['J4'][3]=='FC_RX'
    for part,pin,name in [('U1',13,'EN_A'),('U2',22,'EN_B'),('U8',36,'USB_EN')]:
        assert hub['J1'][pin] == hub[part][3] == name
    assert hub['U2'][5]=='V3B'
    assert [hub['J1'][i] for i in (32,33)]==['PWM_FWD','PWM_FLOOR']
    assert 'U2' not in {part for r in rows(HUB/'bom.csv') for part in r['Designator'].split()}
    plan = {int(r['J1']):int(r['BCM']) for r in rows(I2/'gpio.csv')}
    panel = [(1,'V3B',None,None),(2,'GND',None,None),(3,'DIN',19,10),(4,'CLK',23,11),
             (5,'CS',24,8),(6,'DC',26,7),(7,'RST',7,4),(8,'BUSY',31,6)]
    audio = [(12,18),(35,19),(38,20),(40,21),(15,22),(29,5)]
    spi = [(j,b) for _,_,j,b in panel if j]
    for j,b in spi:
        assert plan[j]==b
    for axis in (0,1):
        assert len({i[axis] for i in spi+audio}) == len(spi+audio)
    for j,b in spi+audio:
        assert hub['J1'][j].startswith('unconnected-')
    assert plan[15]==22  # Backlight is deleted before considering AMP_EN.
    i2 = json.loads(take(I2/'checks.json'))
    assert round(108.4-50-37,1)==i2['screen_gaps_to_wheel_mm']['2.66']
    pi = json.loads(take(HUB/'power-budget.json'))
    assert pi['source']['Hub.kicad_pcb']==sources['electronics/hub-r09/Hub.kicad_pcb']
    assert not pi['measured'] and not pi['release']
    limits=pi['pi_screen_mA']
    assert sum(limits.values()) == pi['total_mA'] == 2100
    optional = sum(limits[key] for key in ('thermal_usb','leds','depth_head'))
    assert optional == 850
    examples=[]
    for row in rows(POWER/'loads.csv'):
        assert 'hypothetical' in row['Use']
        if float(row['BUS_ALL V'])!=9:
            continue
        watts=float(row['Output W'])/.85
        assert abs(watts/9-float(row['Estimated bus A at 85%']))<.01
        examples.append(dict(per_wheel_A=float(row['A per wheel']),pack_W=round(watts,2),
                             example_at_9V_A=round(watts/9,2)))
    assert [r['per_wheel_A'] for r in examples]==[0,1.8,3]
    wh=9.9*.85
    assert 9*2.22 < 10*2.25 < examples[1]['pack_W']
    return dict(release=False,measured=False,source_sha256=sources,
                H2_proposed_pin_signal_J1_BCM=list(map(list,panel)),
                uncommitted_audio_reserve_J1_BCM=list(map(list,audio)),
                ePaper_refresh_only_mW_at_one_full_per_180s=round(42.4*6/180,3),
                R09_switchable_scenario_mA=optional,E04_illustrations_at_85_percent=examples,
                benchmark_Wh=round(wh,3),ideal_minutes_by_average_pack_W={
                    w: round(60*wh/int(w),2) for w in ['5','10','20']},
                sizing_allowed=False)


if __name__=='__main__':
    report=main()
    dest=HERE/'study.json'
    if '--write' in sys.argv:
        dest.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    assert json.loads(dest.read_bytes())==report
    print('Verified two native layouts, twelve free GPIOs, fit provenance and load arithmetic.')
