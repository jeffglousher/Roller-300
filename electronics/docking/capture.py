"""Capture our own review only. Use the existing isolated private session workflow."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'hub-r07/dock'))
import snap

if __name__=='__main__':
    snap.run(HERE,'scene.json',{1:'layout',4:'contacts',5:'battery'})
