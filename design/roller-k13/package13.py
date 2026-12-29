"""Keep the 6907 pack distinct from every 6007 housing and gauge."""
from check13 import D, ROOT, plate_set, register, audit_plates, read, ref, sys, re, csv, zipfile

def main():
    assert __debug__ and sys.argv[1:] in ([],['--build'])
    jobs=plate_set()
    audit_plates(jobs,register())
    archive=D/'Roller-K13-6907-X2D.zip'
    members={k:ref(D/k) for k in ['PRINT.md','measurements.csv']}
    for i,(job,plate) in enumerate(jobs.items()):
        prefix='plates/unchanged-K11/' if i<1 else 'plates/new-K13/'
        for suffix,v in zip(('.3mf','.gcode.3mf'),plate['files'][:2],strict=True):
            assert v['path'].endswith('/'+job+suffix)
            members[prefix+job+suffix]=v
    assert len(members)==12
    if sys.argv[1:]:
        size=sum(p.stat().st_size for p in D.rglob('*')if p.is_file())
        assert size+sum(v['bytes']for v in members.values())+65536<64*1024**2
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
            for member,v in members.items():z.writestr(member,read(v))
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and z.namelist()==list(members)
        for member,v in members.items():assert z.read(member)==read(v)
    for name in re.findall(r'\]\(([^)]+)\)',(D/'README.md').read_text(encoding='utf8')):
        if not name.startswith('https://'):assert (D/name).is_file(),name
    for name in re.findall('src="([^"]+)"',(D/'review.html').read_text(encoding='utf8')):
        assert (D/name).is_file(),name
    rows=list(csv.reader((D/'measurements.csv').read_text(encoding='utf8').splitlines()))
    assert len(rows)>20 and all(len(r)==7 and not any(r[3:])for r in rows[1:])
    print('Five editable projects plus slices, fit card and blank sheet verified.',ref(archive)['sha256'])

if __name__=='__main__':main()
