"""Read-only KiCad and installed skill checks for the two Roller boards.
Run with KiCad's Python. Outputs from external analyzers are temporary.
"""
from xml.etree import ElementTree as ET
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import pcbnew

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SKILLS = Path(os.environ.get("ROLLER_SKILLS", Path.home() / ".codex/skills"))
CLI = Path(pcbnew.__file__).resolve().parent / "kicad-cli.exe"
if not CLI.exists():
    CLI = Path(sys.executable).with_name("kicad-cli.exe")
if not CLI.exists():
    CLI = "kicad-cli"
ANALYSIS = SKILLS / "kicad/scripts"
REVIEW = SKILLS / "kicad-schematic-review/scripts"


def run(cwd, *args):
    result = subprocess.run(args, cwd=cwd, capture_output=True, encoding="utf-8",
                            errors="replace", env=dict(os.environ, PYTHONUTF8="1"))
    if result.returncode:
        raise RuntimeError(f"{args} failed\n{result.stdout[-500:]}\n{result.stderr[-1500:]}")
    return result.stdout


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalize(net):
    return 'NC' if net.startswith('unconnected-') else net.lstrip('/')


def analyze(folder, name, temp):
    sch = folder / (name + ".kicad_sch")
    pcb = folder / (name + ".kicad_pcb")
    sources = [sch, pcb, folder / (name + ".kicad_pro"), folder / "bom.csv"]
    sources += [folder/"sym-lib-table", folder/"fp-lib-table", *folder.glob("*.kicad_sym"),
                *folder.glob("*.pretty/*.kicad_mod")]
    if name == 'Power':
        sources.append(folder.parent/"RollerPower.kicad_sym")
    def fingerprints():
        return {f.relative_to(ROOT).as_posix(): sha(f) for f in sorted(sources)}
    before = fingerprints()

    def skill(script, *args):
        return run(temp, sys.executable, "-B", script, *args)

    # The recursive inventory otherwise includes the retired power/board/work/RevB.
    snapshot = temp / folder.relative_to(ROOT)
    for source in sources:
        path = temp / source.relative_to(ROOT)
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, path)
    sch, pcb = snapshot / sch.name, snapshot / pcb.name
    inventory = json.loads(skill(REVIEW/"inventory_project.py", snapshot))
    extracted = json.loads(skill(REVIEW/"extract_kicad_sch.py", sch))
    context = json.loads(skill(REVIEW/"build_review_context.py", snapshot))
    assert len(inventory['schematic_files']) == len(inventory['pcb_files']) == 1
    assert extracted['counts']['sheets'] == 0
    result = dict(source=before, sheets=1, release=False,
                  checklists=[Path(c['path']).stem for c in context['checklists'] if c['applies']],
                  skill_findings_by_confidence={}, automatic_datasheet_review=False)
    if name == 'Hub':
        assert any('Fit J1 on top' in t['text'] for t in context['schematic_texts'])
    for script, args, out in [
        ("analyze_schematic", [sch], "schematic.json"),
        ("analyze_pcb", [pcb, "--full", "--schematic", "schematic.json"], "pcb.json"),
        ("cross_analysis", ["--schematic", "schematic.json", "--pcb", "pcb.json"], "cross.json")
    ]:
        skill(ANALYSIS / (script + ".py"), *args, "--output", out)
        data = json.loads((temp/out).read_bytes())
        result['skill_findings_by_confidence'][script] = data['trust_summary']['by_confidence']
        if script == 'analyze_pcb':
            footprint_count = len(data['footprints'])
        if script == 'cross_analysis':
            result['cross_advisories'] = sorted(item['summary'] for item in data['findings'])
    skill(SKILLS/'emc/scripts/analyze_emc.py', '--schematic','schematic.json',
          '--pcb','pcb.json','--output','emc.json')
    emc = json.loads((temp/'emc.json').read_bytes())
    result['emc_screen'] = dict(by_severity=emc['summary']['by_severity'],
        review=[{'rule':i['rule_id'],'summary':i['summary'],'nets':i.get('nets',[]),
                 'detail':i.get('description','')} for i in emc['findings'] if i['severity']=='error'])
    run(temp, CLI, "sch", "erc", "--format", "json", "-o", "erc.json", sch)
    run(temp, CLI, "pcb", "drc", "--refill-zones", "--schematic-parity",
        "--format", "json", "-o", "drc.json", pcb)
    erc = json.loads((temp/'erc.json').read_bytes())
    drc = json.loads((temp/'drc.json').read_bytes())
    result['kicad'] = drc['kicad_version']
    result['native_checks'] = dict(erc=sum(len(sheet['violations']) for sheet in erc['sheets']),
                                   drc=len(drc['violations']), unrouted=len(drc['unconnected_items']),
                                   parity=len(drc['schematic_parity']))
    assert not any(result['native_checks'].values()), result['native_checks']
    run(temp, CLI, 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', 'pins.xml', sch)
    nets = {(n.get('ref'), n.get('pin')): normalize(group.get('name'))
            for group in ET.parse(temp/'pins.xml').findall('./nets/net')
            for n in group.findall('node') if not n.get('ref').startswith('#')}
    board = pcbnew.LoadBoard(str(pcb))
    footprints = {f.GetReference(): f for f in board.GetFootprints()}
    assert len(footprints) == footprint_count
    pads = {(ref, d.GetNumber()): normalize(d.GetNetname())
            for ref, f in footprints.items() for d in f.Pads() if d.GetNetname()}
    assert pads == nets, set(pads.items()) ^ set(nets.items())
    # This extractor may split unnamed connections, notably the INA250 shunt.
    # Use KiCad native net names for those instead of inferring disconnected pins.
    sch_pins = {(c['reference'], p['pin_number']):
                ('NC' if p['position'] in extracted['no_connects'] else p['net'])
                for c in extracted['components'] if not c['reference'].startswith('#')
                for p in c['pins']}
    assert sch_pins.keys() == pads.keys()
    unnamed = []
    for key, net in sch_pins.items():
        if net.startswith('__unnamed_'):
            unnamed.append('.'.join(key))
        else:
            assert net == pads[key], (key, net, pads[key])
    result['native_only_names'] = sorted(unnamed)
    result['electrical_pins'] = len(nets)
    result['footprints'] = len(footprints)
    result['fitted'] = sum(not f.IsDNP() and not ref.startswith('H')
                           for ref, f in footprints.items())
    points = [pcbnew.ToMM(point) for g in board.GetDrawings() if g.GetLayer() == pcbnew.Edge_Cuts
              for point in [g.GetStart(), g.GetEnd()]]
    result['size_mm'] = [round(max(a)-min(a), 3) for a in zip(*points)]
    assert board.GetCopperLayerCount() == 4
    def check(ref, expected):
        for pin, net in expected.items():
            assert pads[ref, str(pin)] == net, (ref, pin)
    if name == 'Hub':
        assert result['size_mm'] == [86,95] and result['fitted'] == 52
        check('J1',{12:'NC',35:'NC',38:'NC',40:'NC',15:'NC',29:'NC',36:'USB_EN',
                    32:'PWM_FWD',33:'PWM_FLOOR',22:'EN_B',17:'PI_3V3',2:'SYS_5V',4:'SYS_5V'})
        with (folder/'pins.csv').open(encoding='utf-8-sig') as fp:
            header = {int(row['pin']):row['function'] for row in csv.DictReader(fp)
                      if row['reference']=='J1'}
        result['interaction'] = check_interaction(temp,pads,header)
        assert header[36]=='IO16' and header[22]=='IO25'
        check('U8',{3:'USB_EN',1:'OTG_RAW'})
        for i,net in enumerate(['DP','DM','CC1','CC2'],7):
            check(f'D{i}',{1:net,2:'GND'})
        check('R4',{1:'SYS_5V',2:'OPT_5V'})
        check('U5',{1:'SYS_5V',2:'OPT_5V'})
        check('U2',{1:'OPT_5V',2:'GND',3:'EN_B',5:'V3B'})
        check('C3',{1:'OPT_5V',2:'GND'})
        check('C4',{1:'V3B',2:'GND'})
        check('R2',{1:'EN_B',2:'GND'})
        check('U3',{1:'GND',2:'GND',3:'MUX_RST',5:'SDA_A',6:'SCL_A',9:'SDA_B',10:'SCL_B'})
        check('J3',{1:'GND',2:'V3B',3:'SDA_B',4:'SCL_B'})
        assert all(footprints[r].IsDNP() for r in ('J3','C3','C4','R2','U2'))
        assert footprints['J1'].GetLayer()==pcbnew.F_Cu
        result['fit_trial'] = placement_screen(board, footprints, folder)
    else:
        assert result['size_mm'] == [86,56] and result['fitted'] == 60
        check('U3',{14:'SW2'})
        check('L2',{1:'SW2',2:'PI_RAW'})
        check('F2',{1:'PI_RAW',2:'PI_OUT'})
        check('J3',{1:'PI_OUT',2:'NC',3:'NC',4:'GND'})
    assert before == fingerprints()
    return result


def check_interaction(temp, pads, header):
    from make_draft import draft, PINS
    files = draft()
    for filename, content in files.items():
        assert (HERE/filename).read_text(encoding='utf8') == content, filename
    # KiCad can create project-local state even during command-line ERC.
    # Resolve the library tables against the R09 snapshot beside this one.
    stage = temp/'interaction'
    stage.mkdir()
    for name in ('Interaction.kicad_sch','Interaction.kicad_pro','Voice.kicad_sym',
                 'sym-lib-table','fp-lib-table'):
        shutil.copyfile(HERE/name,stage/name)
    sch = stage/'Interaction.kicad_sch'
    run(temp, CLI, 'sch','erc','--format','json','-o','proposal.json',sch)
    erc = json.loads((temp/'proposal.json').read_bytes())
    assert not any(s['violations'] for s in erc['sheets']), erc
    run(temp, CLI, 'sch','export','netlist','--format','kicadxml','-o','proposal.xml',sch)
    root = ET.parse(temp/'proposal.xml')
    nets = {(n.get('ref'),n.get('pin')):normalize(g.get('name'))
            for g in root.findall('./nets/net') for n in g.findall('node')
            if not n.get('ref').startswith('#')}
    expected = pads.copy()
    reserved = {}
    for pin, bcm, function, net, purpose in PINS:
        key = ('J1',str(pin))
        assert header[pin]==function and expected[key]=='NC' and bcm not in reserved
        expected[key]=net
        reserved[bcm]=pin
    assert len(reserved)==12
    assert reserved=={18:12,19:35,20:38,21:40,22:15,5:29,10:19,11:23,8:24,4:7,6:31,7:26}
    assert [nets['J1',str(p)] for p in (21,27,28)]==['NC']*3
    with (HERE/'additions.csv').open(encoding='utf8') as fp:
        for row in csv.DictReader(fp):
            key=(row['reference'],row['pin'])
            assert key not in expected
            expected[key]=row['net']
    assert nets==expected, set(nets.items()) ^ set(expected.items())
    def order(ref, spec):
        assert [nets[ref,str(i+1)] for i in range(len(spec.split()))]==spec.split(), ref
    assert [nets['J1',str(i)] for i in (7,26,31)]==['EP_RST_N','EP_DC','EP_BUSY']
    order('U9', 'GND NC WS MIC_EN GND BCLK MIC_SD PI_3V3')
    order('U10','GND NC WS MIC_EN PI_3V3 BCLK MIC_SD PI_3V3')
    order('U11','SPK_SD GAIN GND AMP_EN NC NC SYS_5V SYS_5V SPK_P SPK_N GND NC NC WS GND BCLK GND')
    order('J9', 'SPK_P SPK_N')
    order('J10','PI_3V3 GND EP_SDI EP_SCK EP_CS_N EP_DC EP_RST_N BUSY_RAW')
    order('D11','GND LAMP_A')
    for i, pair in enumerate(['MIC_EN GND','MIC_SD GND','MIC_EN LAMP_A','AMP_EN GND',
                              'SYS_5V GAIN','PCM_CK BCLK','PCM_WS WS','EP_TX EP_SDI',
                              'EP_CK EP_SCK','PI_3V3 EP_CS_N','EP_BUSY BUSY_RAW'],24):
        order('R'+str(i),pair)
    for i in range(14,20):
        order('C'+str(i),('SYS_5V' if i in (16,17) else 'PI_3V3')+' GND')
    refs={ref for ref,_ in nets}-{ref for ref,_ in pads}
    return dict(erc=0, electrical_pins=len(nets), gpio_bcm_to_header=reserved,
                preserved_existing_pins=len(pads)-len(PINS), new_parts=len(refs),
                stereo_channels=2, bclk_Hz=48000*2*32, routed=False, release=False,
                source={name:sha(HERE/name) for name in [*files,'Interaction.kicad_pro',
                        'sym-lib-table','fp-lib-table','make_draft.py']})


def placement_screen(board, footprints, folder):
    # AABB screening against the installed Limo model and KiCad F.Cu.
    model = json.loads((folder/'installed/assembly.json').read_bytes())
    for record in [model['model'], *model['inputs']]:
        assert sha(ROOT.parent/record['path']) == record['sha256'], record['path']
    def box(name):
        pose = model['poses'][str(model['parts'][name])]
        return [pose['bbox_min'],pose['bbox_max']]
    z0 = round(box('QT cable')[0][2],2)
    assert z0==176.6 and box('Cover')[1][1]==47
    def overlaps(one, two):
        return all(a<d and c<b for a,b,c,d in zip(*one,*two))
    def hits(bounds):
        return sorted(k for k in model['parts'] if k!='Cover' and overlaps(bounds,box(k)))
    def proposal(x,y,w,h,d,z=z0):
        return [[x-w/2,y-h/2,z],[x+w/2,y+h/2,z+d]]
    trials = {
        'mic_minus_y':proposal(60,-34,7,6,4), 'mic_plus_y':proposal(60,34,7,6,4),
        'amp':proposal(50,-8,13,10,4), 'J9':proposal(60,6,9,9,16),
        'J10':proposal(48,10,9,24,17), 'D11_light_pipe':proposal(20,-35,5,4,49),
        'lid_module_space':proposal(31,0,49,45,15,212),
    }
    for name,bounds in trials.items():
        assert not hits(bounds), (name,hits(bounds))
        assert not any(overlaps(bounds,b) for k,b in trials.items() if k!=name), name
        if name=='lid_module_space':
            continue
        (x,y,z),(x2,y2,z2)=bounds
        rect=pcbnew.BOX2I(pcbnew.VECTOR2I(pcbnew.FromMM(132.5+y),pcbnew.FromMM(70+x)),
                          pcbnew.VECTOR2I(pcbnew.FromMM(y2-y),pcbnew.FromMM(x2-x)))
        refs=[r for r,f in footprints.items() if f.GetBoundingBox(False,False).Intersects(rect)]
        tracks={t.GetNetname() for t in board.GetTracks() if t.HitTest(rect,False,0) and
                (t.GetLayer()==pcbnew.F_Cu or isinstance(t,pcbnew.PCB_VIA))}
        assert not refs and not tracks,(name,refs,tracks)
    side_vents=[proposal(60,y,3,13,3,179) for y in (-40.5,40.5)]
    assert not any(hits(v) for v in side_vents)
    return dict(limo_model=model['model']['sha256'],assembly_record=sha(folder/'installed/assembly.json'),
                proposed_boxes_mm=trials,side_vent_boxes_mm=side_vents,rigid_overlaps_except_cover=0,
                rejected_vertical_mic_paths=[hits(proposal(60,y,5,5,50)) for y in (-34,34)],
                spacing_mm=68,ideal_max_delay_samples_at_343m_s=round(.068*48000/343,2),
                front_track_or_via_hits_in_board_boxes=0, routed=False, cable_fit_qualified=False)


def power_screen(report):
    """Use the project's proposed-load conventions. All currents below are in mA."""
    hub = ROOT/'hub-r09'
    power = ROOT/'power/board'
    budget = json.loads((hub/'power-budget.json').read_bytes())
    ratings = json.loads((power/'ratings.json').read_bytes())
    assert all(sha(hub/k)==v for k,v in budget['source'].items())
    assert ratings['pcb']==report['Power']['source']['power/board/Power.kicad_pcb']
    with (power/'fuses.csv').open(encoding='utf-8-sig') as fp:
        f2 = next(r for r in csv.DictReader(fp) if r['Fuse']=='F2')
    assert f2['Output']=='J3'
    target = round(1000*ratings['pi']['source_target_A'])
    base = budget['total_mA']
    thermal = budget['pi_screen_mA']['thermal_usb']
    limit = budget['u8_threshold_mA']['high']
    reserves = dict(stereo_and_indicator=10, display=50, amp=150)
    cases = {}
    for label,amp in [('muted',0),('low_gain',reserves['amp']),('stress',250)]:
        load = base+reserves['stereo_and_indicator']+reserves['display']+amp
        corner = round(load-thermal+limit,3)
        cases[label] = dict(amp=amp, total=load, target_margin=target-load,
                            usb_limit_substitution=corner, margin_at_limit=round(target-corner,3),
                            f2_25C_margin=round(1000*float(f2['25 C screen A']))-load,
                            f2_example_70C_margin=round(1000*float(f2['70 C screen A']))-load)
    # Full-scale sine into a resistive load, using the gain reference on MAX98357A p. 5.
    sine = [round(10**((2.1+gain)/10)/8,3) for gain in [2.4,3.0,3.6]]
    return dict(measured=False, release=False, baseline_mA=base, target_mA=target,
                assumed_mA=reserves, cases_mA=cases, sine_example_W=sine,
                sources={p.relative_to(ROOT).as_posix():sha(p) for p in
                         [hub/'power-budget.json',power/'ratings.json',power/'fuses.csv']})


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Checks require assertions")
    report = {}
    for board, subdir in [("Hub","hub-r09"),("Power","power/board")]:
        with tempfile.TemporaryDirectory(prefix="roller_check_") as td:
            report[board] = analyze(ROOT/subdir, board, Path(td))
        print(board,report[board]['native_checks'],report[board]['electrical_pins'],'pins',flush=True)
    report['proposal'] = power_screen(report)
    content = (json.dumps(report, indent=2)+'\n').encode()
    out = HERE/'checks.json'
    if '--write' in sys.argv:
        out.write_bytes(content)
    assert out.read_bytes() == content, 'Evidence changed. Review before updating checks.json.'
