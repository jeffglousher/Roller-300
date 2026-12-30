"""Read the released-for-review layout without saving it. Use KiCad 10's Python."""
from pathlib import Path
import csv, json, hashlib, os, subprocess, tempfile
import pcbnew as pcb
here=Path(__file__).resolve().parent
board=here.parent/'Dock.kicad_pcb'
bom=here.parents[1]/'core-base-bom.csv'
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    kicad=Path(os.environ['KICAD10_3DMODEL_DIR']).parents[2]
    cli=kicad/'bin/kicad-cli.exe'
    with bom.open(encoding='utf-8-sig')as stream:
        parts={key:r['part'] for r in csv.DictReader(stream) for key in r['references'].split()}
    b=pcb.LoadBoard(str(board))
    bx=b.GetBoardEdgesBoundingBox()
    dims=[round(pcb.ToMM(x),3)for x in (bx.GetWidth(),bx.GetHeight())]
    rows={}
    for f in b.GetFootprints():
        key=f.GetReference()
        active=key in parts
        if not active:
            # Keep even the unused footprints and copper visible. Omit their bodies.
            f.Models().clear()
        p=f.GetPosition()
        rows[key]=dict(value=f.GetValue(),part=parts.get(key),side='B' if f.IsFlipped() else 'F',
          xy=[round(pcb.ToMM(p.x)-89.5,3),round(pcb.ToMM(p.y)-67,3)],
          pads=sum(bool(x.GetNumber()) for x in f.Pads()),total=len(list(f.Pads())),
          joints=sum(bool(x.GetLayerSet().Contains(pcb.B_Cu if f.IsFlipped() else pcb.F_Cu)) for x in f.Pads()),
          dnp=bool(f.GetAttributes() & pcb.FP_DNP))
    assert set(parts)<=rows.keys() and sum(r['dnp'] for r in rows.values())==8
    assert not any(rows[k]['dnp']for k in parts)
    data=dict(board=digest(board),bom=digest(bom),layers=b.GetCopperLayerCount(),dimensions=dims,
        thickness=pcb.ToMM(b.GetDesignSettings().GetBoardThickness()),footprints=rows,
        segments=sum(t.GetClass()=='PCB_TRACK' for t in b.GetTracks()),
        vias=sum(t.GetClass()=='PCB_VIA' for t in b.GetTracks()))
    print(dims,data['vias'],[(k,v['total'])for k,v in rows.items() if v['part']],flush=True)
    with tempfile.TemporaryDirectory(dir=here,ignore_cleanup_errors=True) as scratch:
        p=Path(scratch)/'view.kicad_pcb'
        pcb.SaveBoard(str(p),b)
        for side in ('top','bottom'):
            out=here/(side+'.png')
            subprocess.run([str(cli),'pcb','render','--width','1100','--height','1140','--quality','high',
                '--zoom','0.91','--background','transparent','--side',side,'-o',str(out),str(p)],
                cwd=here,check=True,stdout=subprocess.DEVNULL,timeout=110)
            data[side]=digest(out)
    assert data['board']==digest(board)
    (here/'geometry.json').write_text(json.dumps(data,indent=1,sort_keys=True)+'\n','utf8')
if __name__=='__main__':main()
