"""Read-only R09 port review. Run with py -B views/check_ports.py."""
import csv
import hashlib
import json
import math
import re
import zipfile
from pathlib import Path

here = Path(__file__).resolve().parent
hub = here.parent
root = hub.parents[1]


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked(record):
    path = root / record['path']
    assert digest(path) == record['sha256'], path
    return path


def model(record):
    with zipfile.ZipFile(checked(record)) as archive:
        return json.loads(archive.read('model.json'))


def board():
    result = read(hub / 'checks.json')
    assert result['release'] is False
    render = read(here / 'kicad.json')['files']
    assert render['Hub.kicad_pcb'] == result['source']['Hub.kicad_pcb']
    for name, sha in render.items():
        assert digest(hub / name) == sha, name
    for name, sha in result['source'].items():
        assert digest(hub / name) == sha, name
    with (hub / 'bom.csv').open(encoding='utf-8-sig') as f:
        fitted = {r for line in csv.DictReader(f) for r in line['Designator'].split()}
    assert {r for r in fitted if r.startswith('J')} == {'J1','J2','J4','J7','J8'}
    assert {'J3','J5','J6'} <= set(result['unfitted'])
    with (hub / 'pins.csv').open(encoding='utf-8-sig') as f:
        net = {(r['reference'], r['pin']): r['net'] for r in csv.DictReader(f)}
    for ref, expected in {
        'J4': ['NC','FC_TX','FC_RX','NC','NC','GND'],
        'R6': ['PI_RX','FC_TX'], 'R5': ['PI_TX','FC_RX'],
        'J2': ['GND','V3A','SDA_A','SCL_A'],
    }.items():
        assert [net[ref,str(i+1)] for i in range(len(expected))] == expected
    for q,pin,zone,diodes in [('Q1','32','FWD','12'), ('Q2','33','FLOOR','3456')]:
        assert net['J1',pin] == 'PWM_' + zone
        assert all(net['D'+n,'1'] == net[q,'3'] == 'K_'+zone for n in diodes)
    print('Five fitted ports, three empty footprints and two LED banks verified.')


def views(harness):
    report = read(here / 'ports/check.json')
    assert report['source'] == harness['model'] and report['release'] is False
    base, review = model(report['source']), model(report['model'])
    features = review['document']['history']['features']
    assert len(features) == 868 and features == base['document']['history']['features']
    assert review['views'][:17] == base['views']
    assert [v['name'] for v in review['views'][17:]] == report['views']
    images = {(hub / name).resolve() for name in read(here / 'kicad.json')['files'] if name.endswith('.png')}
    for folder, source in [(hub/'harness',harness), (here,harness), (here/'ports',report)]:
        shots = read(folder / 'captures.json')
        assert shots['model'] == source['model'] and shots['errors'] == 0
        for img in shots['images'].values():
            images.add(checked(img).resolve())
    page = (here / 'index.html').read_text(encoding='utf8')
    tags = re.findall(r'<img [^>]*src="([^"]+)"', page)
    assert len(tags) == 12 and all((here / tag).resolve() in images for tag in tags)
    print('Native feature history and 17 inherited views unchanged. Four inspection views added.')


def reach(harness):
    # Centre of the -X end face of the rigid POWER plug in the seated Pro study.
    baseline = checked(harness['inputs'][0])
    data = read(baseline)
    assert data['model'] == harness['inputs'][1]
    assert data['parts']['Power GH6'] == harness['ids']['Power GH6']
    assert 'Power GH6' not in harness['changed']
    plug = data['poses'][str(data['parts']['Power GH6'])]
    lo, hi = plug['bbox_min'], plug['bbox_max']
    power = [lo[0], (lo[1]+hi[1])/2, (lo[2]+hi[2])/2]
    # retention.py defines the lacing slots, 2.5 mm tongue and trial T2 points.
    checked(harness['inputs'][2])
    feed = [6.2, (1.5+10.5)/2, 192.25+2.5+1.5]
    points = harness['t2_trial_points_mm']
    j4, upper_a, upper_b, t2 = points
    extra = harness['t2_trial_catalog_mm'] - sum(map(math.dist, points, points[1:]))
    print(f'Nominal T2 allowance before bends {extra:.2f} mm')
    assert round(extra, 1) == 47.8
    points = {'J4':j4, 'T2':t2, 'POWER':power}
    estimates = []
    for name, tie in [('J4',upper_a), ('T2',upper_b), ('POWER',feed)]:
        d = math.dist(tie, points[name])
        other, port = min((math.dist(tie,p),k) for k,p in points.items() if k != name)
        estimates.append((name, port, round(d,2), round(other,2), round(other-d,2)))
        print(f'{name} {d:.2f} mm, nearest wrong exit {port} {other:.2f} mm, difference {other-d:.2f} mm')
    assert estimates == [('J4','POWER',20.76,30.31,9.55), ('T2','POWER',12.37,51.65,39.27),
                         ('POWER','J4',14.53,34.15,19.62)]
    print('HOLD. Point distances only. Verify all plugs, bends and service positions physically.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O to enable source checks.')
    current = read(hub / 'harness/check.json')
    board()
    views(current)
    reach(current)
