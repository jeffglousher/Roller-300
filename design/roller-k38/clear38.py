"""Keep the failed thin-lens attempt. Separate clearance checks from the solid witnesses."""
from scan38 import *
import scan38

old_plan=plan
old_expected=expected


def clearance(job,met):
    assert job=='clearance'
    return [t for t in old_plan('races',met) if t[0]==t[1] or not expected('races',*t)
            or abs(t[3]) in (.1,.4)]


def run_clearance():
    failed=k.load(F/'races.json')
    assert not failed['restored'] and not failed['rows'] and 'triangulate body 121' in failed['error']
    assert old_plan('races',{})[21]==(13,31,0,0,-.1)
    scan38.plan=clearance
    scan38.expected=lambda job,*args: old_expected('races',*args)
    try:
        run('clearance')
    finally:
        scan38.plan=old_plan
        scan38.expected=old_expected
    path=F/'clearance.json'
    receipt=k.load(path)
    assert receipt['restored'] and not receipt['unexpected']
    k.save(F/'recovery.json',dict(failed=k.ref(F/'races.json'),script=k.ref(Path(__file__)),clearance=k.ref(path),
           attempted=failed['queries'],rejected_probe=old_plan('races',{})[21],
           witnesses='witness.json',free_and_stop_queries=len(receipt['rows'])))


if __name__=='__main__':
    run_clearance()
