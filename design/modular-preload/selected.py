from square import *

groups=['wheel-d','trim-a','socket-c','elastomer']
def files():
    old=prior()
    del old['hub'],old['lug']
    return old|{k:v['step'] for k,v in partset(*groups).items()}

def job(script):
    return record(script)|dict(selection=ref(OUT/'selected.py'),files=files(),status='running')

def confirm(r):
    assert r['source']==sources() and r['files']==files() and runtime_receipt()==r['runtime']
    for v in list(r['files'].values())+[r[k]for k in ['m3','m2','script','base','code','selection']]:read(v)
    r['preserved']=True
