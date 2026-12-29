"""Use the installed scanner's fresh scratch tests on the K13 release only."""
from k13 import *
import installed11 as scanner

def run():
    assert __debug__ and sys.argv[1:]==['--record']
    path=D/'installed.json'
    assert not path.exists()
    scanner.HERE=scanner.D=D
    r=scanner.run()
    r.update(script=ref(Path(__file__)),self_controls=sum(o['body_a']==o['body_b'] for o in r['operations']))
    with path.open('x',encoding='utf8')as f:json.dump(r,f,indent=1);f.write('\n')
    print(r['self_controls'],r['candidates'],r['trial_candidates'],r['nonempty'],r['width_mm'])
    assert r['nonempty']==[[1,3],[2,4]] and r['source_metrics_preserved']

if __name__=='__main__':run()
