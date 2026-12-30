"""Independent native check against the existing S31 fixed housing STEP export only."""
import base64
import json
from pathlib import Path
import sys

from fit import HERE, ROOT, read, digest, NativeCadClient, native_box, query, occurrences


def run():
    assert __debug__
    step = ROOT/'design/indoor-wheel-2026-10-17/native/source-s31-frame.step'
    exporter = ROOT/'tools/design_indoor_wheel.py'
    audit = read('design/wheel-mount-review-2026-10-18/mechanical-audit-final-overlay.json')
    fit = read('electronics/low-power/fit.json')
    s31 = digest(ROOT/'Roller-300.nbcad')
    assert s31 == fit['source']['Roller-300.nbcad']
    assert s31 in exporter.read_text(encoding='utf8')
    assert digest(step) in audit['frame_scope']['base_frame']
    ref = read('design/positioning-allowance-review.json')
    target = next(b for b in ref['source_body_bboxes'] if b['id']==32)
    result = dict(s31=s31,step_sha256=digest(step),source=digest(HERE/'fit.json'),method=digest(Path(__file__)),
                  model='Retained S31 body 32 STEP only',release=False,trials=[])
    with NativeCadClient(timeout_seconds=120) as c:
        result['native_sha256']=digest(Path(c._process.args[0]))
        c.call('solid_import_step',dict(file_name=step.name,data_base64=base64.b64encode(step.read_bytes()).decode()))
        frame, = c.call('cad_compare_solids', {})['bodies']
        for field in ['bbox_min','bbox_max']:
            assert all(abs(a-b)<.02 for a,b in zip(frame[field],target[field])), (frame[field], target[field])
        shell, = occurrences(c,{frame['id']})
        for trial in fit['trials']:
            if trial['path']=='up 140' or trial['blockers']:
                continue
            lower,upper = trial['bounds']
            gauge = native_box(c,'Case '+str(len(result['trials'])),lower,[hi-lo for lo,hi in zip(lower,upper)])
            pair = query(c,gauge,shell)['pair']
            row = dict(gauge=trial['gauge'],path=trial['path'],gap_mm=round(pair['minimum_clearance_mm'],4),
                       interfering=pair['interfering'],overlap_mm3=round(pair['overlap_volume_mm3'],4))
            print(row,flush=True)
            result['trials'].append(row)
    assert len(result['trials'])==6
    return result


if __name__=='__main__':
    result=run()
    dest=HERE/'shell.json'
    if '--write' in sys.argv:
        dest.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    assert result==json.loads(dest.read_bytes())
