"""Exact drive-end crop on a short bearing-face surrogate. No extra nut or sleeve variants."""
from base7 import *
def make(a,export,r):
    v=load(D/'drive/build.json')['parts']['receiver']['step']
    read(v)
    r['inputs'].append(v)
    b=a.import_ref('Cut full hub',ROOT/v['path'])
    a.combine(b,a.ring('Retain through drive',36,0,120.5,149),'intersect')
    a.combine(b,a.ring('Dummy race',41,0,120.5,124))
    export('stub',b,'inboard down')
if __name__=='__main__':build7(make)
