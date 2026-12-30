"""Read-only source and output checks for the installed review."""
from display import *
from viewer import render
from carrier import sha,csvin,R,H,G,ADD
import base64,zlib,re,hashlib,struct
def main():
    assert __debug__
    cfg=load(FILES/'presentation.json');src=native(A['model']);review=native(cfg['model'])
    for row in cfg['inputs']:read(row)
    assert cfg['features']==1568 and not cfg['release'] and cfg['visible']==len(full)==316
    assert set(src)==set(review)
    for k in src.keys()-{'visibility','views'}:assert src[k]==review[k],k
    assert review['views'][len(photo):]==src['views']
    assert set(review['visibility']['hidden_body_ids'])==exclude
    for v,(_,ids,_,_)in zip(review['views'],photo):
        assert set(v['visible_body_ids'])==ids and not v.get('part_offsets')
    assert all(set(v['visible_body_ids'])==full for v in review['views'][:2])
    assert {p[n] for n in ('hub Pi','hub Pro','hub PCB','G PCB','left wheel','right wheel','A110B','Slot frame')}<=full
    caps=load(FILES/'captures.json')
    assert caps['model']==cfg['model'] and caps['features']==cfg['features'] and not caps['errors'] and caps['views']==len(review['views'])
    assert len(caps['images'])==9
    for r in caps['images'].values():assert read(r).startswith(b'\x89PNG')
    shapes=load(FILES/'shapes.json')
    assert shapes['source']==A['model']
    read(shapes['script'])
    assert sorted(i for b in shapes['batches']for i in b['ids'])==sorted(full)
    for b in shapes['batches']:
        buf=zlib.decompress(base64.b64decode(b['mesh']))
        assert len(buf)==6*b['num']+(6 if b['index']=='uint16' else 12)*b['triangles']
        assert b['error']<.7
    html=(FILES/'review.html').read_text(encoding='utf8')
    assert html==render(False)
    for src in re.findall('<img src="([^"]+)"',html):assert (FILES/src).is_file()
    for row in load(FILES/'port-fit.json')['inputs']:read(row)
    assert (R/'top.png').read_bytes().startswith(b'\x89PNG')
    result=load(R/'comparison.json')
    assert not result['release']
    for path,h in result['inputs'].items():assert sha(FILES.parent/path)==h,path
    assert sorted(ADD)==result['added']
    assert len(result['copper_matching_sha256'])==4 and result['parts']==56
    refs={n for v in csvin(R/'review-bom.csv')for n in v['Designator'].split(',')}
    assert refs=={v['Designator']for v in csvin(R/'review-cpl.csv')} and len(refs)==56
    assert len(csvin(R/'pins.csv'))==len(csvin(H/'pins.csv'))
    pins={(v['reference'],v['pin']):v['net']for v in csvin(R/'pins.csv')}
    for w in result['feedback']:
        n=w['side']
        assert pins['J1',w['pi_pin']]=='RPM_'+n and pins[w['hub'],'3']=='TACH_'+n
    size=sum(f.stat().st_size for f in FILES.rglob('*')if f.is_file())
    assert size<24*1024**2
    print('S05 presentation matches original geometry. 316 bodies, 9 native captures.',sum(b['triangles'] for b in shapes['batches']),'triangles. R10 checks matched.',size,'bytes.')
if __name__=='__main__':main()
