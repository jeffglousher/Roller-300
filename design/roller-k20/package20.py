"""Bundle verified editable and sliced jobs in work order. No printer commands."""
from check20 import *
from zipfile import ZIP_STORED
import csv
def run(build):
    pack=D/'Roller-K20-6907-X2D.zip'
    assert data('register')==register()
    contents={f:ref(D/f)for f in ['PRINT.md','measurements.csv','register.json']}
    for i,(name,job)in enumerate(plates().items(),1):
        for v,ext in zip(job['files'][:2],['.3mf','.gcode.3mf'],strict=True):
            assert v['path'].endswith('/'+(name if name.startswith('0')else 'K20-'+name)+ext)
            contents[f'{i:02}/'+Path(v['path']).name]=v
    rows=list(csv.reader((D/'measurements.csv').read_text(encoding='utf8').splitlines()))
    assert len(rows)>30 and all(len(row)==7 and not any(row[3:]) for row in rows[1:])
    assert len(contents)==15
    if build:
        size=sum(p.stat().st_size for p in D.rglob('*') if p.is_file())
        assert size+sum(v['bytes']for v in contents.values())+65536<64*1024**2
        with ZipFile(pack,'x',ZIP_STORED)as z:
            for f,v in contents.items():z.writestr(f,read(v))
    with ZipFile(pack)as z:
        assert z.namelist()==list(contents) and z.testzip() is None
        for f,v in contents.items():assert z.read(f)==read(v)
    for k in ('PRINT.md','README.md','review.html'):
        for link in re.findall(r'\]\(([^)]+)\)|src="([^"]+)"',(D/k).read_text(encoding='utf8')):
            path=D/next(p for p in link if p)
            assert path.is_file(),path
    print('Six pairs verified',ref(pack))
if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in ([],['--build'])
    run(bool(sys.argv[1:]))
