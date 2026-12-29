"""K9 bearing fit trial. All axial stations in installed mm from the centerline."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'roller-k7'))
from base7 import *
K7=D
D=Path(__file__).resolve().parent
# Circular crests alternate with chord flats. No positive press allowance assumed.
R=17.50
FLAT=17.22
N=12
PROFILE=[(17.05,89),(R,89.6),(R,102.4),(17.05,103),(R,103.6),(R,109.4),(17.05,110),
         (R,110.6),(R,123),(16.5,124)]
def design():
    return dict(radius=R,flat=FLAT,count=N,profile=[list(p) for p in PROFILE],
        width=2*R*(math.pi/N-math.acos(FLAT/R)),stations=[[89,103],[110,124]],sample=[86,124])
def selected9():
    return selected7()|{'receiver':load(D/'shaft/build.json')['parts']['receiver']['step']}
def refs9():
    return selected9()|dict(gauge=load(D/'shaft/build.json')['parts']['gauge']['step'],
                            original=selected7()['receiver'])
