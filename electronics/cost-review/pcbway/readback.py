"""KiCad 10, read-only. Pass the external controllers' prototype directory.
Only compact purchasing counts, hashes and quantities are copied to Roller.
"""
import csv, hashlib, json, re, sys
from pathlib import Path
from collections import Counter
import pcbnew as pcb

assert __debug__
here=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def rows(f):
    with f.open(encoding='utf-8-sig',newline='') as src:return list(csv.DictReader(src))
def save(f,table):
    with (here/f).open('w',encoding='utf8',newline='') as dest:
        w=csv.DictWriter(dest,fieldnames=table[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(table)

reports={}
parts={}
for rev in ['R9-P3','R9-P4']:
    d=root/rev
    evidence=json.loads((d/'checks/verification.json').read_bytes())
    summary={row['MPN']:row for row in rows(d/'parts.csv') if row['Category']=='PCBA'}
    for name in ['CyberBrick','Spider']:
        src=d/'hardware'/name
        f=src/(name+'.kicad_pcb')
        bom=src/'assembly-bom.csv'
        check=sha(f)
        matched=evidence[name]['pcb_sha256']==check
        if rev=='R9-P3':assert matched
        if not matched:print('In-progress comparison only, checks not matched:',rev,name)
        board=pcb.LoadBoard(str(f))
        fps={fp.GetReference():fp for fp in board.GetFootprints()}
        q=Counter()
        faces=Counter()
        th={}
        seen=set()
        for line in rows(bom):
            refs=[s.strip() for s in line['References'].split(',')]
            assert len(refs)==int(line['Qty per PCB'])
            for r in refs:
                assert r not in seen
                seen.add(r)
                fp=fps[r]
                assert not fp.IsDNP() and fp.GetFieldText('MPN')==line['MPN']
                q[line['MPN']]+=1
                faces[fp.GetLayerName()]+=1
                joints=sum(p.GetAttribute()==pcb.PAD_ATTRIB_PTH for p in fp.Pads())
                if joints:th[r]=joints
        extra=set(fps)-seen
        assert all(re.fullmatch('TP[0-9]+',r) or (r=='R10' and name=='CyberBrick' and fps[r].IsDNP()) for r in extra),extra
        assert sum(q.values())==evidence[name]['fitted']
        assert dict(q)=={p:int(row[name]) for p,row in summary.items() if int(row[name])}
        assert sha(f)==check
        b=board.GetBoardEdgesBoundingBox()
        report=dict(pcb=check,manifest_pcb=evidence[name]['pcb_sha256'],manifest_match=matched,bom=sha(bom),qty=sum(q.values()),types=len(q),
                    pth_by_ref=th,faces=dict(faces),layers=board.GetCopperLayerCount(),
                    thickness_mm=pcb.ToMM(board.GetDesignSettings().GetBoardThickness()),
                    outline_including_stroke_mm=[pcb.ToMM(b.GetWidth()),pcb.ToMM(b.GetHeight())])
        if rev=='R9-P4':
            prior=reports['R9-P3'][name]
            assert all(prior[x]==report[x] for x in ['bom','qty','types','pth_by_ref','faces','layers','thickness_mm'])
            parts[name]=q
        reports.setdefault(rev,{})[name]=report
        print(rev,name,report['qty'],report['types'],th,report['faces'])
assert len(parts['CyberBrick'].keys()&parts['Spider'].keys())==39
save('controller-counts.csv',[dict(mpn=m,manufacturer=row['Manufacturer'],cyber=parts['CyberBrick'][m],
                             spider=parts['Spider'][m]) for m,row in summary.items()])
(here/'controller-check.json').write_text(json.dumps(reports,indent=2)+'\n',encoding='utf8')
