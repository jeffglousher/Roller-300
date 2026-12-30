"""Recheck the rear-face moment budget and the proposed forward envelope. No CAD writes."""
from pathlib import Path
import json, math, hashlib
import numpy as np
D = Path(__file__).resolve().parent
ROOT = D.parents[3]

def load(path):
    return json.loads((ROOT / path).read_bytes())

def read(ref):
    data = (ROOT / ref['path']).read_bytes()
    assert hashlib.sha256(data).hexdigest() == ref['sha256']
    return data

def bbox(d, i):
    return np.array([d['poses'][str(i)][v] for v in ('bbox_min','bbox_max')])

def main():
    assert __debug__
    src = load(D / 'measurements.json')
    weights = src['slices']['grams']
    assert src['mesh']['source'] == src['slices']['model']
    read(src['mesh']['source'])
    k = load('design/roller-k14/review/views.json')
    h = load('electronics/hub-r09/installed/assembly.json')
    plate = load('design/roller-k14/plates/verified.json')
    read(k['model'])
    read(h['model'])
    assert plate['engine'] == src['slices']['engine']
    # Coordinates of the published hub in the centered study. X forward, Z above floor.
    parts = []
    for name, (cc, x, y, z) in src['mesh']['cm3_x_y_z'].items():
        if name == 'PCB':
            board = (1.85*cc, x, z)
        else:
            g = weights[name]['grams'] if name in weights else cc*1.28
            parts.append((g, x, z))
    print('Six main slices / including estimated smaller parts (g)',sum(w['grams'] for w in weights.values()),sum(p[0] for p in parts))
    parts += [board, (12.1,-18,190), (10.54,17,202), (30,48.5,206),
              (1.7,55,162.7), (4,37,156), (12,11.5,178), (30,5,181)]
    total = sum(p[0] for p in parts)
    xc, zc = (sum(p[0]*p[i] for p in parts)/total for i in (1,2))
    print('Hub g, reference X, Z, lens ahead of CG', total,xc,zc,62.3-xc)
    for side in ('left','right'):
        assert abs(bbox(k,k[side]['tread_contact'])[0,0]+123)<.01
    rear = -123-5
    pack = np.array([[rear,-25,36],[rear+147,25,80]])
    load_moment = -510*pack[:,0].mean()
    def need(power_x, mass=total):
        return (load_moment-35*power_x)/mass
    for power in [-63,0,90]:
        print('E04 X, required hub X, lens projection (mm)',power,need(power),need(power)-xc+62.3-123)
    for mass in [240,270,300]:
        print('R09 g, lens projection at E04 X90',mass,need(90,mass)+62.3-xc-123)
    dx = need(90)-xc
    dz = 115-147.8
    r = np.array([[-40+dx,-47,115],[62.35+dx,47,230+dz]])
    e = np.array([[47,59.7,72],[133,76.3,128]])  # rotate power board 90 degrees around Z
    plug = np.array([[19,-21,41],[55,21,75]])
    obstacles = {s+'.'+n:bbox(k,i) for s in ('left','right') for n,i in k[s].items()}
    frame = load('design/roller-k14/mount/build.json')['parts']['frame']['stl']
    v = np.frombuffer(read(frame),offset=84,dtype=[('n','<3f'),('v','<9f'),('a','<u2')])['v'].astype(float).reshape((-1,3,3))
    mid = v.mean(axis=(0,1))
    vols = np.linalg.det(v-mid)/6
    framecg = mid+((v-mid).sum(axis=1)*vols[:,None]).sum(axis=0)/(vols.sum()*4)
    assert abs(framecg[0])<.01
    fm = 2*plate['plates']['05-6907-half-frame']['grams']
    print('Illustrative frame g / solid Z',fm,framecg[2])
    lo, hi = v.min(axis=1), v.max(axis=1)
    def gap(a,b):
        return np.linalg.norm(np.maximum(0,np.maximum(a[0]-b[1],b[0]-a[1])))
    # Conservative rejection of individual triangle boxes against each fit envelope.
    # The two new envelopes lie outside the frame at their front extents.
    for n,a in [('R09',r),('E04',e)]:
        sep = np.linalg.norm(np.maximum(0,np.maximum(lo-a[1],a[0]-hi)),axis=1).min()
        other = obstacles | {'battery':pack, 'boot':plug, 'other':e if n=='R09' else r}
        g,name = min((gap(a,b),name) for name,b in other.items())
        print(n,a.tolist(),'frame separation lower bound, nearest other',sep,g,name)
        assert a[1,0]>hi[:,0].max() and min(sep,g)>0
    # Uniform standard lens field, using the widest cross section at each box's bottom.
    # This does not include internal lens vignetting, cables or the redesigned frame.
    print('Lens at',37+dx,0,115)
    below = obstacles | {'pack':pack,'boot':plug,'E04':e,'stock frame':bbox(k,k['singles']['frame'])}
    def opticalgap(box):
        d = 115-max(0,box[0,2])
        a,b = (d*math.tan(math.radians(t)) for t in (33,20.5))
        return gap([[37+dx-a,-b,0],[37+dx+a,b,115]],box)
    opt = min((opticalgap(b),n) for n,b in below.items() if b[0,2]<=115)
    print('Optical lower bound, nearest',opt)
    assert opt[0]>0
    vertical = 510*(123-58) - total*(zc+dz-123) + 35*(123-100)
    for extra in (0,fm*(123-framecg[2])):
        d = vertical+extra
        assert d>0
        a = math.atan2(total*10,d)
        print('g mm below axle, pitch and face height change for 10 mm hub error',d,math.degrees(a),128*math.sin(a)-65*(1-math.cos(a)))
    assert abs(total*(xc+dx)+90*35-load_moment)<.01

if __name__=='__main__':
    main()
