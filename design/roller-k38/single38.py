"""A single-object job omits the start-printing-object marker. Use its sole OBJECT_ID."""
from paths38 import *


def run_lower():
    folder=FILES/'lower'
    path=folder/'paths.json'
    assert not path.exists()
    ev=k.load(folder/'evidence.json')
    k.read(ev['project'])
    project=k.ROOT/ev['project']['path']
    with tempfile.TemporaryDirectory(dir=folder)as tmp:
        job=Path(tmp)/'check.gcode.3mf'
        res=pack.slice_project(project,Path(tmp),job)
        assert res['return_code']==0 and not res['sliced_plates'][0]['warning_message']
        with ZipFile(job) as z:
            code=z.read('Metadata/plate_1.gcode')
        assert not re.search(rb'^; FEATURE: (Support|Prime tower|Inner wall)',code,re.M)
        layers=code.split(b'; CHANGE_LAYER\n')[1:]
        assert all(re.findall(rb'^; OBJECT_ID: (\d+)',layer,re.M)==[b'8'] for layer in layers)
        assert b'; start printing object,' not in code
        parsed=code.replace(b'; OBJECT_ID: 8\n',b'; OBJECT_ID: 8\n; start printing object, unique label id: 8\n')
        results=sections('lower',parsed)
        print(results,flush=True)
        k.save(path,dict(project=ev['project'],engine=pack.engine(),script=k.ref(Path(__file__)),
               parser=k.ref(D/'paths38.py'),single_object_layers=len(layers),observations=results,
               first_attempt='Multi-object parser expected a missing start marker. No results accepted.',
               gcode_sha256=k.sha(code)))


if __name__=='__main__':
    run_lower()
