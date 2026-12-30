from pathlib import Path
import sys, tempfile, shutil, json, csv, io, math, itertools
from xml.etree import ElementTree as ET
from make_i2 import draft, PINS
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
BASE=ROOT/'hub-r09'
sys.path.insert(0,str(ROOT/'interaction'))
from check_boards import CLI, run, normalize, sha, pcbnew, REVIEW, ANALYSIS

def schematic(tmp):
    stage=tmp/HERE.name
    stage.mkdir()
    base=tmp/BASE.name
    base.mkdir()
    shutil.copytree(BASE/'Roller.pretty',base/'Roller.pretty')
    shutil.copyfile(BASE/'R300.kicad_sym',base/'R300.kicad_sym')
    files=draft()
    for name,s in files.items():
        assert (HERE/name).read_text(encoding='utf8')==s, name
    for name in ['Interaction2.kicad_sch','Interaction2.kicad_pro','sym-lib-table','fp-lib-table','PanelIO.kicad_sym']:
        shutil.copyfile(HERE/name,stage/name)
    sch=stage/'Interaction2.kicad_sch'
    run(tmp,CLI,'sch','erc','--format','json','-o','erc.json',sch)
    erc=json.loads((tmp/'erc.json').read_bytes())
    errors=[v for s in erc['sheets'] for v in s['violations']]
    assert not errors, (len(errors),errors[:3])
    run(tmp,CLI,'sch','export','netlist','--format','kicadxml','-o','pins.xml',sch)
    tree=ET.parse(tmp/'pins.xml')
    nets={(n.get('ref'),n.get('pin')):normalize(g.get('name')) for g in tree.findall('./nets/net')
          for n in g.findall('node') if not n.get('ref').startswith('#')}
    board=pcbnew.LoadBoard(str(BASE/'Hub.kicad_pcb'))
    old={(f.GetReference(),p.GetNumber()):normalize(p.GetNetname())for f in board.GetFootprints()
         for p in f.Pads() if p.GetNetname()}
    assert len(old)==259,len(old)
    expected=old.copy()
    headers={int(r['pin']):r['function'] for r in csv.DictReader((BASE/'pins.csv').read_text(encoding='utf-8-sig').splitlines()) if r['reference']=='J1'}
    for pin,bcm,fn,net,_ in PINS:
        assert old['J1',str(pin)]=='NC' and headers[pin]==fn
        expected['J1',str(pin)]=net
    assert {b:p for p,b,*_ in PINS}=={10:19,11:23,8:24,4:7,22:15,7:26,6:31}
    for row in csv.DictReader(io.StringIO(files['additions.csv'])):
        key=(row['reference'],row['pin'])
        assert key not in expected
        expected[key]=row['net']
    assert expected==nets,[(k,v,nets.get(k)) for k,v in expected.items() if nets.get(k)!=v][:6]
    # Independent of the generator. Check each buffered input against its actual output.
    for a,y,src,dst in [(2,18,'P_TX','TX_SRC'),(4,16,'P_CK','SCK_SRC'),(6,14,'P_CS_N','DISP_CS_N'),
            (8,12,'P_DC','DISP_DC'),(11,9,'P_RST_N','DISP_RST_N'),(13,7,'P_LIGHT','DISP_BL'),
            (15,5,'TP_IRQ','P_IRQ'),(17,3,'GND','NC')]:
        assert (nets['U9',str(a)],nets['U9',str(y)])==(src,dst)
    assert [nets['J9',str(n)] for n in range(1,19)]==(
        'V3B DISP_BL GND DISP_CK DISP_TX NC DISP_DC DISP_RST_N DISP_CS_N NC NC DISP_RST_N SCL_B SDA_B TP_IRQ NC NC NC').split()
    assert [nets['U3',str(n)]for n in (9,10)]==['SDA_B','SCL_B']
    assert [nets['J1',str(n)] for n in (12,35,38,40,29)]==['NC']*5
    assert [nets['J8',str(n)] for n in (1,2,3)]==['OTG_RAW','DM','DP']
    dnp={x.get('ref')for x in tree.findall('./components/comp') if x.find("./property[@name='dnp']") is not None}
    assert {f.GetReference() for f in board.GetFootprints() if f.IsDNP()}-{'U2','R2','C3','C4'}==dnp,dnp
    parts=len({x.get('ref') for x in tree.findall('./components/comp')}-dnp-{'H1','H2'})
    assert parts==68,parts
    run(tmp,CLI,'sch','export','pdf','-o','Interaction2.pdf',sch)
    extracted=json.loads(run(tmp,sys.executable,'-B',REVIEW/'extract_kicad_sch.py',sch))
    assert extracted['counts']['sheets']==0
    run(tmp,sys.executable,'-B',ANALYSIS/'analyze_schematic.py',sch,'--output','review.json')
    analysis=json.loads((tmp/'review.json').read_bytes())
    if '--write' in sys.argv:
        shutil.copyfile(tmp/'Interaction2.pdf',HERE/'Interaction2.pdf')
    return dict(erc=0,kicad=erc['kicad_version'],old_pins=len(old),preserved=len(old)-len(PINS),
                proposed_pins=len(nets),fitted=parts,unfitted=sorted(dnp),skill_screen=analysis['trust_summary']['by_confidence'])


