"""Replacement or unused installed pin after exercising the bench pin."""
import plate20 as p
import sys
p.JOBS['pin']=[('key',128,128)]
if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in ([],['--build'])
    p.run('pin',bool(sys.argv[1:]))
