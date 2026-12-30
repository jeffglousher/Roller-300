"""Check E04 installation and rated parts. Keep hypothetical loads out of sizing."""
from pathlib import Path
import csv,math,json,hashlib,os
here=Path(__file__).resolve().parent
os.chdir(here)
def load(p):return json.loads(Path(p).read_bytes())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rows(p):
    with open(p,encoding='utf8') as f:return list(csv.DictReader(f))
def output(name,fields,data):
    with open(name,'w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields)
        w.writerows(data)
def check(item):
    f=here.parents[2]/item['path']
    assert f.stat().st_size==item['bytes'] and sha(f)==item['sha256'],f
assert __debug__
board=load('review.json')
for f,h in board['sha256'].items():assert sha(f)==h,f
fit=load('mount/fit.json')
cap=load('mount/captures.json')
assert cap['model']==fit['model'] and not cap['errors']
for f in [*fit['sources'],fit['model'],fit['mount'],*cap['images'].values()]:check(f)
assert load('mechanical.json')['step_sha256']==sha('Power.step')
assert sha('Power.kicad_pcb')==load('cam.json')['pcb_sha256']==load('mechanical.json')['pcb_sha256']
assert not any(p[-1] for p in fit['native_near_pairs'])
assert min(v[0]for v in fit['screen'].values())>0
assert all(p['min_gap'][0]>0 for p in fit['release_travel'].values())
assert [k for k,p in fit['release_travel'].items() if p['tire_margin']<0]==['J3']
p={r['Reference']:r for r in rows('placement.csv')}
xy={k:[float(r['Center '+a+' mm']) for a in 'XY'] for k,r in p.items() if k.startswith('J')}
edges={'top':['J1','J7','J8','J3'],'left':['J2','J4'],'bottom':['J5','J6']}
assert sum(map(len,edges.values()))==len(xy)==8
assert all(xy[k][1]>=52 for k in edges['top'][:-1]) and xy['J3'][1]>=48
assert all(xy[k][0]<=6 for k in edges['left'])
assert all(xy[k][1]<=4 for k in edges['bottom'])
assert sorted(edges['top'],key=lambda k:xy[k][0])==edges['top']
assert xy['J5'][0]<xy['J6'][0] and xy['J4'][1]<xy['J2'][1]
assert all(float(p[k]['Angle deg CCW'])==90 for k in ['J5','J6','J7','J8'])
assert float(p['J3']['Angle deg CCW'])==180
# Screen component limits. Littelfuse 467 25 C rule and 70 C example.
rated=[1.5,3.5,3.,3.]
r_mohm=[38.5,13.9,17,17]
targets=['J1','J3','J5','J6']
limits=[]
for i,a in enumerate(rated):
    ref='F'+str(i+1)
    assert p[ref]['MPN']==['046701.5NRHF','046703.5NRHF','0467003.NRHF','0467003.NRHF'][i]
    limits.append([ref,targets[i],a,round(.75*a,3),round(.6*a,3),r_mohm[i],2*a])
output('fuses.csv',['Fuse','Output','Nameplate A','25 C screen A','70 C screen A','Nominal cold mOhm','200 percent test A'],limits)

pi_load=load('../../hub-r09/power-budget.json')['total_mA']/1000
assert pi_load==2.1
fc,pi,drive=[board['rail_screen_low_nom_high_V'][k]for k in ('FC_RAW','PI_RAW','DRIVE')]
# Route sketches use the outer end of each rigid connector gauge as the wire exit.
# Curved Pi turns are explicitly sampled. All other vertices are theoretical bends.
boxes=fit['module_boxes']
def wire(j):
    l,h=boxes[j]
    x,y,z=[round((x+y)/2,3)for x,y in zip(l,h)]
    return [x,y,h[2]] if j=='J3' else [l[0],y,z]
def turn(x,y,z,r,s):
    return [[round(x-s*r*math.cos(i*math.pi/24),4),y,round(z+s*r*math.sin(i*math.pi/24),4)] for i in range(1,25)]
# R09 retained cap POWER center (X -40, Y 6) and internal lower restraint.
# PI PWR runs above Pi, below the cover shelf and returns to the front-facing boot.
routes={
'J1':[wire('J1'),[-83,9,189],[-75,9,198.5],[-40,6,198.5],[-25,6,196.25],[-12.3,6,197.25]],
'J3':[wire('J3'),*turn(-54.5,-26,216,8,1),[-46.5,-22,202],[-40,-21.5,197],[-24,-21.5,197],
      [-5,-21.5,201],[23,-21.5,201],
      *[[round(23+7.5*math.sin(i*math.pi/24),4),-21.5,round(193.5+7.5*math.cos(i*math.pi/24),4)]for i in range(1,25)]],
'J7':[wire('J7'),[-85,-2,188],[-85,-2,198],[-74,51,207],[12,51,207],[12,42,206]],
'J8':[wire('J8'),[-94,-13,185],[-94,45,187],[-84,57,194],[-68,57,201],[22,57,201],[22,42,206]]}
assert routes['J3'][-1]==[23,-21.5,186]
assert max(math.dist(a,b)for a,b in zip(routes['J3'][:24],routes['J3'][1:25]))<1.05
# Indicative paths only. Does not establish flexibility, slack management or mating.
sizes={'J1':150,'J3':200,'J7':250,'J8':250}
wire_plan={}
for k,route in routes.items():
    distance=sum(map(math.dist,route,route[1:]))
    margin=123-max(math.hypot(x,z-123)for x,y,z in route)-2
    assert margin>0 and distance<sizes[k]
    wire_plan[k]=dict(polyline_mm=round(distance,1),trial_free_wire_mm=sizes[k],
        radial_margin_mm_with_2mm_bundle_radius=round(margin,1),waypoints_mm=route)

# Distance from sampled wire centrelines to each other and the other seven rigid plug boxes.
# Samples are <=0.25 mm apart. Debit 0.25 mm (or 0.125 for boxes) for unsampled intervals.
import itertools,numpy as np
def points(waypoints):
    data=[]
    for start,stop in itertools.pairwise(waypoints):
        n=math.ceil(math.dist(start,stop)*4)
        data.extend(np.linspace(start,stop,n,endpoint=False))
    return np.asarray(data+[waypoints[-1]])
cloud={k:points(route)for k,route in routes.items()}
def cloudgap(p,q):
    return min(float(np.linalg.norm(p[i:i+80,None,:]-q[None,:,:],axis=2).min()) for i in range(0,len(p),80))
def gap_box(p,b):return float(np.linalg.norm(p-np.clip(p,b[0],b[1]),axis=1).min())
wire_margin={u+' '+v:round(cloudgap(cloud[u],cloud[v])-4-.25,2)for u,v in itertools.combinations(cloud,2)}
solid_margin={k:min((round(gap_box(c,b)-2-.125,2),j) for j,b in boxes.items() if j!=k) for k,c in cloud.items()}
assert min(wire_margin.values())>0 and all(v>0 for v,_ in solid_margin.values()),(wire_margin,solid_margin)
# Positive trace only. No fuse resistance, return, contact or thermal allowance hidden in this figure.
# Read track geometry through KiCad rather than assuming the routing generator was used.
import pcbnew as pcb
b=pcb.LoadBoard('Power.kicad_pcb')
tracks=[t for t in b.GetTracks() if t.GetNetname()=='/PI_OUT']
assert all(t.GetLayer()==pcb.F_Cu and not isinstance(t,pcb.PCB_VIA)for t in tracks)
length=sum(pcb.ToMM(t.GetLength()) for t in tracks)
squares=sum(t.GetLength()/t.GetWidth() for t in tracks)
assert length<6
pi_results=[]
for amps in (pi_load,2.5):
    for copper in (25,35):
        trace=17.24*squares/copper  # mOhm/sq at 20 C from Cu resistivity 1.724e-8 ohm m
        for wire_gauge,mohm_m in [(20,33.31),(22,52.96),(24,84.22)]:
            loop=mohm_m*2*sizes['J3']/1000
            ideal=(trace+loop+r_mohm[1])*amps
            pi_results.append([amps,copper,wire_gauge,round(trace,2),round(loop,2),round(ideal,1),
              round(pi[1]-ideal/1000,4),round(pi[0]-ideal/1000,4),round((pi[0]-5)*1000/amps-ideal/amps,2)])
output('pi-drop.csv',['Load A','Copper um','AWG','F2 to J3 mOhm','Wire loop mOhm','Known drop mV',
  'Nominal V before other losses','Low corner V before other losses','Remaining mOhm above 5V at low corner'],pi_results)
# The published specifications do not close the vehicle load budget. Keep absent
# currents unknown. Never substitute a connector, fuse or converter rating for them.
inv={r['id']:r for r in rows('../../inventory.csv')}
servo=load('../../../parts-sources.json')['servo']
assert inv['M01']['component']==servo['model']=='INJORA INJS035-360'
assert int(inv['M01']['needed'])==2 and inv['E01']['component']=='3S pack'
assert servo['published_rpm']=={'4.8V':49,'6.0V':61}
assert servo['continuous_permissible_torque_Nm'] is None
parts={'J1':'BM06B-GHS-TBT','J2':'XT30UPB-M','J3':'USB1130-15-A','J4':'39-28-1023',
       'J5 J6 J7 J8':'61300311121','L1 L2':'XAL7030-472MEC','L3':'XAL7030-332MEC',
       'Q1':'AO4407A','U1':'INA250A1PWR','U2':'TMUX2821DSGR',
       'U3':'TPS54394PWPR','U4':'TPS56628DDAR'}
for refs,mpn in parts.items():
    for ref in refs.split():
        assert p[ref]['MPN']==mpn,(ref,mpn)
pi_supply=2.5  # Pi product brief. Includes attached loads.
fc_supply=2.5  # DS-009 supply target. Neither figure is a load measurement.
gh_contacts=2
gh_rating=1.0  # A/contact with AWG26
specs=dict(release=False,measured=False,source='ratings.md',pcb=sha('Power.kicad_pcb'),
    wheel=dict(model=servo['model'],count=2,recorded_on_hand=int(inv['M01']['recorded_on_hand']),
               range_V=[4.8,6.0],rated_continuous_A=None,start_A=None,stall_A=None,
               authorized_trip_A=None,authorized_delay_ms=None,shared_U4_rating_A=6,
               header_per_contact_A=3,low_corner_drop_budget_mV=round((drive[0]-4.8)*1000,1),
               high_corner_rise_budget_mV=round((6-drive[2])*1000,1)),
    fc=dict(original_load_max_A=None,pro_load_max_A=None,source_target_A=fc_supply,
            ideal_A_per_GH_contact=fc_supply/gh_contacts,GH_rating_A=gh_rating,
            meets_target=fc_supply<=min(gh_contacts*gh_rating,limits[0][3])),
    pi=dict(source_target_A=pi_supply,assembled_load_max_A=None,
            F2_margin_25C_A=round(limits[1][3]-pi_supply,3),
            F2_margin_example_70C_A=round(limits[1][4]-pi_supply,3),
            path_max_at_low_corner_mOhm=round(1000*(pi[0]-5)/pi_supply,2)),
    pack=dict(model=None,bus_continuous_A=None,bus_peak_A=None,J4_rated_loop_A=None,F0_A=None),
    wheel_devices_only_USD_per_pair={k:round(2*v,2) for k,v in
        [('TPS259814LRPWR',2.10),('W28-XQ1A-3',5.24),('104-PR-3A',22.20)]})
assert not specs['fc']['meets_target'] and specs['pi']['F2_margin_example_70C_A']<0
assert 4.8<drive[0]<drive[-1]<6.0

# Compare short wheel faults at the nominal DRIVE voltage. The proxy is a
# requested load, independent of the actual servo ratings and breaker settings.
wheel=specs['wheel']
def wheel_fault(amps):
    pair=amps*wheel['count']
    return dict(per_servo_A=amps,pair_A=pair,
                pair_requested_W_at_nominal_drive=round(pair*drive[1],2),
                U4_rating_minus_request_A=round(wheel['shared_U4_rating_A']-pair,2),
                header_rating_minus_request_A=round(wheel['header_per_contact_A']-amps,2))

wheel['stall_planning']=dict(
    scope='Fault demand only. No claim of available current, sustained load or trip point.',
    drive_nominal_V=drive[1],
    selected=wheel_fault(3.0),
    comparisons={'goBILDA_2000_0025_0002':wheel_fault(2.5),
                 'DFRobot_SER0067':wheel_fault(3.2),
                 'FEETECH_FT5335M_larger_case':wheel_fault(4.0)})
assert wheel['stall_A'] is None and wheel['authorized_trip_A'] is None
Path('ratings.json').write_bytes((json.dumps(specs,indent=2)+'\n').encode())

# Historical sensitivity cases only, independent of ratings.json.
cases=[]
for a_fc,a_pi,a_servo in [(0.9,2.1,0),(0.9,2.1,1.8),(1,2.5,3)]:
    watts=fc[1]*a_fc+pi[1]*a_pi+drive[1]*2*a_servo
    for bus in [9.,11.1,12.6]:
        cases.append([a_fc,a_pi,a_servo,bus,round(watts,2),round(watts/.85/bus,2),
                      round(2*a_servo*drive[1]/.85/bus,2),round(watts*(1/.85-1),2),
                      'hypothetical only - exclude from sizing'])
output('loads.csv',['FC A','Pi A','A per wheel','BUS_ALL V','Output W','Estimated bus A at 85%','Estimated cutoff A at 85%','Conversion heat W','Use'],cases)
data=dict(release=False,measured=False,pcb=sha('Power.kicad_pcb'),model=fit['model'],edges=edges,
          pi_trace_mm=round(length,3),no_load_high_over_screen_mV=round(1000*(pi[-1]-5.2),1),
          pi_ideal_2A1_mOhm_to_5V10=round(1000*(pi[1]-5.10)/pi_load,2),
          wire_gap_mm=wire_margin,wire_to_module_gap_mm=solid_margin,harness=wire_plan)
Path('planning.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
print([(k,v['polyline_mm'],v['radial_margin_mm_with_2mm_bundle_radius']) for k,v in wire_plan.items()])
print('PI_OUT mm',length,'Corner excess mV',data['no_load_high_over_screen_mV'])
print('PASS: placement, evidence links and analytical screens. HOLD for qualification.')
