"""Reconcile output from both skill packages with the native KiCad audit."""
import csv,json,hashlib,os,collections,datetime,re
from pathlib import Path
assert __debug__
os.chdir(Path(__file__).resolve().parent)
def read(p):return json.loads(Path(p).read_bytes())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(f,data):Path(f).write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
def table(f,cols,rows):
    with open(f,'w',encoding='utf8',newline='') as out:
        w=csv.writer(out,lineterminator='\n');w.writerow(cols);w.writerows(rows)
review={}
for line in Path('evidence.txt').read_text(encoding='utf8').splitlines():
    refs,title,url,basis=line.split('|')
    for ref in refs.split():review[ref]=(title,url,basis)
for d in ['review_outputs','datasheet_cache']:Path(d).mkdir(exist_ok=True)
results={}
for rev in ['rev-f','rev-g']:
    d=Path('work')/rev
    root=Path('..')/rev
    v=read(root/'audit.json')
    for p,h in v['source'].items():assert sha(root/p)==h,p
    brief=read(d/'build_review_context.json')
    schema=read(d/'schematic.json')
    pcb=read(d/'pcb.json')
    light=read(d/'extract_kicad_sch.json')
    assert len(light['components'])==brief['component_count']==v['population']+3
    assert schema['statistics']['total_components']==v['population']+2
    assert 'ERC messages: 0' in (d/'erc.rpt').read_text()
    for needle in ('Found 0 DRC violations','Found 0 unconnected pads','Found 0 Footprint errors'):
        assert needle in (d/'drc.rpt').read_text()
    assert (root/'Power.kicad_sch').read_text(encoding='utf8').count('(symbol(lib_id ')==brief['component_count']
    basic={(a['reference'],b['pin_number']):b for a in light['components'] for b in a['pins']}
    pads={(a['reference'],k):t.get('net','').lstrip('/') for a in pcb['footprints'] for k,t in a.get('pad_nets',{}).items()}
    pins={(p['component'],p['pin_number']):n for n,x in schema['nets'].items() for p in x['pins']}
    canonical={(r,p):s for r,p,s in list(csv.reader((root/'pins.csv').open()))[1:]}
    rows=[]
    for key,net in canonical.items():
        a=pads[key]
        assert ('NC' if a.startswith('unconnected-') else a)==net,key
        b=basic[key]; n=pins[key]
        group=lambda data,value:{k for k,x in data.items() if x==value and k in canonical}
        if net=='NC':assert len(group(pins,n))==1
        elif net.startswith('Net-'):assert group(canonical,net)==group(pins,n)
        else:assert n==b['net']==net,(key,n,b['net'],net)
        rows.append([*key,b['pin_name'],net,n,b['net'],a])
    table(rev+'-nets.csv',['Ref','Pin','Symbol label','Native','KiCad analyzer','Schematic review','Board'],rows)
    stats={}
    findings=[]
    for name in ['schematic','pcb','cross_analysis','analyze_emc','analyze_thermal']:
        data=read(d/(name+'.json'))
        stats[name]=dict(trust=data['trust_summary']['by_confidence'],counts=dict(collections.Counter(x['severity'] for x in data['findings'])))
        for x in data['findings']:
            findings.append([name,x.get('rule_id'),x.get('severity'),x.get('confidence'),x.get('summary') or x.get('description') or x.get('detector')])
    table(rev+'-findings.csv',['Analysis','Rule','Level','Confidence','Finding'],findings)
    results[rev]=dict(sha256={p:sha(root/p) for p in ['Power.kicad_pcb','Power.kicad_sch','bom.csv','pins.csv']},
        checks=stats,pins=len(rows),board_footprints=len(pcb['footprints']),thermal=read(d/'analyze_thermal.json')['summary'],
        extraction_notes=light['extraction_notes'],parser_count=brief['component_count'])
save('results.json',results)
table('checklists.csv',['Checklist','Item','Requirement'],[[Path(c['path']).name,i,t] for c in brief['checklists'] if c['applies'] for i,t in enumerate(c['items'],1)])
unreviewed='Direct part-specific qualification remains open. Check rating, temperature, orientation and assembly process.'
lines=[]
for it in light['components']:
    r=it['reference']
    if r.startswith('#'):continue
    title,url,basis=review.get(r,('Manual qualification','',''))
    mpn=it['part_number']
    status='targeted review' if r in review else 'consistency only'
    if r in ('J1','F1'):basis='0.75 A FC envelope. Measure cold and hot loss, contact sharing, fuse behavior and connector temperature.'
    if r=='J3':basis='Dedicated 2.5 A stress path. Check plug heating, loop resistance, external transient immunity and seating.'
    if r=='J9':basis='Host pull-ups required at 3.3 V. Confirm actual board straps, host isolation, bus speed and cold programming.'
    if r in ('Q1','R18','C33','R19'):basis='High-side turn-off and reverse-path risk. Verify actual isolation, gate voltage and safe operating area.'
    if r=='Q2':basis='PPS signal drives the base via R24 pull-up. Measure boot and fault levels before arming.'
    if r in ('R16','R17'):basis='Review pulse energy and continuous misconfiguration at 196 mW from 14 V across 1 kΩ.'
    if r in ('R31','C50','C51','R30'):basis='Review in context of U6, U9 and U13. See the revision comparison and linear model.'
    if r.startswith('C') and not basis:basis='Confirm bias-dependent capacitance, X7R or C0G selection and voltage on each supply.'
    nets=[x for x in rows if x[0]==r]
    lines.append([r,mpn,it['footprint'],len(nets),status,title,url,basis or unreviewed])
    if r in review or r.startswith(('J','F','Q')) or r in ('R16','R17','R31','C50','C51','C33','R18','R19'):
        evidence=f'[{title}]({url})' if url else title
        pins=''.join(f'| {p} | {nm} | {net} |\n' for _,p,nm,net,*_ in nets)
        body=f'# {r} · {mpn}\n\n**{status.capitalize()} · manual qualification open.** {basis or unreviewed}\n\n{evidence}. High confidence in the native pad map. Electrical margins are conditional until tested.\n\n| Pin | Symbol | Net |\n|---|---|---|\n'+pins
        (Path('review_outputs')/(r+'.md')).write_text(body,encoding='utf8')
        if url:
            path=Path('datasheet_cache')/(mpn+'.summary.md')
            if not path.exists():path.write_text(f'# {mpn}\n\n{evidence}. Targeted evidence only. Check package drawing and application limits before release.\n\n{basis}\n\nDesign pin labels for comparison, using {r}.\n\n| Pin | Function | Design connection |\n|---|---|---|\n'+pins,encoding='utf8')
table('instances.csv',['Ref','Part','Footprint','Pins','Status','Basis','Source','Attention'],lines)
print([(r,x['pins'],x['board_footprints'],[i['counts'] for i in x['checks'].values()]) for r,x in results.items()])
