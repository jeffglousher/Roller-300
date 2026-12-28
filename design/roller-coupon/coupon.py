"""Roller half-frame and wheel-center cuts. Both are native subsets of M4."""
from pathlib import Path
import sys
C=Path(__file__).resolve().parent
sys.path.insert(0,str(C.parent/'modular-bench'))
from trial import *
from render_bench import ReviewDesktop

def source():
    register=load(OUT/'register.json')
    return dict(m4=register['model'],m4_views=ref(OUT/'M4/views.json'),
                m4_desktop=ref(OUT/'M4/desktop.json'),m4_parts=ref(OUT/'register.json'),
                p1=ref(BENCH/'register.json'),p1_fit=ref(BENCH/'fit.json'),
                p1_views=ref(BENCH/'P1/views.json'),p1_stub=ref(BENCH/'stub/build.json'),
                m4_spine=register['printed']['spine']['step'],m4_wheel=register['printed']['wheel']['step'])

def receipt(script):
    s=source()
    for v in s.values():read(v)
    assert runtime_receipt()==load(OUT/'M4/desktop.json')['runtime']
    return dict(source=s,script=ref(Path(script)),base=ref(C/'coupon.py'),
                runtime=runtime_receipt(),status='running',release=False)

def finish(r):
    assert r['source']==source() and r['runtime']==runtime_receipt()
    for f in [*r['source'].values(),r['script'],r['base']]:read(f)
    r['preserved']=True

def cut(a,export,r):
    r['inputs']+=list(source().values())
    for key in ('spine','wheel'):
        item=source()['m4_'+key]
        read(item)
        body=a.import_ref('Roller M4 '+key,ROOT/item['path'])
        if key=='spine':
            a.combine(body,a.box('Retain Y positive',[-40,0,40],[80,120,42]),'intersect')
            export('half-spine',body,'assembly Z down')
        else:
            a.combine(body,a.ring('Retain wheel center',41,0,77,145),'intersect')
            export('wheel-center',body,'outboard down')

def cuts():
    d=load(C/'cuts/build.json')
    assert d['status']=='replayed' and d['sources']==sources()
    return d['parts']

def printset():
    r=load(OUT/'register.json')['printed']
    return {k:v for k,v in r.items() if k not in ('tread','wheel','rim-ring','spine')}|cuts()

if __name__=='__main__':
    assert __debug__ and sys.argv[1:] == ['cuts']
    author(C/'cuts',cut)
