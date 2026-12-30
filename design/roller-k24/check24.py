"""Verify the complete two-drive coupon trial and produce the editable project bundle."""
from review24 import *
import check20, check23, csv, io, re
from collections import Counter
from check23 import timecode
K14=D.parent/'roller-k14'
PACKAGE=D/'Roller-K24-X2D-projects.zip'
NAMES={'fit':'01-Fit-and-first-adapter','chassis':'02-One-full-frame','lock':'03-First-hub-and-fork',
       'repeat':'04-Second-hub-and-adapter','side':'05-Side-PRINT-TWICE','flex':'06-TPU-both-drives'}
ORDER=['fit','chassis','lock','repeat','side','side','flex']
INSTALLED={'frame':[31],'lid':[32,33],'wheel-center':[35,52],'key':[48,49],'nut':[50,51],
           'donor-servo-adapter':[3,4],'receiver':[5,6],'cushion':[7,8],'liner':[9,10],'inner':[11,12]}
EXTRAS=Counter(journal=1,tool=1,key=2,**{'test-base':1,'test-lid':1})
HAND={k:PRE['hardware'][k]|{'quantity':2*v['quantity']}for k,v in PRE['hardware'].items()}
SPEC=check20.SPEC|{
    'outboard':['ee554b710870e67e33d1ca665f73eca7e5b4519e77e4265f1e0b103f631c06f1'],
    'dock':['27ddd06e569bc8a23dd0a1bf2eaa29c29dec1d33e71ddee96d0608b67a8eaf2b','d3e3b6f3e3da06fb65b360d6dd13ec9e6cf905820ae97cc6d7e302f1cf29e140'],
    'roll':['fd9e71e170754a0fb00f48f350f1e3776085b7bbf97c139839bb814b0f17a68f'],
    'bench':['189ab98ea4591e781a13f71d5de62c97b5ed1154daef45af300931b7f5bd7e81']}
REPLAY=dict(outboard='outboard',entry='unit',closure='travel',fasteners='access',locks='release',seat='seat')
STOCK=items()|PRE['samples']|PRE['bench_tool']|{'frame':load(K21/'core/build.json')['parts']['frame']}
FILES=K['files']|{k:v['step']for k,v in PRE['samples'].items()}|{'tool':PRE['bench_tool']['tool']['free_step']}

