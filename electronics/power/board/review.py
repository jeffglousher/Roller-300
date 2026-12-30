"""From this directory with KiCad 10's Python. Refresh review evidence only."""
import subprocess, sys, os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
Path('work').mkdir(exist_ok=True)
cli=Path(sys.executable).with_name('kicad-cli.exe')
def run(args):
    subprocess.run([cli,*args.split()],check=True)
run('sch erc --exit-code-violations -o erc.rpt Power.kicad_sch')
run('pcb drc --refill-zones --schematic-parity --exit-code-violations -o drc.rpt Power.kicad_pcb')
run('sch export netlist --format kicadxml -o work/n.xml Power.kicad_sch')
run('sch export pdf -o Power.pdf Power.kicad_sch')
subprocess.run([sys.executable,'-B','audit.py'],check=True)
run('pcb export gerbers --check-zones --no-protel-ext --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts -o work/CAM-HOLD/ Power.kicad_pcb')
run('pcb export drill --excellon-separate-th --excellon-units mm -o work/CAM-HOLD/ Power.kicad_pcb')
subprocess.run([sys.executable,'-B','cam.py'],check=True)
run('pcb export step --user-origin 100x131mm --no-unspecified --no-dnp -f -o Power.step Power.kicad_pcb')
run('pcb render --width 1300 --height 900 --zoom 1.20 --background opaque -o top.png Power.kicad_pcb')
run('pcb render --rotate -32,0,-19 --width 1520 --height 1020 --zoom 0.97 --perspective --quality high --background opaque -o assembly.png Power.kicad_pcb')
