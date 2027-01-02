"""Read real netlists, geometry and the native clearance record. No printer or vehicle access."""
from pathlib import Path
import io,csv,sys,math,json,hashlib,os,re,subprocess,tempfile,xml.etree.ElementTree as ET
D=Path(__file__).resolve().parent
E=D.parents[1]
sys.path.insert(0,str(D.parent/'recessed'))
import validate_axial as axial
from optical_plates import p,read,ref,load,save
import numpy as np
H=D/'hub-r11'
R=E/'installed-s05/hub-r10'
cli=Path(os.environ['LOCALAPPDATA'])/'Programs/KiCad/10.0/bin/kicad-cli.exe'
def csvread(path):return list(csv.DictReader(path.read_text(encoding='utf-8-sig').splitlines()))
def csvout(name,head,rows,record):
    stream=io.StringIO()
    w=csv.writer(stream,lineterminator='\n')
    w.writerow(head);w.writerows(rows)
    if record:(H/name).write_bytes(stream.getvalue().encode())
    assert (H/name).read_text('utf8')==stream.getvalue()
def test(record):
    assert __debug__
    data={'release':False,'physical_test':False,'sources':[]}
    def take(path):data['sources'].append(ref(path))
    for f in [D/'wheel.rs',D/'fit.py',D/'carrier11.py',D/'mount.json',Path(__file__),D.parent/'recessed/validation.json',
              E/'low-power/README.md',E/'interaction/gpio.csv',E/'hub-r09/paths.rs',
              H/'top-review.csv',H/'erc.rpt',H/'drc.rpt',H/'top.png',R/'review-bom.csv',R/'review-cpl.csv']:
        take(f)
    for folder in (R,H):
        for suf in ['kicad_pcb','kicad_sch','kicad_pro']:take(folder/('Hub.'+suf))
    assert 'Errors 0  Warnings 0' in (H/'erc.rpt').read_text()
    assert all('Found 0 '+msg in (H/'drc.rpt').read_text() for msg in ['DRC violations','unconnected pads','Footprint errors'])
    with tempfile.TemporaryDirectory(dir=D)as td:
        t=Path(td)
        def exported(folder):
            dst=t/(folder.name+'.xml')
            # Work only on copies to avoid creating project-local session state on R10.
            tmp=t/folder.name
            tmp.mkdir()
            for ext in ['kicad_pro','kicad_sch']: (tmp/('Hub.'+ext)).write_bytes((folder/('Hub.'+ext)).read_bytes())
            subprocess.run([cli,'sch','export','netlist','--format','kicadxml','-o',dst,tmp/'Hub.kicad_sch'],check=True,cwd=tmp)
            xml=ET.parse(dst)
            return {(v.get('ref'),v.get('pin')):n.get('name').lstrip('/') for n in xml.findall('.//nets/net')for v in n.findall('node')},xml
        base,_=exported(R)
        nets,xml=exported(H)
        expected={}
        for side,j,r,h,a,b in [('L','J5','R18','R35','18','15'),('R','J6','R19','R36','16','29')]:
            assert [nets[j,k]for k in '1234']==['GND','PI_3V3','TACH_'+side,'TACH_'+side+'B']
            assert [nets[r,k] for k in '12']==['TACH_'+side,'RPM_'+side] and nets['J1',a]=='RPM_'+side
            assert base['J1',b].startswith('unconnected-')
            expected.update({(j,'4'):'TACH_'+side+'B',(h,'1'):'TACH_'+side+'B',(h,'2'):'RPM_'+side+'B',('J1',b):'RPM_'+side+'B'})
            for key,mpn in [(j,'BM04B-SRSS-TB'),(h,'RC0603FR-071KL')]:
                assert xml.find(f'.//comp[@ref="{key}"]/fields/field[@name="MPN"]').text==mpn
        assert base | expected==nets
        data['new_nets']=sorted(['.'.join(k)+' '+v for k,v in expected.items()])
        assert all(nets['J1',str(i)].startswith('unconnected-')for i in (7,12,19,23,24,26,31,35,38,40))
        # R10 reserves both optional I1 enables. R11 takes those pins.
        assert {row['proposed_net'] for row in csvread(E/'interaction/gpio.csv') if row['BCM'] in ('22','5')}=={'AMP_EN','MIC_EN'}
        data['kicad']=subprocess.check_output([cli,'version'],text=True).strip()
        exe=t/'measure.exe'
        subprocess.run(['rustc','--edition=2021','--test','-O',D/'wheel.rs','-o',exe],cwd=t,check=True)
        test_output=subprocess.check_output([exe,'--test-threads=1'],cwd=t,text=True)
        print(test_output,flush=True)
        assert 'test result: ok.' in test_output
        data['tests']=sorted(re.findall(r'test tests::(\w+) \.\.\. ok',test_output))
    pins=csvread(R/'pins.csv')
    for row in pins:
        r,pin=row['reference'],row['pin']
        if (r,pin) in expected:row['net']=expected[r,pin]
        if r in ['J5','J6']and pin=='3':row['function']='A'
    pinrows=[list(row.values())for row in pins]+[[r,k,'B' if r[0]=='J'else k,v]for (r,k),v in expected.items() if r!='J1']
    for r,pin,_,n in pinrows:
        if n!='NC':assert nets[r,pin]==n,(r,pin,n)
    assert set(nets)<={(r,pin)for r,pin,_,_ in pinrows}
    csvout('pins.csv',pins[0].keys(),pinrows,record)
    top={r['Ref']:r for r in csvread(H/'top-review.csv')}
    oldtop={r['Ref']:r for r in csvread(R/'top-review.csv')}
    assert top.keys()-oldtop.keys()=={'R35','R36'} and len(top)==58 and all(v['Side']=='top'for v in top.values())
    assert all(v==top[k]for k,v in oldtop.items() if k not in ('J5','J6'))
    bom={}
    for row in csvread(R/'review-bom.csv'):
        for n in row['Designator'].split(','):bom[n]=row['Comment']
    for k in ('J5','J6'):bom[k]=bom['J2']
    for k in ('R35','R36'):bom[k]=bom['R18']
    assert set(bom)==set(top)
    groups={}
    for k,n in sorted(bom.items()):groups.setdefault((n,top[k]['Package']),[]).append(k)
    csvout('review-bom.csv',['Comment','Designator','Footprint'],[[n,','.join(items),f]for (n,f),items in sorted(groups.items())],record)
    cpl={r['Designator']:list(r.values())for r in csvread(R/'review-cpl.csv')}
    for r in ('J5','J6','R35','R36'):
        v=top[r];cpl[r]=[r,v['PosX']+'mm',v['PosY']+'mm','Top',v['Rot']]
    csvout('review-cpl.csv',['Designator','Mid X','Mid Y','Layer','Rotation'],[cpl[r]for r in sorted(top)],record)
    data['fitted']=len(top)
    data['mpns']=len(groups)
    fit=load(D/'mount.json')
    for v in ('pcb','source','script'):read(fit[v])
    assert not fit['overlaps'] and len(fit['checks'])==46
    for n,v in fit['placements'].items():
        row=top[n]
        assert abs(v['xyz'][0]-(46.812-float(row['PosY'])-67))<.001
        assert abs(v['xyz'][1]-(float(row['PosX'])-132.5))<.001
        assert v['mpn']==bom[n]
    assert load(D.parent/'recessed/validation.json')==axial.audit()
    wheel=load(D.parent/'recessed/wheel/wheel.json')
    assert wheel['copies']==24
    v=np.concatenate([axial.mesh(f['file'])for f in wheel['meshes'].values()]+
                     [axial.mesh(p.items()[k]['stl'])for k in ('tread','rim-ring')])
    r0,r1,y0,_=axial.bounds(v)
    distances={}
    for k,row in fit['checks'].items():
        i,o,_,y=axial.bounds(np.array([row['bounds']]))
        distances[k]=round(float(np.maximum(np.maximum(r0-1-o,i-r1-1),y0-3-y).min()),3)
    data['min_swept_mm']=min(distances.values())
    assert data['min_swept_mm']>5.8
    data['min_lead_mm']=min(v[0]for k,row in fit['checks'].items()if 'lead' in k for v in row['nearby'].values())
    assert data['min_lead_mm']>1
    a,b=fit['optics']
    assert all(abs(math.hypot(x,z-123)-97)<1e-6 for x,z in [a,b])
    theta=math.degrees(math.atan2(a[1]-123,a[0])-math.atan2(b[1]-123,b[0]))
    assert abs(theta-18.75)<1e-6 and abs(theta/15%1-.25)<1e-6
    assert b[0]-a[0]>14
    data['optical_chord_mm']=round(math.dist(a,b),3)
    data['optical_pitch_deg']=round(theta,3)
    data['routes_mm']={}
    for side,r in fit['routes'].items():
        data['routes_mm'][side]=[round(sum(map(math.dist,v,v[1:])),2)for v in (r[:9],r[8:],fit['branches'][side])]
    # A counterexample to single-channel width coding. Same observed level times at
    # constant forward speed or varying reverse speed. Each reverse interval can
    # have a smooth velocity profile with 10 rpm magnitude at either endpoint.
    f=[7,7,8,8]; rev=[7,8,8,7]
    durations=[deg/60 for deg in f]
    averages=[deg/dt/6 for deg,dt in zip(rev,durations)]
    assert all(abs(dt*avg*6-deg)<1e-9 for dt,avg,deg in zip(durations,averages,rev))
    data['single_channel_example']=dict(rpm_forward=10,angles_deg=f,reverse_angles_deg=rev,
        interval_ms=[round(dt*1e3,3)for dt in durations],reverse_mean_rpm=[round(-v,4)for v in averages])
    data['trust_summary']=dict(high='Netlist delta, KiCad reports, synthetic transitions and hash checks',
        medium='Rigid gauge and swept mesh screen only',unknown='Real contrast, assembly tolerances, timing, EMC, firmware and stopping behavior')
    if record:save(D/'checks.json',data)
    assert load(D/'checks.json')==data
    print({k:v for k,v in data.items()if k not in ('sources','trust_summary','single_channel_example','tests')})
if __name__=='__main__':test(sys.argv[1:]==['--record'])
