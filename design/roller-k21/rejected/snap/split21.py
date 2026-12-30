"""Separate offline by-object plates. Combined toolhead clearance rejected."""
from plate21 import JOBS,run,D,load,ref,save,sys,Path
JOBS.update(shoe=[('shoe',128,128)],cradle=[('cradle',128,128)])
if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in ([],['--build'])
    for k in ['shoe','cradle']:
        run(k,bool(sys.argv[1:]))
