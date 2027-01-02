"""Reopen only the private coded design in a fresh review desktop."""
from make import ROOT,D,sys
sys.path.insert(0,str(ROOT/'electronics/hub-r07/dock'))
from snap import run
if __name__=='__main__':
    run(D/'wheel','wheel.json',{1:'inboard',2:'axial'})
