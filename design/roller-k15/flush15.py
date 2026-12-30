"""Clear the extended race gauge and continue the floor to the seat bottom."""
from final15 import *
import final15
BUILD=('roof','flush')

def changes():
    r=load(D/'flush/build.json')
    assert r['status']=='replayed' and r['runtime']==BASE['runtime']
    return final15.changes()|r['parts']

def parts():return final15.parts()|changes()
def selected():return final15.selected()|{k:v['step']for k,v in changes().items()}

def bed(a,export,r):
    src=final15.selected()['frame']
    read(src)
    r['inputs']+=[src,ref(D/'final15.py')]
    frame=a.import_ref('K15 merged bed',ROOT/src['path'])
    tool=a.box('Continue floor to seat bottom',[-20,56.9,95.4],[40,22.9,7])
    a.combine(frame,rotate(a.c,a,tool),'cut')
    a.combine(frame,tool,'cut')
    export('frame',frame,'assembly Z down')
    half=shifted(a.c,a,frame,[0,0,0])
    a.combine(half,a.box('Center plane',[-55,0,45],[110,140,130]),'intersect')
    export('frame-coupon',half,'assembly Z down')

if __name__=='__main__':
    assert runtime_receipt()==BASE['runtime'] and sys.argv[1]=='flush'
    author(D/'flush',bed)
