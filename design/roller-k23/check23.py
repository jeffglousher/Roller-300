"""Check sources and trial counts. Export editable projects only. Never send to a printer."""
from review23 import *
from collections import Counter
import csv, io
K14=D.parent/'roller-k14'
# The coupon pin from lock is for detached fit. Fit the wheel with a new one.
# At transfer, renew the first pin, and keep repeat's pin as the second bench pin.
first=['fit','lock','inserts','center','holder','wheel','rim-ring','tire','pin']
second=['repeat','inserts','spacer','lid','wheel','rim-ring','tire','chassis','pin','pin']
order={'A':first,'B':second}
pack=D/'Roller-K23-X2D-projects.zip'
def ledger(k,n,checks):
    path=D/(k+'.json')
    t=load(path)
    assert t['status']=='completed' and not t['findings'] and t['runtime']==K['runtime']
    assert t['model']==K['model'] and t['source']==ref(K21/'review/views.json')
    read(t['script'])
    g,=t['groups']
    assert g['source_metrics_preserved']
    for m in g['imports']:
        assert m['file']==t['files'][m['role']]==K['files'][m['role']] and m['payload_sha256']==m['file']['sha256']
    rows=g['native_boolean_ledger']
    assert len(rows)==n==len(g['expect_empty']) and len(set(g['controls']))==checks
    assert [v['id']for v in rows]==list(range(n))
    assert {v['label']:v['empty_native_topology']for v in rows}==g['expect_empty']
    for v in rows:assert v['empty_native_topology']==(not any(v['native_topology_counts'].values()))
    for i in g['controls']:assert not rows[i]['empty_native_topology']
    return dict(report=ref(path),operations=n,controls=checks)

def cad():
    r=load(F/'views.json')
    o=load(F/'reopen.json')
    assert r['model']==o['model']==ref(dest) and o['unchanged'] and o['views_match']
    assert o['reopen']['error_count']==0 and o['reopen']['feature_count']==51 and o['reopen']['named_views']==36
    assert r['runtime']==o['runtime']==K['runtime']
    read(r['script'])
    for photo in o['captures']:read(photo['photo'])
    assert len(o['captures'])==5
    doc=native(r['model'])
    assert doc['body_features']==native(K['model'])['body_features'][:51]
    assert doc['views'][:29]==native(BASE['model'])['views']
    assert doc['views'][29]['visible_body_ids']==one==r['one'] and doc['views'][32]['visible_body_ids']==two==r['two']
    assert len(one)==25 and len(two)==49 and 35 not in one+two
    assert r['poses']=={k:v for k,v in K['poses'].items()if int(k)<=51}
    for k in BASE['files']:read(K['files'][k])
    hist=load(K21/'scan.json')
    assert hist['source_preserved'] and hist['status']=='completed' and hist['model']==r['prior']==K['model']
    assert hist['flags']==[[1,3],[2,4]]
    p={int(k):v for k,v in r['poses'].items()}
    pairs={(v['a'],v['b'])for v in hist['operations']}
    q=candidates(one,p,.501)
    w=candidates(two,p,.501)
    assert not w-pairs and q-pairs=={(17,34),(19,34)}
    # The two additional candidates sit wholly in the native spin/translation envelope.
    flags=load(D/'roll.json')['groups'][0]['expect_empty']
    for label in ['contains wheel','contains tread_contact','travel frame-coupon','match forward','match reverse','opposite frame']:
        assert flags[label]
    assert not flags['overrun cap'] and not flags['overrun race']
    checks=[(K21/'frame.json','frame frame-coupon cap'),(K21/'drop.json','servo frame frame-coupon receiver'),
            (K21/'sample.json','receiver frame-coupon cap'),(K20/'release.json','nut key wheel-center receiver cap'),
            (K14/'dock.json','wheel-center receiver donor liner_contact cushion_contact')]
    for path,keys in checks:
        saved=load(path)
        assert saved['status']=='completed' and not saved.get('unexpected',saved.get('findings',True))
        assert all(saved['files'][key]==K['files'][key]for key in keys.split())
    return dict(assembly=r['model'],one_side=len(q),two_sides=len(w),old_proxy_conflicts=hist['flags'],
                inherited=[ref(path)for path,_ in checks]+[ref(K21/'scan.json')],runtime=r['runtime'])

