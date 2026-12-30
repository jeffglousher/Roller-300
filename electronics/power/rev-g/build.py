"""Run with KiCad 10 Python from this folder. No installer, GUI, or shared project mutations."""
from pathlib import Path
import subprocess, os, sys
os.chdir(Path(__file__).resolve().parent)
cli=str(Path(sys.executable).with_name('kicad-cli.exe'))
def run(*args):subprocess.run(args,check=True)
def python(name,*args):run(sys.executable,'-B',name+'.py',*args)
sch='Power.kicad_sch'
pcb='Power.kicad_pcb'
if 'verify' not in sys.argv:python('circuit')
Path('work').mkdir(exist_ok=True)
run(cli,'sch','export','netlist','--format','kicadxml','-o','work/n.xml',sch)
if 'pads' in sys.argv:python('layout','pads');sys.exit()
if 'verify' not in sys.argv:python('layout')
run(cli,'sch','erc','-o','erc.rpt',sch)
run(cli,'pcb','drc','--refill-zones','--schematic-parity','-o','drc.rpt',pcb)
if 'test' in sys.argv:sys.exit()
python('screen')
python('budget')
python('guard')
python('verify')
run(cli,'sch','export','pdf','-o','Power.pdf',sch)
if 'render' in sys.argv:
    run(cli,'pcb','render','--width','1700','--height','1170','--quality','high','--zoom','1.37','--side','top','--background','transparent','-o','top.png',pcb)
if Path('top.png').exists():python('review')
