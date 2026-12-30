"""K14 - sacrificial, asymmetric TPU pair and ribbed cradle. Dimensions in mm."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'roller-k13'))
import k13
from k13 import *
K13=k13.D
D=Path(__file__).resolve().parent
BASE=load(K13/'review/views.json')
BUILD=('input','output','hub','mount')

def changes():
    items={}
    for k in BUILD:
        info=load(D/k/'build.json')
        assert info['status']=='replayed' and info['runtime']==BASE['runtime']
        assert not set(items)&set(info['parts'])
        items.update(info['parts'])
    return items

def parts():return k13.parts()|changes()
def selected():return k13.selected()|{k:v['step'] for k,v in changes().items() if k not in ('cushion','liner')}

def old(a,r,k):
    v=k13.selected()[k]
    assert v==BASE['files'][k]
    read(v)
    r['inputs'].append(v)
    return a.import_ref('K13 '+k,ROOT/v['path'])

def edges(a,b,test):
    obj,=[v for v in a.call('solid_scene',{})['bodies']if v['id']==b]
    return [v['id']for v in obj['edges'] if v['points'] and all(test(q['x'],q['y'],q['z']-123) for q in v['points'])]

def bevel(a,b,y,d,split=0,inner=None):
    ids=edges(a,b,lambda x,t,z:abs(t-y)<1e-4 and math.hypot(x,z)>split)
    if inner is not None:
        ids+=edges(a,b,lambda x,t,z:abs(t-inner)<1e-4 and math.hypot(x,z)<split)
    assert len(ids)==(8 if inner is None else 16),len(ids)
    a.call('solid_chamfer',dict(body_id=b,edge_ids=ids,distance=d,tangent_chain=False))

def build(key,fn):
    assert runtime_receipt()==BASE['runtime'] and sys.argv[1]==key and key in BUILD
    def make(a,export,r):
        r['inputs'].append(ref(Path(__file__)))
        fn(a,export,r)
    author(D/key,make)