def survey():
    inputs={}
    def read(path):
        inputs[path.relative_to(ROOT.parent).as_posix()]=sha(path)
        return json.loads(path.read_bytes())
    m=read(BASE/'installed/assembly.json')
    harness=read(BASE/'harness/check.json')
    k=read(ROOT.parent/'design/roller-k9/review/views.json')
    power=read(ROOT/'power/board/mount/fit.json')
    leads=read(ROOT/'power/board/planning.json')
    budget=read(BASE/'power-budget.json')
    array=read(HERE/'array.json')
    for n in ['Hub.kicad_sch','Hub.kicad_pcb']:
        assert budget['source'][n]==sha(BASE/n)
        inputs['electronics/hub-r09/'+n]=sha(BASE/n)
    for n in ('Interaction2.kicad_sch','PanelIO.kicad_sym','additions.csv','gpio.csv'):
        inputs['electronics/interaction-02/'+n]=sha(HERE/n)
    for row in power['sources'][:2]:
        assert inputs[row['path']]==row['sha256']
    def pose(doc,id,dx=0):
        return [[x+dx,y,z]for x,y,z in (doc['poses'][str(id)][name]for name in ['bbox_min','bbox_max'])]
    installed={'R09 '+n:pose(m,v,-33)for n,v in m['parts'].items() if n!='Cover'}
    installed.update({'E04 '+n:box for n,box in power['module_boxes'].items()})
    for side in ['left','right','singles']:
        installed.update({'K9 '+side+' '+n:pose(k,v) for n,v in k[side].items()if n not in ('wheel-center','frame-coupon')})
    routes={k:v['waypoints_mm'] for k,v in leads['harness'].items()}
    for label,key in [('T2','t2_trial_points_mm'),('depth','depth_wire_waypoints_mm')]:
        routes[label]=[[x-33,y,z] for x,y,z in harness[key]]
    def distance(a,b):
        return math.sqrt(sum(max(x-v,u-y,0)**2 for x,y,u,v in zip(*a,*b)))
    def points():
        for key,route in routes.items():
            for a,b in zip(route,route[1:]):
                count=max(1,math.ceil(math.dist(a,b)/0.5))
                for i in range(count+1):
                    yield key,[l+(h-l)*i/count for l,h in zip(a,b)]
    samples=list(points())
    def lead_gap(box):
        # 2 mm bundle radius plus worst-case distance to the nearest sampled centre.
        return min((round(distance((pt,pt),box)-2.25,3),n)for n,pt in samples)
    def screen(box):
        d,n=min((distance(b,box),n) for n,b in installed.items())
        margin=123-max(math.hypot(x,z-123)for x,_,z in itertools.product(*zip(*box)))
        return dict(box=box,rigid_gap_mm=round(d,3),nearest=n,wire_gap_mm=lead_gap(box),
                    radial_margin_mm=round(margin,3))
    gauges={}
    assert array['largest_pcb_arc_radius']<37.51
    for n,box in [('array',[[-35.51,-37.51,223],[39.51,37.51,235]]),
                  ('hub',[[-27,-74,151],[30.4,-56,203.4]]),
                  ('lcd',[[-36.53,-100.54,218],[36.53,-50,228.06]])]:
        gauges[n]=r=screen(box)
        assert min(r['rigid_gap_mm'],r['wire_gap_mm'][0],r['radial_margin_mm'])>0, r
        installed[n]=box
    # A rejected 51 degree rear sketch. Sample each existing cable within the oriented block.
    c,s=math.cos(math.radians(51)),math.sin(math.radians(51))
    rear=[[0,-12,0],[50.54,61.06,10.06]]
    rear_gaps={n:100 for n in routes}
    for n,(x,y,z) in samples:
        pt=[(x+86)*s+(z-204)*c,y,(x+86)*c-(z-204)*s]
        rear_gaps[n]=min(rear_gaps[n],round(distance([pt,pt],rear)-2.25,3))
    hits=sorted(n for n,d in rear_gaps.items() if d<=0)
    assert hits==['J1','J7','J8'],rear_gaps
    # Ideal plane wave delays relative to one microphone. No room noise or sampling error.
    def unique(mics):
        return len({tuple(round((x-mics[0][0])*math.cos(a)+(y-mics[0][1])*math.sin(a),6)
                    for x,y in mics[1:]) for a in map(math.radians,range(360))})
    origins=list(array['microphone_origins'].values())
    counts=[unique([(0,-34),(0,34)]),unique(origins[:3]),unique(origins)]
    assert counts==[181,360,360]
    base=budget['total_mA']-budget['pi_screen_mA']['thermal_usb']
    assert base==1600
    assert k['poses'][str(k['right']['wheel'])]['bbox_max'][1]<-108.39
    return dict(release=False,physical_tests=False,source_sha256=inputs,units='mm',bodies=gauges,
                rear_conflicts=hits,rear_gap_screen_mm=rear_gaps,ideal_signatures_for_2_3_4=counts,
                screen_gaps_to_wheel_mm={n:round(108.4-50-h,2) for n,h in
                    [('2.4',43.3),('2.66',37),('2.8',50.54),('3.5',61)]},
                spi_ms_at_8MHz={str(n):round(16*n/8000,2) for n in (80*80,320*240,480*320)},
                pi_without_hub_load_mA=base)

if __name__=='__main__':
    assert __debug__
    data=survey()
    with tempfile.TemporaryDirectory() as work:
        data['kicad']=schematic(Path(work))
    report=HERE/'checks.json'
    if '--write' in sys.argv:
        report.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
    assert json.loads(report.read_bytes())==json.loads(json.dumps(data))
    print(data['bodies'],data['rear_conflicts'],data['kicad'])
