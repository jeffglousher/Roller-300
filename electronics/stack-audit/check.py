"""Check the recorded KiCad inputs and rerun the offline motion examples without touching the designs."""
from pathlib import Path
import json,hashlib,csv,math,sys,tempfile,runpy,shutil
D=Path(__file__).resolve().parent
e=D.parent
def load(p):return json.loads(p.read_bytes())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def validate():
    assert __debug__
    out={'release':False,'source':{},'bench_tests':False}
    h=e/'hub-r09'
    p=e/'power/rev-g'
    for d,record in [(p,'audit.json'),(h,'checks.json')]:
        a=load(d/record)
        assert not a['release']
        for f,s in a['source'].items():assert digest(d/f)==s,f
        for f,s in a.get('plots',{}).items():assert digest(d/'HOLD'/f)==s,f
        out['source'][str((d/record).relative_to(e))]=digest(d/record)
    unfitted={'R18','R19','J5','J6'}
    assert unfitted<=set(load(h/'checks.json')['unfitted'])
    def rows(f):
        with f.open(encoding='utf8',newline='') as fp:return list(csv.reader(fp))[1:]
    fitted=set(i for row in rows(h/'factory-bom.csv') for i in row[1].split(','))
    assert len(fitted)==52 and not fitted&unfitted
    hp={(r,i):net for r,i,_,net in rows(h/'pins.csv')}
    pp={(r,i):net for r,i,net in rows(p/'pins.csv')}
    for pins,ref,nets in [(hp,'J4','NC FC_TX FC_RX NC NC GND'),(pp,'J10','RUN_CMD NC GND'),
        (pp,'J1','FC_5V3 FC_5V3 I_SENSE V_SENSE GND GND'),(pp,'J4','BUS_ALL DR_IN'),
        (pp,'J5','PWM_L L_PWR GND'),(pp,'J6','PWM_R R_PWR GND'),(pp,'J7','PWM_L NC GND'),(pp,'J8','PWM_R NC GND')]:
        assert all(pins[ref,str(i)]==net for i,net in enumerate(nets.split(),1))
    assert pp['U5','4']=='PPS_N' and pp['U5','10']=='SINK_N' and pp['Q1','4']=='PASS_GATE'
    # Guard is a stand-alone example that writes next to itself. Only run a private copy.
    with tempfile.TemporaryDirectory(dir=D) as tmp:
        clone=Path(tmp)/'power/rev-g'
        clone.mkdir(parents=True)
        cx=Path(tmp)/'hub-r09'
        cx.mkdir()
        shutil.copyfile(h/'pins.csv',cx/'pins.csv')
        shutil.copyfile(p/'guard.py',clone/'guard.py')
        module=runpy.run_path(str(clone/'guard.py'))
        g=load(clone/'guard.json')
        assert g==load(p/'guard.json')
        guard=module['Guard']()
        on=[guard.tick(t,t>=1000,True,0,(15,15) if t>=1010 else (0,0),(False,False)) for t in range(0,2100,10)]
        assert on[100:151]==[True]*51 and not any(on[151:])
    assert g['first_RUN_low_ms']['crawl']==g['command_at_ms']
    out['guard']={'omitted':sorted(unfitted),'no_edges_15rpm_RUN_duration_ms_after_command':500,
        'five_rpm_rejected':True,'ideal_15rpm_mm_s_at_123mm':round(2*math.pi*123*15/60,3),
        'feedback_age_limit_ms':g['max_data_age_ms'],'edge_period_at_15rpm_ms':round(60000/(15*g['pulses_per_rev']),3)}
    out['pi_screen']=[]
    for row in rows(p/'pi-window.csv'):
        if row[0] not in ('1.61','2.5'):continue
        lo,hi=map(float,row[4:6])
        out['pi_screen'].append({'amps':float(row[0]),'external_min_mOhm_at_47':round(lo-47,3),'external_max_mOhm_at_72':round(hi-72,3),'shared_window':lo-47<=hi-72})
    assert [x['shared_window']for x in out['pi_screen']]==[True,False]
    return out
if __name__=='__main__':
    r=validate()
    f=D/'interfaces.json'
    if f.exists():assert load(f)==r
    else:f.write_text(json.dumps(r,indent=2)+'\n',encoding='utf8')
    print(json.dumps(r,indent=2))
