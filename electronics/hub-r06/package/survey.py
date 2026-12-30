"""Read-only survey of the two mRo reference meshes. Input is a local Pro STL."""
from pathlib import Path
import hashlib
import json
import math
import struct
import sys

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parents[2]/"design/interior-refit-2026-10-10/sources/mro-pixracer-r15-official.stl"


def measure(path, url, expected, z, x0, y0):
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == expected
    n, = struct.unpack_from("<I", data, 80)
    assert len(data) == 84 + n * 50
    points = set()
    lo, hi = [math.inf]*3, [-math.inf]*3
    for tri in struct.iter_unpack("<12x9f2x", memoryview(data)[84:]):
        for axis in range(3):
            v = tri[axis::3]
            lo[axis], hi[axis] = min(lo[axis], *v), max(hi[axis], *v)
        if min(tri[2::3]) < z < max(tri[2::3]):
            points.update(zip(tri[::3], tri[1::3]))
    centers = []
    for sx in (-1,1):
        for sy in (-1,1):
            # Exclude straight board edges. Use the mid-plane wall vertices only.
            pts = [(x-x0,y-y0) for x,y in points if 12 < sx*(x-x0) < 17.99
                   and 12 < sy*(y-y0) < 17.99]
            x,y = zip(*pts)
            a, b = (min(x)+max(x))/2, (min(y)+max(y))/2
            radii = [math.hypot(i-a,j-b) for i,j in pts]
            assert len(pts) >= 30 and max(radii)-min(radii) < .04
            centers.append([round(a,4),round(b,4),round(2*sum(radii)/len(radii),4)])
    dx = [centers[i+2][0]-centers[i][0] for i in (0,1)]
    dy = [centers[i+1][1]-centers[i][1] for i in (0,2)]
    assert all(abs(t-30.5)<.02 for t in dx+dy)
    return dict(url=url, sha256=expected, triangles=n, mesh_span=[round(b-a,4) for a,b in zip(lo,hi)],
                section=z, origin_xy=[x0,y0], center_x_y_diameter=centers,
                pitch_xy=[round(sum(v)/2,3) for v in (dx,dy)])


if __name__ == "__main__":
    assert __debug__
    print(json.dumps(dict(
        scope="Unitless STL assumed mm by PCB outline. Reference meshes only. Revision and received dimensions unverified.",
        original=measure(ORIGINAL, "https://docs.mrobotics.io/models/mRo_PixRacer.stl",
             "cddba0fda4a4bf5170d06ee3761c14de8aad60f0db8d6ebc7d8c3a629820c803", -.8, 0, 0),
        pro=measure(Path(sys.argv[1]), "https://docs.mrobotics.io/models/PixracerPro.STL",
             "a1bc2f00ea57b05f6e4b25ab95aeed61857ad52510308a658c33c800918fa1c0", 5.2, 18, 18.2968)
    ),indent=2))
