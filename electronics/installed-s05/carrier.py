"""R10 candidate. Derive from R09 with only population, side names, markings and documentation changed."""
from pathlib import Path
import json,hashlib,shutil,subprocess,os,re,tempfile,csv,xml.etree.ElementTree as ET
D=Path(__file__).resolve().parent
H=D.parent/'hub-r09'
G=D.parent/'power/rev-g'
R=D/'hub-r10'
EXE=Path(os.environ['LOCALAPPDATA'])/'Programs/KiCad/10.0/bin/kicad-cli.exe'
ADD={'J5','J6','R18','R19'}
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def csvin(f):return list(csv.DictReader(f.read_text(encoding='utf-8-sig').splitlines()))
def out(f,s):f.write_bytes(s.encode('utf-8'))
def swap(t,a,b):
    assert a in t and b in t and '@swap@' not in t
    return t.replace(a,'@swap@').replace(b,a).replace('@swap@',b)
def revision():
    src=H/'Hub.kicad_pcb'
    pcb=src.read_text(encoding='utf8')
    # Retain physical locations. The links to schematic symbol instances travel with the references.
    pairs={'J5':'J6','R18':'R19'}
    def path(n):
        block=next(x for x in pcb.split('\n\t(footprint ')[1:] if f'(property "Reference" "{n}"' in x)
        return re.search(r'\(path "([^"]+)"',block)[1]
    for a,b in pairs.items():
        pcb=swap(pcb,path(a),path(b))
        pcb=swap(pcb,f'"Reference" "{a}"',f'"Reference" "{b}"')
    for a,b in [('RPM_L','RPM_R'),('TACH_L','TACH_R'),('L RPM','R RPM')]:
        pcb=swap(pcb,a,b)
    pcb=pcb.replace('ROLLER 300    /    R09','ROLLER 300    /    R10')
    rows=pcb.split('\n\t(footprint ')
    for i,t in enumerate(rows):
        if any(f'(property "Reference" "{r}"' in t for r in ADD):
            assert '(attr smd dnp)' in t
            rows[i]=t.replace('(attr smd dnp)','(attr smd)',1)
    pcb='\n\t(footprint '.join(rows)
    sch=(H/'Hub.kicad_sch').read_text(encoding='utf8')
    sch=sch.replace('(label "RPM_L"(at 80.01 71.12','(label "RPM_R"(at 80.01 71.12').replace('(label "RPM_R"(at 80.01 73.66','(label "RPM_L"(at 80.01 73.66')
    rows=sch.splitlines(keepends=True)
    for i,t in enumerate(rows):
        if any(f'(property "Reference" "{r}"' in t for r in ADD):
            assert '(dnp yes)' in t
            rows[i]=t.replace('(dnp yes)','(dnp no)')
    sch=''.join(rows).replace('R09 single placement','R10 single placement').replace('(rev "09")','(rev "10")').replace('2026-12-28','2026-12-30')
    sch=sch.replace('09     /     ALL PARTS ON TOP','10     /     ALL PARTS ON TOP').replace('OPTICAL TACH INPUTS    /    OPTIONAL','OPTICAL TACH INPUTS    /    FIT BOTH')
    sch=sch.replace('Populate in pairs with R18 and R19. 3.3 V only.','Left J5 to BCM24. Right J6 to BCM23. 3.3 V only.')
    return pcb,sch

def create():
    assert __debug__
    pcb,sch=revision()
    R.mkdir(exist_ok=True)
    for n in ['Hub.kicad_pro','fp-lib-table','sym-lib-table','R300.kicad_sym']:
        shutil.copyfile(H/n,R/n)
    shutil.copytree(H/'Roller.pretty',R/'Roller.pretty',dirs_exist_ok=True)
    out(R/'Hub.kicad_sch',sch);out(R/'Hub.kicad_pcb',pcb)
def cli(*args):
    subprocess.run([EXE,*args],check=True,cwd=R)
def reports():
    cli('sch','erc','--output',R/'erc.rpt',R/'Hub.kicad_sch')
    cli('pcb','drc','--schematic-parity','--refill-zones','--output',R/'drc.rpt',R/'Hub.kicad_pcb')
    cli('pcb','export','pos','--side','front','--format','csv','--units','mm','--exclude-dnp','--output',R/'top-review.csv',R/'Hub.kicad_pcb')

if __name__=='__main__':
    create()
    reports()