def assembly():
    v=load(F/'views.json')
    opened=load(F/'reopen.json')
    assert v['model']==opened['model']==ref(dest) and opened['views_match'] and opened['unchanged']
    assert v['runtime']==opened['runtime']==K['runtime']==runtime_receipt()
    assert v['active']==active and v['source']==ref(source)
    read(v['script'])
    state=opened['reopen']
    assert state['error_count']==0 and state['feature_count']==52 and state['named_views']==40
    assert [c['view'] for c in opened['captures']]==v['views'][36:]
    for item in opened['captures']:read(item['photo'])
    doc=native(v['model'])
    model_check(doc,native(old['model']))
    assert sorted(set(range(1,53))-set(doc['visibility']['hidden_body_ids']))==active
    assert {i:v['poses'][i]for i in old['poses']}==old['poses']
    refs={1:'servo',2:'opposite',3:'donor',5:'receiver',7:'cushion_contact',9:'liner_contact',11:'inner',13:'bearing1',
          15:'bearing2',31:'frame',32:'cap',35:'wheel-center',36:'strap',40:'saddle',48:'key',50:'nut'}
    for i in active:
        b=doc['body_features'][i-1]
        if i in refs:
            assert b['body_id']==i and base64.b64decode(b['data_base64'])==read(FILES[refs[i]])
        else:
            assert b['type']=='move_copy' and b['copy'] and b['result_body_ids']==[i] and set(b['body_ids'])<=set(active)
    assert sorted([i for ids in INSTALLED.values() for i in ids]+[1,2,13,14,15,16]+list(range(36,48)))==active
    p={int(i):s for i,s in v['poses'].items()if int(i)in active}
    t=load(D/'scan.json')
    assert t['source_preserved'] and t['status']=='completed' and t['model']==v['model'] and t['runtime']==v['runtime']
    assert t['active']==active and t['views']==ref(F/'views.json')
    for k in ['script','helper']:read(t[k])
    pairs=candidates(active,p,.501)
    expected=sorted(pairs|{(i,i)for i in p})
    assert t['padding_mm']==.501 and t['all_pairs']==math.comb(len(p),2)==666
    assert t['candidates']==len(pairs)==98 and t['controls']==len(p)==37
    assert t['flags']==[[1,3],[2,4]]
    for index,(x,pair)in enumerate(zip(t['rows'],expected,strict=True)):
        assert tuple(x['pair'])==pair and x['block']==index//48
        clear=pair[0]!=pair[1] and list(pair)not in t['flags']
        check20.topology(x,100+index%48,clear,x['metrics'])
        if pair[0]==pair[1]:
            for k in ('bbox_min','bbox_max'):assert math.dist(x['metrics'][k],p[pair[0]][k])<.01
    extent=max(s['bbox_max'][1]for s in p.values())-min(s['bbox_min'][1]for s in p.values())
    assert t['width_mm']==round(extent,4)==295.8
    return dict(model=v['model'],views=ref(F/'views.json'),desktop=ref(F/'reopen.json'),scan=ref(D/'scan.json'),
                nominal_width_mm=t['width_mm'],total_headroom_mm=round(300-extent,4),proxy_intersections=t['flags'],
                unmeasured='Servo teeth and center screw, packing, bearing play, print error, endplay and dynamic runout')

def ledger(path,key):
    t=load(path)
    assert t['runtime']==K['runtime'] and t['status']=='completed' and 'error'not in t
    assert t.get('findings',t.get('unexpected'))==[]
    if path.parent==D:
        assert t['model']==ref(dest) and t['source']==ref(D/'service24.py')
        for v in [t['method'],*t['helpers']]:read(v)
    else:read(t['script']if 'script'in t else t['source'])
    operations=controls=0
    for g,digest in zip(t['groups'],SPEC[key],strict=True):
        assert g['source_metrics_preserved']
        for obj in g['imports']:
            name=obj['role']
            assert obj['file']==t['files'][name]==FILES[name] and obj['payload_sha256']==obj['file']['sha256']
            read(obj['file'])
        rows=g['native_boolean_ledger']
        plan=[(x['label'],x['operation'],g['expect_empty'][x['label']]) for x in rows]
        assert sha(json.dumps(plan).encode())==digest
        assert len(rows)==len(g['expect_empty'])==len({x['label']for x in rows})
        assert len(set(g['controls']))==len(g['controls']) and set(g['controls'])<=set(range(len(rows)))
        for i,row in enumerate(rows):
            assert row['id']==i and row['scratch_body_id']not in (row['source_body_id'],row['tool_body_id'])
            if i in g['controls']:assert not plan[i][-1]
            if key in REPLAY.values():
                assert (i not in g['controls'])==(plan[i][-1]or (key=='unit' and row['label']in ('parking 0.61','parking right 0.61')))
            check20.topology(row,row['scratch_body_id'],plan[i][-1],row['result_metrics'])
        operations+=len(rows)
        controls+=len(g['controls'])
    return dict(report=ref(path),operations=operations,controls=controls)

def evidence():
    hist={k:ledger(folder/(k+'.json'),k)for folder,k in
          [(K21,'sample'),(K21,'drop'),(K14,'dock'),(K23,'roll'),(K23,'bench')]}
    pitch=load(K20/'release.json')['pitch']
    assert pitch['pitch']==3.2 and pitch['clocking_bound_mm']>.19 and pitch['lower_radial_bound_mm']>.19
    assert pitch['files']=={k:STOCK[k]['stl']for k in ('nut','receiver')}
    return dict(previous=hist,pitch_only=ref(K20/'release.json'))

