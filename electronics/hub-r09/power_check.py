"""R09 removable hub. Run in KiCad 10 Python with -B. No live CAD writes."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

import pcbnew as pcb

HERE = Path(__file__).resolve().parent
RAILS = {
    'SYS_5V': 'J1.2 J1.4 U5.1 R4.1 R12.1 R13.1 R14.1 R15.1 R16.1 R17.1',
    'PI_3V3': 'J1.17 U3.14 U4.5 U5.4 U5.7 C5.1 C6.1 C7.1 R3.1 R7.1 R23.2',
    'OPT_5V': 'R4.2 U5.2 C1.1 U1.1',
    'V3A': 'U1.5 C2.1 J2.2',
    'OTG_RAW': 'J8.1 U8.1 C10.1',
    'OTG_LIM': 'U8.6 C11.1 C13.1 U7.2 U7.3 U7.4 U7.5 U7.6',
    'CAM_5V': 'U7.14 U7.15 C12.1 J7.A4 J7.A9 J7.B4 J7.B9',
    'FC_TX': 'J4.2 R6.2', 'FC_RX': 'J4.3 R5.2',
    'PI_TX': 'J1.8 R5.1', 'PI_RX': 'J1.10 R6.1',
    'USB_EN': 'J1.36 R22.1 U8.3', 'USB_FAULT_N': 'J1.37 R23.1 U7.1 U8.4',
    'ILIM': 'U8.5 R20.1', 'EN_A': 'J1.13 R1.1 U1.3',
    'MUX_RST': 'J1.11 R3.2 U3.3', 'PWM_FWD': 'J1.32 R8.1',
    'PWM_FLOOR': 'J1.33 R10.1', 'K_FWD': 'Q1.3 D1.1 D2.1',
    'K_FLOOR': 'Q2.3 D3.1 D4.1 D5.1 D6.1',
}
USB = ('OTG_RAW', 'OTG_LIM', 'CAM_5V')
# Planning ceilings as mA at the Pi input. Never add another bare-board allowance.
PI = dict(pi_radio_sd_and_csi=1200, leds=150, depth_head=200,
          carrier_conversion_and_logic=40, usb_switches=10, thermal_usb=500)
RHO_70 = 1.724e-8 * (1 + .00393 * (70-20))


def check_topology(pins, fitted):
    assert {r for r in fitted if r.startswith('J')} == {'J1','J2','J4','J7','J8'}
    active = {p:n for p,n in pins.items() if p.split('.')[0] in fitted}
    for rail, terminals in RAILS.items():
        actual = {p for p,n in active.items() if n == rail}
        assert actual == set(terminals.split()), (rail,actual)
    for pin in 'J1.1 J4.1 J4.4 J4.5 J8.4'.split():
        assert active[pin] == 'NC', pin
    for pin in ('J1.6 J1.9 J1.14 J1.20 J1.25 J1.30 J1.34 J1.39 J2.1 J4.6 J8.5 '
                'J7.A1 J7.A12 J7.B1 J7.B12 U1.2 U3.7 U4.2 U5.3 U7.7 U7.8 U7.12 U7.21 '
                'U8.2 R1.2 R9.2 R11.2 R20.2 R22.2 Q1.2 Q2.2 C13.2').split():
        assert active[pin] == 'GND', pin
    assert active['U7.9'] == active['R21.1'] == 'REF_RTN'
    assert active['U7.10'] == active['R21.2'] == 'REF'
    assert not set(active.values()) & {'3S+', 'ACT', 'FC5', 'PWM-L', 'PWM-R'}
    for ref,part in {
        'U8':'TPS2553DBVR-1', 'U7':'TPS25810RVCR', 'R20':'RC0603FR-0743K2L',
        'R21':'RC0603FR-07100KL', 'R4':'SCRR0805SG-R100F', 'U1':'AP2112K-3.3TRG1',
        'C13':'T520V227M010ATE045', 'C11':'CL21A106KAYNNNE', 'C12':'CL21A106KAYNNNE',
    }.items():
        assert fitted[ref] == part, ref
    for i in range(12,18):
        assert fitted[f'R{i}'] == 'RC0603FR-07220RL'
    for i in (1,9,11,22,23):
        assert fitted[f'R{i}'] == 'RC0603FR-0710KL'


def load_board():
    audit = json.loads((HERE/'checks.json').read_bytes())
    sources = audit['source']
    for name,sha in sources.items():
        assert hashlib.sha256((HERE/name).read_bytes()).hexdigest() == sha, name
    with (HERE/'pins.csv').open(encoding='utf-8-sig') as f:
        pins = {r['reference']+'.'+r['pin']:r['net'] for r in csv.DictReader(f)}
    with (HERE/'bom.csv').open(encoding='utf-8-sig') as f:
        fitted = {ref:r['Manufacturer part number'] for r in csv.DictReader(f)
                  for ref in r['Designator'].split()}
    check_topology(pins,fitted)
    board = pcb.LoadBoard(str(HERE/'Hub.kicad_pcb'))
    assert board.GetCopperLayerCount() == 4
    assert {f.GetReference() for f in board.GetFootprints() if f.IsDNP()} == set(audit['unfitted'])
    assert {f.GetReference() for f in board.GetFootprints()
            if not f.IsDNP() and f.GetReference() not in ('H1','H2')} == set(fitted)
    seen = set()
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        for pad in fp.Pads():
            pin = ref+'.'+pad.GetNumber()
            net = pad.GetNetname().lstrip('/')
            if not net:
                continue
            if net.startswith('unconnected-'):
                assert net.startswith('unconnected-('+ref+'-') and net.endswith('-Pad'+pad.GetNumber()+')'), pin
                net = 'NC'
            assert pins[pin] == net, (pin,net,pins[pin])
            seen.add(pin)
    assert seen == set(pins), set(pins)-seen
    return board, sources, len(seen)


def screen_copper(board, microns):
    # Deliberately count even parallel pads and capacitor spurs as series segments.
    # Copper at 70 C. Assumed 20 um via plating. No plane or contact credit.
    thickness = pcb.ToMM(board.GetDesignSettings().GetBoardThickness())
    assert math.isclose(thickness,1.6)
    results = {k:dict(mm=0.0,vias=0,mohm=0.0) for k in (*USB,'OPT_5V','V3A')}
    for track in board.GetTracks():
        net = track.GetNetname().lstrip('/')
        if net not in results:
            continue
        row = results[net]
        if track.GetClass() == 'PCB_VIA':
            drill = pcb.ToMM(track.GetDrillValue())
            assert math.isclose(drill,.3)
            row['vias'] += 1
            ohm = RHO_70*thickness/(math.pi*drill*20e-6)
        else:
            assert track.GetLayer() in (pcb.F_Cu,pcb.B_Cu)
            length = pcb.ToMM(track.GetLength())
            row['mm'] += length
            ohm = RHO_70*length/(pcb.ToMM(track.GetWidth())*microns*1e-6)
        row['mohm'] += ohm*1000
    assert all(r['mm']>0 for r in results.values())
    # 510 mA through U8 and the pre-attach conductors, 500 mA from U7.
    upstream = 135+results['OTG_RAW']['mohm']+results['OTG_LIM']['mohm']
    downstream = 55+results['CAM_5V']['mohm']
    drop = .51*upstream + .50*downstream
    # Trial 203 mm jumper. Assume 28 AWG copper on both power conductors.
    jumper = 1000*RHO_70*2*.203/(.0804e-6)
    return dict(assumed_outer_um=microns, conductors=results, j8_to_j7_positive_mV=drop,
                trial_jumper_wire_only_mV=.51*jumper,
                remaining_mV_at_j8_5V00=5000-4750-drop,
                remaining_mV_at_j8_4V95=4950-4750-drop,
                example_70mA_j8_to_j7_positive_mV=.08*upstream+.07*downstream,
                depth_v3a_positive_mV_at_200mA=.2*results['V3A']['mohm'])


def budget(board):
    # TPS2553-1 equations 1-3, include 1% resistor extremes. Not a USB allocation.
    low = 25230/(43.2*1.01)**1.016
    typ = 23950/43.2**.977
    high = 22980/(43.2*.99)**.94
    led = 6*5.25/(220*.99)*1000
    assert led < PI['leds']
    assert low > PI['thermal_usb']+PI['usb_switches']
    full = sum(PI.values())
    assert full < 2500
    assert full-PI['thermal_usb']+high < 2500
    heat = (5.25-.2*.1-3.3)*.2
    # Upper capacitor scenario, ideal constant-current charge before CC attach.
    charge_ms = (220*1.20+10*1.10)*5.25/(low-PI['usb_switches'])
    paths = [screen_copper(board,um) for um in (35,25)]
    assert all(p['remaining_mV_at_j8_5V00'] > 0 for p in paths)
    return dict(pi_screen_mA=PI, total_mA=full, unallocated_mA=2500-full,
                led_no_forward_drop_mA=led, depth_shunt_mV=20, depth_shunt_mW=4,
                u1_W_at_5V25_nominal_output=heat, u1_rise_C_at_184C_per_W=heat*184,
                u8_threshold_mA=dict(low=low, nominal=typ, high=high),
                ideal_charge_ms=charge_ms, earliest_u8_fault_ms=3,
                copper_scenarios=paths)


def rounded(v):
    if isinstance(v,dict):
        return {k:rounded(x) for k,x in v.items()}
    if isinstance(v,list):
        return [rounded(x) for x in v]
    return round(v,3) if isinstance(v,float) else v


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so all checks are enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='refresh the analytical report only')
    args = parser.parse_args()
    board, sources, count = load_board()
    result = rounded(dict(release=False, measured=False, source=sources, pads_checked=count,
                          **budget(board)))
    dest = HERE/'power-budget.json'
    if args.write:
        dest.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    assert json.loads(dest.read_bytes()) == result, 'stale power budget'
    print(f'Checked {count} distinct electrical pins. Pi allocation {result["total_mA"]} mA.')
    for row in result['copper_scenarios']:
        print(row['assumed_outer_um'],'um copper, J8 to J7 positive path',
              row['j8_to_j7_positive_mV'],'mV. Remaining at J8 = 5.00 V',
              row['remaining_mV_at_j8_5V00'],'mV.')
    print('HOLD. Screening calculations only. Physical acceptance pending.')
