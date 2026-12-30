"""R10 functional consistency checks. All plots and simulated firmware output in temporary folders."""
from carrier import *
import sys
def temporary_net(source,tmp,prefix):
    path=tmp/(prefix+'.xml')
    cli('sch','export','netlist','--format','kicadxml','--output',path,source)
    return {(v.get('ref'),v.get('pin')):n.get('name').lstrip('/') for n in ET.parse(path).findall('.//nets/net') for v in n.findall('node')}

def copper(src,tmp):
    tmp.mkdir()
    for ext in ('.kicad_pcb','.kicad_pro'):shutil.copyfile(src/('Hub'+ext),tmp/('Hub'+ext))
    cli('pcb','export','gerbers','--no-x2','--no-netlist','--no-protel-ext','--layers','F.Cu,In1.Cu,In2.Cu,B.Cu','--output',tmp,tmp/'Hub.kicad_pcb')
    plots={}
    for layer in tmp.glob('*.gbr'):
        body='\n'.join(s for s in layer.read_text().splitlines() if not ('CreationDate' in s or 'Created by' in s))
        plots[layer.name]=hashlib.sha256(body.encode()).hexdigest()
    assert len(plots)==4,plots
    return plots

def guard(tmp,nets):
    root=tmp/'check'
    path=root/'power/rev-g'
    path.mkdir(parents=True)
    (root/'hub-r09').mkdir()
    with (root/'hub-r09/pins.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['reference','pin','name','net'])
        for (r,p),n in nets.items():w.writerow([r,p,'',n])
    s=(G/'guard.py').read_text()
    before="[(5,'L',16),(6,'R',18)]"
    assert s.count(before)==1
    # Remap import-time assertions only. All original state logic and trials are unchanged.
    s=s.replace(before,"[(5,'L',18),(6,'R',16)]")
    out(path/'guard.py',s)
    subprocess.run([sys.executable,'-B',path/'guard.py'],check=True)
    report=json.loads((path/'guard.json').read_bytes())
    assert report==json.loads((G/'guard.json').read_bytes())
    return report

def test():
    assert __debug__
    assert revision()==tuple((R/('Hub.'+e)).read_text(encoding='utf8')for e in ['kicad_pcb','kicad_sch'])
    assert 'Errors 0  Warnings 0' in (R/'erc.rpt').read_text()
    assert all(('Found 0 '+x) in (R/'drc.rpt').read_text() for x in ['DRC violations','unconnected pads','Footprint errors'])
    with tempfile.TemporaryDirectory(dir=D) as folder:
        tmp=Path(folder)
        old=copper(H,tmp/'old')
        new=copper(R,tmp/'new')
        assert new==old,(old,new)
        a=temporary_net(H/'Hub.kicad_sch',tmp,'base')
        b=temporary_net(R/'Hub.kicad_sch',tmp,'change')
        g=temporary_net(G/'Power.kicad_sch',tmp,'drive')
        changed={key for key in a.keys()|b.keys() if a.get(key)!=b.get(key)}
        assert changed=={('J1','16'),('J1','18')},changed
        check=guard(tmp,b)
    oldset={x for row in csvin(H/'factory-bom.csv') for x in row['Designator'].split(',')}
    top={v['Ref']:v for v in csvin(R/'top-review.csv')}
    assert set(top)==oldset|ADD and all(v['Side']=='top' for v in top.values())
    assert len(top)==56
    fit=json.loads((D/'port-fit.json').read_bytes())
    rows=[]
    for side,j,r,pin,gpio,sign in [('L','J5','R18','18',24,1),('R','J6','R19','16',23,-1)]:
        assert [b[j,k] for k in '123']==['GND','PI_3V3','TACH_'+side]
        assert [b[r,k] for k in '12']==['TACH_'+side,'RPM_'+side]
        assert b['J1',pin]=='RPM_'+side
        assert [g[j,k]for k in '123']==['PWM_'+side,side+'_PWR','GND']
        for ref,oldref in [(j,'J6'if sign>0 else 'J5'),(r,'R19'if sign>0 else 'R18')]:
            pos=top[ref]
            xyz=fit['placements'][oldref]['xyz']
            assert abs(xyz[0]-(46.812-float(pos['PosY'])-67))<.001
            assert abs(xyz[1]-(float(pos['PosX'])-89.5-43))<.001 and xyz[1]*sign>0
            assert float(pos['Rot'])+90==fit['placements'][oldref]['angle']
        rows.append(dict(side=side,hub=j,resistor=r,BCM=gpio,pi_pin=pin,servo_output=j,servo_net='PWM_'+side))
    assert not any(vol>1e-5 for o in fit['tests'].values()for _,vol in o['exact_mm_mm3'].values())
    sources=[H/'factory-bom.csv',G/'guard.py',G/'guard.json',G/'Power.kicad_sch',D/'carrier.py',D/'port-fit.json',Path(__file__)]
    sources += [x/('Hub.'+e)for x in (R,H)for e in ['kicad_pcb','kicad_sch','kicad_pro']]
    sources += [R/f for f in ('erc.rpt','drc.rpt','top-review.csv')]
    proof=dict(release=False,scope='Offline comparison only. No board or sensor tested.',kicad=subprocess.check_output([EXE,'version'],text=True).strip(),
        copper_matching_sha256=old,changed_pins=sorted(changed),parts=len(top),added=sorted(ADD),feedback=rows,guard_example=check,
        trust_summary=dict(high='KiCad file agreement, population and copper comparison',medium='Rigid port envelope and STEP screen',unknown='Real cables, sensor signals, timing and stopping behaviour'),
        inputs={x.relative_to(D.parent).as_posix():sha(x)for x in sources})
    out(R/'comparison.json',json.dumps(proof,indent=2)+'\n')
    print('PASS',rows,check['first_RUN_low_ms'])
if __name__=='__main__':test()
