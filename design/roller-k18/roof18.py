"""Height experiment only. Close the two windows without changing the seat or screw paths."""
from joint18 import *
def cover(a,export,r):
    v=selected()['cap']
    r['inputs'] += [v,ref(D/'joint/build.json'),ref(D/'scout.json')]
    read(v)
    b=a.import_ref('K18 open cap',ROOT/v['path'])
    # The continuous strip covers the full 23.4 mm crown opening.
    patch=a.box('Proposed cover',[-18,80.6,148],[36,46.9,6])
    a.bore(patch,'End stops',50.4,79,129)
    a.bore(patch,'Bearing passage',55.2,83,124.3)
    a.combine(b,patch)
    export('roof-study',b,'assembly Z up')
if __name__=='__main__':
    assert __debug__ and runtime_receipt()==BASE['runtime'] and sys.argv[1:]==['height-only']
    author(D/'height-only',cover)
