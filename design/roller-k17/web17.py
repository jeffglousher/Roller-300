"""Tie the shoulders together between the rings. Continuous roof over the input."""
from lid17 import *
def make(a,export,r):
    r['inputs']+=[ref(D/'lid17.py'),ref(K16/'review/views.json'),ref(D/'clear17.py')]
    b=symmetric(a,'Bearing cap',[(38,80.6),(41.5,84.1),(41.5,124),(38,127.5)],123,148)
    a.bore(b,'Retain outer rings',50.4,79,129)
    a.bore(b,'Race clearance',55.2,83,124.3)
    a.combine(b,a.box('Full width tie',[-21,95,144],[42,17,4]))
    stem=symmetric(a,'Coupling shield',[(21,25),(13,33),(13,68.6),(26,81.6)],144,148)
    a.combine(b,stem)
    pad=symmetric(a,'Motor clamp',[(20,12),(23,15),(23,23),(20,26)],133.5,148)
    a.combine(b,pad)
    holes(a,b)
    export('lid',b,'assembly Z up')
def selected():
    return BASE['files']|{'cap':load(D/'web/build.json')['parts']['lid']['step']}
if __name__=='__main__':
    assert __debug__ and sys.argv[1:]==['web'] and runtime_receipt()==BASE['runtime']
    author(D/'web',make)
