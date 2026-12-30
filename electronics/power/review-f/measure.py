"""Geometry readback and falsification tests independent of the analytical worksheets."""
import json, os, csv, sys, math, re, runpy
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
assert __debug__
def load(name):
    return json.loads(Path(name).read_bytes())
def model(k):
    board=load('work/rev-'+k+'/pcb.json')
    nets={x['net'].strip('/'):x for x in board['net_lengths']}
    values={x['reference']:x['value'] for x in board['footprints']}
    guard=(Path('../rev-'+k)/'guard.py').read_text(encoding='utf8')
    ns={'__file__':str(Path('../rev-'+k)/'guard.py')}
    # Import just the model, leaving its previous test report untouched.
    exec(compile(guard.split('def trial(')[0],ns['__file__'],'exec'),ns)
    outcomes=[]
    for side in (0,1):
        g=ns['Guard']()
        for t in range(0,31211,10):
            cmd=[0,0]
            if t>=1010 and (t-1010)%60<40:cmd[side]=15
            run=g.tick(t,t>=1000,True,0,tuple(cmd),(False,False))
            if t==1000:assert run
            if t>=1010 and not run:break
        outcomes.append(None if run else t-1010)
    assert outcomes==([None,None] if k=='f' else [740,740])
    # High-side disconnect worst-case delay is unknown. Compare protection levels only.
    assert [values[x] for x in ('C17','C18','C19','C42','C43','C46','C47')]==['10u','10u','100n','47u','47u','1u','1u']
    assert all(nets['CC'+j]['via_count']==2 for j in '12')
    pi=list(csv.DictReader(open('../rev-'+k+'/pi-window.csv')))[-1]
    comp=any(set([x['Native'] for x in list(csv.DictReader(open('rev-'+k+'-nets.csv'))) if x['Ref']==cap])=={'COMP','PI_RAW'} for cap in values if cap.startswith('C'))
    assert comp==(k=='g')
    v=load('../rev-'+k+'/screen.json')['drive_V']
    assert values['R30']=='2K2'
    brief=dict(cc_paths_mm=[nets['CC'+j]['total_length_mm'] for j in '12'],cc_vias_each=2,
      min_24V_ESD_breakdown_minus_U3_absmax_V=25.4-20,J4_reclose_A_50us=20.1e-6*14/50e-6,
      energy_each_uJ=.5*(6**2-v**2),max_charge_time_at_10mA_us=(6-v)/.01,
      pulsed_stop_ms=outcomes,external_loop_mOhm=[float(pi['min_total_mOhm'])-47,float(pi['max_total_mOhm'])-72],
      CCOMP_min_nF=3*75e-6*94e3,CCOMP_fitted_nF=33 if comp else 0,edge_vias=nets['EDGE']['via_count'],
      edge_mm=nets['EDGE']['total_length_mm'],loads_on_edge=[x['Ref'] for x in csv.DictReader(open('rev-'+k+'-nets.csv')) if x['Native']=='EDGE'])
    return brief
cases={k:model(k) for k in 'fg'}
Path('measurements.json').write_text(json.dumps(cases,indent=2)+'\n',encoding='utf8')
print(cases['g'])
