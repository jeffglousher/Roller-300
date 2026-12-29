"""Issued K4 rotating group."""
from base4 import *

def parts():
    return {k:v for src in ['hub','drive-b','lock'] for k,v in load(D/src/'build.json')['parts'].items()}
def selected4():
    files=load(K/'K3/views.json')['files']
    del files['axle']
    files.update({k:v['step'] for k,v in parts().items() if not k.endswith('sample')})
    return files
