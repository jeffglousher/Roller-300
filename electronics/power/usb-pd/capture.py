"""Only open the derivative in an isolated Limo review desktop."""
from pathlib import Path
import sys,json
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'hub-r07/dock'))
import snap
d=json.loads((here/'wall.json').read_bytes())
snap.run(here,'wall.json',{int(k):v for k,v in d['labels'].items()})