def plate(k,r,path):
    for v in r['files']:read(v)
    assert r['geometry']['passed'] and not r['changes']
    assert not load(ROOT/r['files'][2]['path'])['sliced_plates'][0]['warning_message']
    fr,=r['filaments']
    assert fr['support_g']==fr['prime_tower_g']==0
    assert fr['material']==('TPU-AMS' if k=='flex' else 'PETG')
    s=r['settings']
    assert s['enable_support']==s['enable_prime_tower']=='0' and s['print_sequence']=='by object'
    assert s['printer_settings_id']=='Bambu Lab X2D 0.4 nozzle' and s['layer_height']=='0.2'
    assert s['curr_bed_type']=='Textured PEI Plate' and s['sparse_infill_pattern']=='gyroid'
    assert (s['wall_loops'],s['sparse_infill_density'])==(('2','35%')if k=='flex'else('4','15%'))
    b=r['bed_bbox_mm']
    assert min(b[:2])>3 and max(b[2:])<253
    with ZipFile(ROOT/r['files'][0]['path'])as z:
        editable=json.loads(z.read(audit11.CONF))
        assert all(editable[key]==value for key,value in s.items()) and z.testzip()is None
    with ZipFile(ROOT/r['files'][1]['path'])as z:
        assert z.testzip()is None and sha(z.read('Metadata/plate_1.gcode'))==r['gcode_sha256']
    order=[]
    for o in r['paths']['order']:
        part=o['name'].split('-')[0]if k=='flex'else o['name']
        assert o['stl']==STOCK[part]['stl'] and o['max_source_error_mm']<.0001
        if part=='key':assert len(o['split']['leg_paths'])==o['layers']==16 and all(t['half_gap']>1.5 and t['upper']==t['lower']==1 for t in o['split']['leg_paths'])
        if k=='flex':
            assert o['gyroid_pct']==(35 if part=='cushion'else 45)
            assert o['features']['Sparse infill']>0
        read(o['stl'])
        order.append(part)
    return dict(report=ref(path),project=r['files'][0],slice=r['files'][1],order=order,material=fr['material'],
        grams=r['grams'],seconds=r['seconds'],cost_USD=r['estimated_USD'],plate=NAMES[k]+'.3mf',copies=ORDER.count(k))

def inventory(jobs):
    actual=Counter(p for key in ORDER for p in jobs[key]['order'])
    installed=Counter({k:len(v)for k,v in INSTALLED.items()})
    assert actual==installed+EXTRAS and sum(installed.values())==19 and sum(actual.values())==25
    assert jobs['side']['order']==['key','inner','wheel-center','lid']
    assert jobs['flex']['order']==['cushion','liner']*2 and jobs['chassis']['order']==['frame']
    assert jobs['fit']['order'].count('donor-servo-adapter')==jobs['repeat']['order'].count('donor-servo-adapter')==1
    assert [HAND[k]['quantity']for k in ('servo','bearing','screw','nut','washer')]==[2,4,12,12,12]
    return dict(installed={k:dict(count=n,ids=INSTALLED[k],stl=STOCK[k]['stl'],
                installed=FILES['frame'] if k=='frame' else FILES['cap'] if k=='lid' else STOCK[k]['installed'])for k,n in installed.items()},
                aids=dict(EXTRAS),hardware=HAND,shims=PRE['shop_supplies'],stack_mm=PRE['stack_mm'],
                optional_stand='Four extra M4 x 12 sets with flat washers and plain nuts. External rigid 3 mm plate.')

