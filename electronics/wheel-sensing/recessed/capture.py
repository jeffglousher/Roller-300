"""Reopen only this axial wheel in an isolated Limo review desktop."""
from track import ROOT, HERE, sys
sys.path.insert(0,str(ROOT/'electronics/hub-r07/dock'))
from snap import run

if __name__=='__main__':
    run(HERE/'wheel','wheel.json',{1:'inboard',2:'axial'})
