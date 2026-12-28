"""'positive ' is reserved for controls by the ledger reader. Re-run with side labels."""
import inspect_m5 as case
from inspect_m5 import *

class NamedSide(Group):
    def check(self,name,*args,**kw):
        if name.startswith("positive Y "):
            name="side +Y "+name[11:]
        return super().check(name,*args,**kw)

def run(dest):
    case.Group=NamedSide
    probe(dest,[identity,couch])
    d=load(dest)
    d['runner']=ref(Path(__file__))
    save(dest,d)

if __name__=='__main__':run(C/sys.argv[1])
