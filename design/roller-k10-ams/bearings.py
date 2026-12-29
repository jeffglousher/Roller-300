"""Export the actual K10 bearing envelopes in their installed coordinates."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'roller-k10'))
from plates10 import *
K10=D
D=Path(__file__).resolve().parent
def make(a,export,r):
    files=selected10()
    r['inputs'].append(ref(K10/'review/views.json'))
    assert r['runtime']==load(K10/'review/views.json')['runtime']
    for role in ('bearing1','bearing2'):
        v=files[role]
        read(v)
        r['inputs'].append(v)
        body=a.import_ref('Static fit dummy '+role,ROOT/v['path'])
        export(role,body,'inboard down')
if __name__=='__main__':
    assert sys.argv[1:]==['rings']
    author(D/'rings',make)