def plates():
    older,_=check23.audit()
    jobs={}
    for k in NAMES:
        path=D/k/'verified.json' if k in ('flex','side')else ROOT/older[k]['report']['path']
        report=load(path)
        for v in [report['script'],*report.get('helpers',[]),report['parent']]:read(v)
        jobs[k]=plate(k,report['job'],path)
    inv=inventory(jobs)
    assert all(v['installed']==FILES['frame'if k=='frame'else 'cap'if k=='lid'else STOCK[k]['role']] for k,v in inv['installed'].items())
    proof=load(D/'bridges.json')
    read(proof['script'])
    for k,v in proof['jobs'].items():assert v['input']==jobs[k]['report']
    all_jobs=older|jobs
    def total(seq):
        vals={f:sum(all_jobs[k][f]for k in seq)for f in ['grams','seconds','cost_USD']}
        return vals|{m:sum(all_jobs[k]['grams']for k in seq if all_jobs[k]['material']==m)for m in ['PETG','TPU-AMS']}|dict(jobs=len(seq),time=timecode(vals['seconds']))
    comparison=ORDER[:4]+['spacer','pin','lid','wheel','rim-ring','tire']*2+['flex']
    seqs=dict(full_queue=ORDER,after_fit=ORDER[1:],direct_to_wheels=comparison,
              separate_jobs=ORDER[:4]+['lid','center','pin','inserts']*2,upgrade=['wheel','rim-ring','tire','pin']*2)
    seqs['transfer']=['chassis','repeat','side','inserts','pin']
    totals={k:total(seq)for k,seq in seqs.items()}
    assert [t['time']for t in totals.values()]==['18:26:14','16:43:47','34:01:28','18:52:54','16:22:24','11:28:26']
    assert older==load(K23/'register.json')['jobs']
    assert set(proof['jobs'])==set(jobs)-{'flex'}
    loc=load(D/'locations.json')
    for key in ('source','reader'):read(loc[key])
    for part,k,n in [('frame','chassis',44),('lid','side',36)]:
        rec=loc['parts'][part]
        assert rec['slice']==jobs[k]['slice'] and rec['perimeters']==n
    assert len(loc['parts']['lid']['clamp_paths'])==6 and loc['parts']['lid']['roof_crossings']==173
    transfer=Counter(p for k in seqs['transfer']for p in all_jobs[k]['order'])
    accepted=Counter({k:1 for k in INSTALLED if k not in ('frame','key')})
    assert transfer+accepted==Counter({k:len(v)for k,v in INSTALLED.items()})+Counter(key=1)
    return dict(plates=jobs,inventory=inv,totals=totals,queues=seqs,comparison_sources=ref(K23/'register.json'),
        bridges=ref(D/'bridges.json'),locator_paths=ref(D/'locations.json'))

def csv_bytes(rows):
    b=io.StringIO()
    csv.writer(b,lineterminator='\n').writerows(rows)
    return b.getvalue().encode('utf-8')

def checks():
    rows=[['Stage','Record in mm unless stated','Acceptance or action','Left','Right','Disposition and notes']]
    for line in [
        ('01','Actual adapter, spline, factory screw','Fully engaged by hand without splitting, slip or bottoming'),
        ('01','Journal at seam and ends, bearings A and B','Both slide individually without rocking or shaving'),
        ('01','Sample pad, socket, fastener set','Seated dry, nut removable, driver reaches and screw clamps'),
        ('02','Cold flatness, bow and twist at both stations','No rocking or visible lifted edges, both lids locate dry'),
        ('03-05','Spacer, bearing widths, seals','10 + 21 + 10 nominal, seals free'),
        ('03-05','Bearing center spacing','31 nominal'),
        ('03-05','Practice pin, fork and thread','Three ports align at seat, catches recover, releases by hand'),
        ('06','Small input and larger output insert','No fold, axial growth or slip, two joints per side'),
        ('Fit','New pin and nut','Both catches emerge, nut and center marked'),
        ('Fit','Pocket minus measured stack','No preload or rattle, at most 0.30 total'),
        ('Fit','Bearing internal play and seal drag','Record separately, no rub'),
        ('Fit','Actual case side and wall shims','Measure before tightening, lead free, no lid lift'),
        ('Fit','Axis error at each end','At most 0.10 each'),
        ('Fit','Running gap through endplay','At least 0.15 to parking face, no top rub'),
        ('Fit','All six screw and nut positions per side','Accessible, clamp, no witness shift or crushed land'),
        ('Both','First side after fitting second','No new twist, binding, play, shift or interference'),
        ('Both','Outward excursion and runout','Measure each end with stack moved outward'),
        ('Both','Max outside width across both sides','At most 300 mm including measurement uncertainty'),
        ('Service','Release and lift with opposite side in place','Pin clear, nut off, liner retrieved, no trapped cable'),
        ('Repeat','Ten gentle hand cycles on free stack','No whitening, damage, migration or increased play'),
        ('Repeat','After 24 hours','Check endplay, gaps, witness marks, creep and removal again')
    ]:rows.append([*line,'','',''])
    return csv_bytes(rows)

