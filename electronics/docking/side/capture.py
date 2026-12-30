"""Capture this derivative on a private desktop using the existing project helper."""
from pathlib import Path
import sys, json
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'hub-r07/dock'))
import snap
d=json.loads((here/'study.json').read_bytes())
snap.run(here,'study.json',{int(k):v for k,v in d['labels'].items()})