def audit():
    jobs={}
    old=load(K14/'plates/verified.json')['plates']
    stock=items()|load(K21/'core/build.json')['parts']|load(K20/'trial/build.json')['parts']|PRE['bench_tool']
    for k in dict.fromkeys(first+second):
        if k in ('center','inserts'):
            src=K14/'plates/verified.json'
            r=old['02-TPU-gyroid' if k=='inserts'else'03-6907-spacer-center']
        else:
            d=K20 if k in ('fit','lock','pin')else K21 if k in ('holder','chassis')else D
            src=d/k/'verified.json'
            rec=load(src)
            r=rec['job']
            read(rec['script'])
            if k=='tire':
                assert r['margin_pass'] and not rec['rejected']['margin_pass']
                assert float(r['settings']['brim_width'])==1.5
                for f in rec['rejected']['files']:read(f)
        assert r['geometry']['passed'] and not r['changes']
        b=r['bed_bbox_mm']
        assert min(b[:2])>3 and max(b[2:])<253
        f,=r['filaments']
        assert f['support_g']==f['prime_tower_g']==0
        assert f['material']==('TPU-AMS' if k in ('inserts','tire')else'PETG')
        assert r['settings']['print_sequence']=='by object' and r['settings']['enable_support']=='0'
        project,out,info,pic=r['files']
        for row in r['files']:read(row)
        assert not load(ROOT/info['path'])['sliced_plates'][0]['warning_message']
        with ZipFile(ROOT/out['path'])as z:assert sha(z.read('Metadata/plate_1.gcode'))==r['gcode_sha256']
        for part in r['paths']['order']:
            name=part['name']
            assert part['max_source_error_mm']<.0001 and part['stl']==stock[name]['stl'],name
            read(part['stl'])
            if name in PRE['installed']and name!='frame-coupon':
                assert PRE['installed'][name]['installed']==K['files'][PRE['installed'][name]['role']]
            elif name in ('frame','frame-coupon','wheel','rim-ring','tread','lid'):
                assert stock[name]['step']==K['files']['cap'if name=='lid'else name]
        jobs[k]=dict(report=ref(src),project=project,slice=out,order=[v['name']for v in r['paths']['order']],
                     material=f['material'],grams=r['grams'],seconds=r['seconds'],cost_USD=r['estimated_USD'])
    parts=Counter(['donor-servo-adapter','nut','receiver','inner','lid','cushion','liner','wheel','rim-ring','tread'])
    for stage,required in [('A',parts+Counter(['journal','test-base','test-lid','tool','frame-coupon','wheel-center','key','key'])),
                            ('B',parts+Counter(['frame','key','key','key']))]:
        assert Counter(x for k in order[stage]for x in jobs[k]['order'])==required
    def total(seq):
        return {k:sum(jobs[q][k] for q in seq)for k in ['grams','seconds','cost_USD']}|{m:sum(jobs[q]['grams']for q in seq if jobs[q]['material']==m)for m in ('PETG','TPU-AMS')}
    totals={k:total(v)for k,v in dict(A=first,B=second,both=first+second,after_fit=first[1:],wheel_set=['wheel','rim-ring','tire']).items()}
    return jobs,totals