def bundle(jobs):
    out={}
    rows=[['Run','Project','Material','Grams','Time','Filament USD','Object order','Use']]
    for i,k in enumerate(ORDER,1):
        j=jobs[k]
        out[j['plate']]=read(j['project'])
        rows.append([i,j['plate'],j['material'],round(j['grams'],3),timecode(j['seconds']),round(j['cost_USD'],3),
                     ' then '.join(j['order']),['First fit unless accepted','One full frame','First hub plus fork','Second hub plus adapter',
                     'Left lid and fresh pin','Right lid and fresh pin','All four inserts'][i-1]])
    out['plates.csv']=csv_bytes(rows)
    out['checks.csv']=checks()
    out['PRINT.md']=(D/'PRINT.md').read_bytes()
    out['fixture.svg']=(K23/'fixture.svg').read_bytes()
    assert len(out)==10 and sum(p.endswith('.3mf')for p in out)==6 and not any('gcode' in p for p in out)
    return out

def validate_bundle(z,data):
    assert z.testzip()is None and sorted(z.namelist())==sorted(data)
    for name,v in data.items():assert z.read(name)==v,name

def run(record):
    assert __debug__
    info=plates()
    info.update(review=assembly(),inherited=evidence(),runtime=K['runtime'],script=ref(Path(__file__)),
                reports={n:ledger(D/(n+'.json'),key)for n,key in REPLAY.items()},
                usage='Disconnected mechanical fit. Real spline and center screw pending. No physical or powered acceptance.')
    assert sum(v['operations']for v in info['reports'].values())==292
    assert sum(v['controls']for v in info['reports'].values())==110
    data=bundle(info['plates'])
    if record:
        assert not PACKAGE.exists() and not (D/'register.json').exists()
        for n in ['checks.csv','plates.csv']:
            with (D/n).open('xb')as stream:stream.write(data[n])
        with ZipFile(PACKAGE,'x',ZIP_DEFLATED)as z:
            for n,v in sorted(data.items()):z.writestr(n,v)
    with ZipFile(PACKAGE)as z:validate_bundle(z,data)
    for n in ['checks.csv','plates.csv']:assert (D/n).read_bytes()==data[n]
    info.update(package=ref(PACKAGE),files=[ref(D/n)for n in ('checks.csv','plates.csv','PRINT.md','review.html')],
                fixture=ref(K23/'fixture.svg'))
    if record:save(D/'register.json',info)
    assert load(D/'register.json')==info
    print('Verified active stack, 292 service checks, 666 screened pairs, six projects and seven runs')
    for k,t in info['totals'].items():print(k,t['jobs'],round(t['grams'],2),t['time'],round(t['cost_USD'],2))

if __name__=='__main__':
    assert sys.argv[1:]in ([],['--record'])
    run(bool(sys.argv[1:]))
