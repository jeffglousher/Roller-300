"""Optional named-view capture of the saved E04 review through an isolated Limo session."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'hub-r07/dock'))
import snap
snap.run(here/'mount','fit.json',{1:'ports',2:'installed',3:'bracket'})
