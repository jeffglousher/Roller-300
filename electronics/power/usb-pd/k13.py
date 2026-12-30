from pathlib import Path
import sys, json, base64
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'electronics/low-power'))
from fit import NativeCadClient,read,digest,native_box,clearance,occurrences,query,upper
k=read('design/roller-k13/review/views.json')
f=k['files']['frame']
def frame(c):
    assert digest(ROOT/f['path'])==f['sha256']
    c.call('solid_import_step',dict(file_name='frame.step',data_base64=base64.b64encode((ROOT/f['path']).read_bytes()).decode()))
    item,=c.call('cad_compare_solids',{})['bodies']
    return occurrences(c,{item['id']})[0]

def bounds(i):
    return [k['poses'][str(i)][key] for key in ['bbox_min','bbox_max']]
def main():
    assert __debug__ and digest(ROOT/k['model']['path'])==k['model']['sha256']
    ref=json.loads((HERE/'wall.json').read_bytes())
    drive={side+'.'+n:bounds(i) for side in ('left','right') for n,i in k[side].items()}
    report=dict(release=False,physical_test=False,model=k['model'],frame=f,
        poses=digest(ROOT/'design/roller-k13/review/views.json'),source=digest(HERE/'wall.json'),
        script=digest(Path(__file__).resolve()),mm={},units='mm and cubic mm')
    regions={n:g['bounds'] for n,g in ref['gauges'].items()}
    regions.update({'spine':[[73,45,54],[79,77,155]],'station and wall':[[157,-8,0],[163,108,112]],
                    'stops and guides':[[109,13,55],[157,87,96]]})
    with NativeCadClient(timeout_seconds=120) as c:
        solid=frame(c)
        for n,(a,b) in regions.items():
            sample=native_box(c,n,a,[y-x for x,y in zip(a,b)])
            pair=query(c,sample,solid)['pair']
            d,label=min((clearance([a,b],v),w) for w,v in drive.items())
            row=dict(frame=round(pair['minimum_clearance_mm'],4),volume=round(pair['overlap_volume_mm3'],5),
                     nearest=label,drive_bounds=round(d,4))
            print(n,row,flush=True)
            assert d>0 and row['volume']==0 and (n=='cradle tongue' or row['frame']>0)
            report['mm'][n]=row
    assert digest(ROOT/f['path'])==f['sha256']
    (HERE/'k13.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
if __name__=='__main__': main()
