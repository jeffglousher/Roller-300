"""K6 is a one-part substitution on the verified K5 assembly."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'roller-k5'))
from base5 import *
K5=D
D=Path(__file__).resolve().parent
GRIP=15.15
LATCH=15.30
LAND=2.80
TIP=20.10
HALF=2.5
GAP=.90
BARB=3.40
SQUEEZE=.70
STROKE=40

def definition():
    return dict(grip=GRIP,shoulder=LATCH,flat=LAND,tip=TIP,body=HALF*2,
                slit=GAP*2,catch_width=BARB*2,thickness=TH,squeeze=SQUEEZE,stroke=STROKE)

def pin6():
    return load(D/'pin/build.json')['parts']['key']

def selected6():
    src=load(K5/'review/views.json')['files']
    assert src==selected5()
    return src|{'key':pin6()['step']}

def build6(fn):
    assert __debug__
    def run(a,export,r):
        r['inputs']+=[ref(D/'base6.py'),ref(K5/'base5.py'),ref(K5/'review/views.json')]
        assert runtime_receipt()==load(K5/'review/views.json')['runtime']
        r['params']=definition()
        fn(a,export,r)
    author(D/sys.argv[1],run)
