"""Trial parts and current CAD references. Exclude the inverted cap trial."""
import k15
from k15 import *
BUILD=('holder','roof')

def changes():
    info=load(D/'roof/build.json')
    assert info['status']=='replayed' and info['runtime']==BASE['runtime']
    return k15.changes()|info['parts']

def parts():return k15.parts()|changes()
def selected():return k15.selected()|{'cap':changes()['cap']['step']}
