"""Reconcile printed parts to source exports and the selected Bambu plates."""
from accepted import *
from decimal import Decimal
from runpy import run_path
m3_checks=run_path(str(WORK/'validate.py'))
plate=m3_checks['plate']

def build():
    dense=load(WORK/'dense.json')
    old=load(HERE/'print-register.json')
    old.pop('hub')
    old.update(carrier=load(WORK/'lip/build.json')['parts']['carrier'],
               spine=load(WORK/'test-c/build.json')['parts']['spine'])
    part={}
    coupons={}
    def add(dest,k,v,path,p,key):
        material='TPU' if k in ('cushion','liner','tread') else 'PETG'
        read(v['step'])
        m=mesh_review(read(v['stl']))
        assert m['connected_components']==1 and m['boundary_edge_count']==m['nonmanifold_edge_count']==0
        assert m==v.get('mesh',m)
        plate(p,'tread' if material=='TPU' else k,v,90,dense['M3']['tread' if material=='TPU' else 'wheel'])
        assert k not in dest
        dest[k]=dict(material=material,pose=v['pose'],stl=v['stl'],step=v['step'],grams=p['estimate_g'],
                     seconds=p['estimate_s'],flags=p['toolpaths']['flagged_layers'],plate=ref(path),field=key,
                     one_drive=int(dest is part),both_drives=(1 if k=='spine' else 2) if dest is part else 0)
    for k,v in old.items():
        if k in ('wheel','receiver','tread','rim-ring'):continue
        if k=='carrier':
            path=WORK/'lip/local.json'
            add(part,k,v,path,load(path)['plates']['90'],'plates.90')
        else:add(part,k,v,WORK/'dense.json',dense['M3'][k],'M3.'+k)
    for folder in groups+['receiving','land']:
        dest=part if folder in groups else coupons
        path=OUT/folder/'plates.json'
        record=load(path)
        read(record['script'])
        assert record['build']==ref(OUT/folder/'build.json') and record['done']
        assert all(record[k]==dense[k]for k in ('engine','exe','runtime'))
        src=partset(folder)
        assert set(record['plates'])=={k for k,v in src.items()if 'stl'in v}
        for k,p in record['plates'].items():add(dest,k,src[k],path,p,'plates.'+k)
    coupons['key-sample']=coupons.pop('tread')
    assert len(part)==13 and len(coupons)==4
    parts={'donor-servo-adapter':'donor','inboard-bearing-cap':'cap','short-inner':'inner','short-outer':'outer'}
    for k,v in part.items():
        role=parts.get(k,k)
        v['assembly_role']=role
        v['installed_step']=files()[role+('_contact' if v['material']=='TPU' else '')]
        if k not in parts and v['material']=='PETG':assert v['step']==v['installed_step']
    def weight(rows,mult,material=None):
        return str(round(sum(Decimal(str(v['grams']))*(v[mult]if mult else 1)
                      for v in rows.values()if not material or v['material']==material),2))
    totals={}
    for qty in ('one_drive','both_drives'):
        totals[qty]=dict(pieces=sum(v[qty]for v in part.values()),grams=weight(part,qty),
                         PETG=weight(part,qty,'PETG'),TPU=weight(part,qty,'TPU'))
    bench=coupons|{k:part[k]for k in ('donor-servo-adapter','receiver','liner','cushion')}
    totals['coupons_g']=weight(coupons,None)
    totals['bench_including_coupons_g']=weight(bench,None)
    hardware={
        'servo':(1,'INJS035-360 with matching measured center screw (screw absent in CAD)'),
        'bearing':(2,'6007-2RS 35 x 62 x 14, match clearance and measure actual races'),
        'axle':(1,'M6 x 75 full-thread AF10 hex head, OD12 x 1.6 washer and AF10 locknut'),
        'trim':(6,'M3 x 10 button and AF5.5 plain nut'),
        'capbolt':(3,'M3 x 50 countersunk 90 deg, OD7 x 0.5 washer and AF5.5 locknut'),
        'ear':(4,'M3 x 16 button, two OD7 x 0.5 washers and AF5.5 locknut'),
        'hold':(4,'M4 x 30 button, two OD9 x 0.8 washers and AF7 locknut')}
    return dict(release=False,model=ref(OUT/'M4/Roller-300-M4.limo'),totals=totals,printed=part,
        samples_only=coupons,hardware_sets={k:dict(one_drive=n,both_drives=2*n,description=s)for k,(n,s)in hardware.items()})

if __name__=='__main__':
    assert __debug__ and not (OUT/'register.json').exists()
    r=build()
    save(OUT/'register.json',r)
    print(r['totals'])
