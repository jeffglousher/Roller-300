"""Only these parts go into the complete model and trial."""
import selected15
from selected15 import *
BUILD=('roof','bed')

def changes():
    info=load(D/'bed/build.json')
    assert info['status']=='replayed' and info['runtime']==BASE['runtime']
    return selected15.changes()|info['parts']

def parts():return selected15.parts()|changes()
def selected():return selected15.selected()|{k:v['step'] for k,v in changes().items()}
