"""Compare a specific K20 working snapshot to the K19 envelope result in an owned Limo session."""
from fit import ROOT,D,NativeCadClient,Probe,read,ref,load,save,box,runtime_receipt,replay,occurrences,query,math
def run():
    assert __debug__
    path=ROOT/'design/roller-k20/final/views.json'
    original=D/'fit.json'
    p=load(original)
    k=load(path)
    assert k['prior']==p['K19'] and k['runtime']==runtime_receipt()
    snap=ref(path)
    read(k['model'])
    ids={'frame':k['singles']['frame']}|{s+'.cap':k[s]['cap'] for s in ('left','right')}
    old=load(ROOT/p['sources'][0]['path'])
    read(p['sources'][0])
    changed=[a for a,b in k['files'].items() if old['files'].get(a)!=b]
    assert set(changed)=={'frame','frame-coupon','cap'}
    for name in changed:read(k['files'][name])
    assert all(k[n]==old[n] for n in ('left','right','singles'))
    report=dict(release=False,script=ref(D/'check_k20.py'),snapshot=snap,model=k['model'],reference=ref(original),
                scope='Working K20 snapshot only. All four K19 gauges against the changed frame and both installed lids. Excludes coupon, hood, added hardware and motion.',results={})
    with NativeCadClient(timeout_seconds=180) as c:
        replay(c,ROOT/k['model']['path'])
        m=Probe(c)
        before=m.bodies()
        assert {str(b['id']):b for b in before}==k['poses']
        m.ids={b['id']for b in before}
        boxes={}
        for n,(a,b) in p['gauges'].items():
            boxes[n]=m.box(n,a,[round(y-x,2) for x,y in zip(a,b)])
        checked={b['id']:box(b) for b in m.bodies()}
        occ={v['body_id']:v for v in occurrences(c,set(ids.values())|set(boxes.values()))}
        for n,i in boxes.items():
            assert all(math.dist(a,b)<.001 for a,b in zip(checked[i],p['gauges'][n]))
            row={}
            for name,j in ids.items():
                q=query(c,occ[i],occ[j])['pair']
                row[name]=dict(gap=round(q['minimum_clearance_mm'],5),overlap=round(q['overlap_volume_mm3'],5))
            report['results'][n]=row
            print(n,row,flush=True)
    read(snap)
    read(k['model'])
    save(D/'k20.json',report)
if __name__=='__main__':run()
