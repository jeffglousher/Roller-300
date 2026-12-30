"""Read only the local KiCad STEP export into a new Limo process. No active document or chassis."""
from pathlib import Path
import sys,json,hashlib,base64
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]/'design/modular-drive'))
from common import NativeCadClient
from native_cad_client import DEFAULT_EXECUTABLE
step=(here/'Power.step').read_bytes()
with NativeCadClient(timeout_seconds=90) as c:
    c.call('solid_import_step',dict(file_name='Power.step',data_base64=base64.b64encode(step).decode()))
    d=c.call('cad_compare_solids',{})
    assert d['error_count']==0 and len(d['bodies'])>=1
    receipt={'scope':'isolated assembly STEP import only, no mating or chassis claim',
        'app':DEFAULT_EXECUTABLE.name,'step_sha256':hashlib.sha256(step).hexdigest(),
        'pcb_sha256':hashlib.sha256((here/'Power.kicad_pcb').read_bytes()).hexdigest(),
        'errors':d['error_count'],'bodies':len(d['bodies']),'first':d['bodies'][0]}
    print(str(receipt)[:660])
    (here/'mechanical.json').write_bytes((json.dumps(receipt,indent=2)+'\n').encode())
