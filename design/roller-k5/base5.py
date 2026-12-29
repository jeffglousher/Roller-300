"""Side-entry PETG retention trial on the K4 datums. Coordinates in installed mm."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'roller-k4'))
from base4 import *
OLD=D
D=Path(__file__).resolve().parent
OD=30.
END=147.9
Y=144.
W=5.6
TH=3.2
PHASE=-23
CROP=44

def prev():
    return load(OLD/'release-study/views.json')['files']

def parts5():
    return {k:v for src in ['lock','hub','clip'] for k,v in load(D/src/'build.json')['parts'].items()}

def selected5():
    files=prev()
    files.update({k:v['step'] for k,v in parts5().items()})
    return files

def build(fn):
    assert __debug__
    def run(a,export,r):
        r['inputs'].append(ref(D/'base5.py'))
        r['params']=dict(inherited=T,OD=OD,end=END,y=Y,channel=W,blade=TH,phase=PHASE,crop=CROP)
        fn(a,export,r)
    author(D/sys.argv[1],run)