def sensitivity():
    t=load(D/'moment.json')
    read(t['script'])
    for v in t['parts'].values():read(v['source'])
    # Bare, ideal, prescribed ground speed with a level body, no rolling losses.
    # Compare the equal and opposite axle reaction to gravity at an example angle.
    p=t['parts']
    mass=(120+p['frame']['mass_g']+2*sum(p[k]['mass_g']for k in ['lid','wheel','rim-ring','tire']))/1000
    R=.123
    I=t['wheel_pair_I_kg_m2']
    speed=t['speed_m_s']['5']
    tau={str(dt):(mass*R+I/R)*speed/dt for dt in (.25,1,2)}
    assert abs(tau['1']-2*tau['2'])<1e-9 and abs(speed-5*math.tau*R/60)<1e-9
    return dict(assumed_kg=mass,radius_m=R,pair_inertia_kg_m2=I,linear_ramp_seconds_to_5rpm_pair_Nm=tau,
                servo_Z110_gravity_at_15deg_Nm=next(q['gravity_at_15deg_Nm']for q in t['servo_cases']if q['servo_z_mm']==110),
                limitations='Ideal illustration only. Excludes hardware, hubs, traction losses, chassis motion and control response. No predicted pitch, braking or stopping distance.')

def timecode(t):
    return '%d:%02d:%02d'%(t//3600,t//60%60,t%60)

def bundle(jobs):
    out={}
    sheet=io.StringIO(newline='')
    writer=csv.writer(sheet)
    writer.writerow(['Build','Step','Project','Material','grams','h:mm:ss','Plate order','Use'])
    for stage,seq in order.items():
        for i,k in enumerate(seq,1):
            j=jobs[k]
            name=stage+'-%02d-'%i+Path(j['project']['path']).name
            file=stage+'/'+name
            out[file]=read(j['project'])
            use='After acceptance of A' if stage=='B' else 'Skip only if matching parts already passed'
            if k=='pin':use='Fresh installed pin for '+('right'if stage=='B'and i==10 else'left')
            writer.writerow([stage,i,file,j['material'],round(j['grams'],2),timecode(j['seconds']),' then '.join(j['order']),use])
    out['plates.csv']=sheet.getvalue().encode()
    for name in ['BENCH.md','fixture.svg','results.csv','checks.csv']:
        out[name]=(D/name).read_bytes()
    return out

def run(build):
    jobs,totals=audit()
    info=dict(script=ref(Path(__file__)),review=cad(),jobs=jobs,order=order,totals=totals,
              operations={k:ledger(k,n,c)for k,n,c in [('roll',43,18),('rim',53,11),('bench',53,25)]},
              moment=ref(D/'moment.json'),sensitivity=sensitivity(),
              hardware=dict(one=dict(servo_with_own_screw=1,bearing_6907_2RS=2,M4x20=10,M4_plain_nut=10,M4_flat=6),
                            both=dict(servo_with_own_screw=2,bearing_6907_2RS=4,M4x20=20,M4_plain_nut=20,M4_flat=12),
                            fixture='2 or 4 extra M4x12 sets including nut and washer. Remove before any floor test.'),
              review_sources=[ref(F/k)for k in ('views.json','reopen.json')],
              state='Offline checks only. Hardware, signal, power feed, fixture and motion unqualified.')
    data=bundle(jobs)
    if build:
        assert not pack.exists() and not (D/'register.json').exists()
        with ZipFile(pack,'x',ZIP_DEFLATED)as z:
            for name,v in sorted(data.items()):z.writestr(name,v)
    with ZipFile(pack)as z:
        assert z.testzip()is None and sorted(z.namelist())==sorted(data)
        assert all(z.read(n)==v for n,v in data.items())
    info['projects']=ref(pack)
    if build:save(D/'register.json',info)
    assert info==load(D/'register.json')
    print('K23 validated. Total planned jobs',len(first)+len(second),'unique',len(jobs))
    for k,v in totals.items():print(k,round(v['grams'],2),timecode(v['seconds']),round(v['cost_USD'],2))

if __name__=='__main__':
    assert __debug__ and sys.argv[1:]in ([],['--record'])
    run(bool(sys.argv[1:]))
