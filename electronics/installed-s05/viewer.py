"""Assemble standalone review with relative images or an absolute-path T3 preview."""
from pathlib import Path
import json,sys
D=Path(__file__).resolve().parent
def render(absolute=False,view=0):
    s=(D/'viewer.template.html').read_text(encoding='utf8')
    shapes=json.loads((D/'shapes.json').read_bytes())['batches']
    images=['rear','front','side','open','power','top']
    def src(n):
        return str((D/(n+'.png')).as_posix()) if absolute else n+'.png'
    markup=''.join(f'<img src="{src(n)}" style="--mag:{size}%" alt="S05 {n}" hidden>' for n,size in zip(images,[179,182,185,168,170,169]))
    s=s.replace('__R10__',src('hub-r10/top')).replace('__IMAGES__',markup).replace('__BATCHES__',json.dumps(shapes,separators=(',',':')))
    if view:s=s.replace('update()\nPromise.all','select('+str(view)+')\nPromise.all')
    return s
if __name__=='__main__':
    test='--preview' in sys.argv
    (D/('local.html' if test else 'review.html')).write_bytes(render(test,int(sys.argv[-1]) if sys.argv[-1].isnumeric() else 0).encode('utf8'))
