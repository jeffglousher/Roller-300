"""One-piece fluted X330 adapter. Study only. All dimensions are millimeters."""
import json
import math
import sys
from pathlib import Path

from layout import D, k, paint

STUDY = k.load(D / 'study/views.json')
DIAGONAL = 6 / math.sqrt(2)
CENTERS = [(i * DIAGONAL, 123 + j * DIAGONAL) for i in (-1, 1) for j in (-1, 1)]
NAME = 'K27-X330-adapter.limo'


def create(folder):
    k.read(STUDY['model'])
    assert k.runtime_receipt() == STUDY['runtime']
    folder.mkdir()
    with k.NativeCadClient(timeout_seconds=160) as c:
        c.call('cad_new_project', {})
        a = k.Maker(c)
        b = a.ring('Plate', 24, 0, 48, 55.5)
        a.combine(b, k.old.square(a, 'Drive', 6, 1, 55.2, 67.1))
        for j, (x, z) in enumerate(CENTERS):
            a.bore(b, 'Pass screw ' + str(j), 2.4, 47, 52, x, z)
            a.bore(b, 'Access ' + str(j), 4.8, 51.5, 69, x, z)
        assert a.ids == {b}
        part = a.output(folder, 'adapter', b, 'horn face on bed, +Y up')
        tools = []
        for j, center in enumerate(CENTERS):
            tool = a.ring('Driver allowance ' + str(j), 4.4, 0, 51.5, 110, center)
            a.combine(tool, a.ring('Screw shank ' + str(j), 2.1, 0, 48, 52, center))
            tools.append(tool)
        paint(a, b, 'PETG candidate', (150, 110, 201))
        for i in tools:
            paint(a, i, 'Tool allowance', (212, 168, 78))
        k.view(c, '01 Four lands', [b], [32, 96, 152], [0, 57, 123])
        k.view(c, '02 Direct access before docking', [b] + tools, [78, 121, 177], [0, 78, 123])
        k.view(c, '03 Horn face', [b], [-14, 6, 130], [0, 53, 123])
        c.call('recall_named_view', dict(name='01 Four lands'))
        doc = json.loads(a.save(folder / NAME))
        poses = {r['id']: r for r in a.bodies()}
        assert set(poses) == {b, *tools}
        k.save(folder / 'views.json', dict(model=k.ref(folder / NAME), source=STUDY['model'],
               part=part, tools=tools, poses=poses, features=len(doc['document']['history']['features']),
               views=[v['name'] for v in doc['views']], runtime=STUDY['runtime'], maker=k.ref(Path(__file__))))
    k.read(STUDY['model'])


if __name__ == '__main__':
    assert __debug__
    create(D / sys.argv[1])
