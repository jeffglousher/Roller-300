"""Read-only KiCad 10 check. Run using KiCad's bundled Python, no GUI or board writes."""
from pathlib import Path
import csv, hashlib, json
import pcbnew as pcb

here=Path(__file__).resolve().parent
assert __debug__

def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def check(label,directory,base,manifest):
    root=here.parent/directory
    metadata=json.loads((root/manifest).read_bytes())
    files=[base+'.kicad_pcb',base+'.kicad_sch','bom.csv']
    assert not metadata['release']
    for name in files:
        assert digest(root/name)==metadata['source'][name],name
    board=pcb.LoadBoard(str(root/files[0]))
    fps={f.GetReference():f for f in board.GetFootprints()}
    bom={}
    with (root/'bom.csv').open(encoding='utf-8-sig') as handle:
        for row in csv.DictReader(handle):
            mpn=row.get('MPN') or row['Manufacturer part number']
            refs=(row.get('Designators') or row['Designator']).split()
            assert len(refs)==int(row['Qty'])
            for ref in refs:
                assert ref not in bom
                bom[ref]=mpn
    assert len(bom)==(metadata.get('population') or metadata['populated'])
    assert len(fps)==len(board.GetFootprints())
    extras=set(fps)-set(bom)
    if label=='R09':
        assert extras==set(metadata['unfitted'])|{'H1','H2'}
    else:
        assert extras=={'H1','H2','H3','H4','FID1','FID2','FID3','TP1','TP2'}
    tht={}
    pads={}
    for ref,mpn in bom.items():
        f=fps[ref]
        assert f.GetLayer()==pcb.F_Cu and not f.IsFlipped() and not f.IsDNP(),ref
        if label=='G':
            assert f.GetFieldText('MPN')==mpn,ref
        count=sum(p.GetAttribute()==pcb.PAD_ATTRIB_PTH for p in f.Pads())
        if count:tht[ref]=count
        if ref in ('L1','L2','L3'):
            pads[ref]=[[pcb.ToMM(p.GetSizeX()),pcb.ToMM(p.GetSizeY()),
                        pcb.ToMM(p.GetX()-f.GetX()),pcb.ToMM(p.GetY()-f.GetY())] for p in f.Pads()]
    box=board.GetBoardEdgesBoundingBox()
    sizes=[pcb.ToMM(box.GetWidth()),pcb.ToMM(box.GetHeight())]
    assert all(abs(x-y)<0.11 for x,y in zip(sizes,[86,56 if label=='G' else 95]))
    assert board.GetCopperLayerCount()==4 and pcb.ToMM(board.GetDesignSettings().GetBoardThickness())==1.6
    assert sum(tht.values())=={'G':27,'R09':47}[label]
    if label=='R09':
        option_pads={ref:sum(p.GetAttribute()==pcb.PAD_ATTRIB_PTH for p in fps[ref].Pads())
                     for ref in ['J5','J6','R18','R19']}
        assert not any(option_pads.values())
    else:option_pads={}
    return dict(directory=directory,sha256={n:digest(root/n) for n in files},
                layers=board.GetCopperLayerCount(),thickness_mm=1.6,outline_with_line_mm=sizes,
                through_joints=tht,top_fitted=len(bom),types=len(set(bom.values())),
                unfitted_or_nonpart=sorted(extras),optional_wheel_input_pth=option_pads,
                inductor_pad_width_height_dx_dy_mm=pads,release=False)

report={'G':check('G','power/rev-g','Power','audit.json'),
        'R09':check('R09','hub-r09','Hub','checks.json')}
(here/'native.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
for label,data in report.items():
    print(label,data['types'],data['top_fitted'],data['through_joints'])

