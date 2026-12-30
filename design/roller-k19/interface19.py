"""Native electronics reference in Roller coordinates. Export installed rigid PETG parts only."""
from assembly19 import *
import re

def run():
    assert __debug__ and runtime_receipt()==BASE['runtime']
    q=D/'interface'
    q.mkdir()
    src=load(D/'final/views.json')
    assert src['files']==selected()
    path=ROOT/src['model']['path']
    read(src['model'])
    step=q/'K19-frame-and-lids.step'
    report=dict(source=ref(Path(__file__)),model=src['model'],runtime=src['runtime'],
                use='Installed PETG surfaces only. Add operating and installation clearance. No motors, cabling, fasteners, wheels or tray.',
                unit='mm',lid_top=TOP,axis_z=123,central_span_between_lids=24,
                tool_approaches=[],left=src['left']['cap'],right=src['right']['cap'],frame=src['singles']['frame'])
    for s in [1,-1]:
        for x,y,z,_ in STATIONS:
            report['tool_approaches'].append(dict(axis_xy_mm=[x*s,y*s],seat_z=z,counterbore_depth=round(TOP-z,2),
                    well_diameter=10.4,driver_and_washer_gauge_diameter=9,approach='vertical, from above with enclosure removed'))
    ids=[report[k] for k in ('frame','left','right')]
    with NativeCadClient(timeout_seconds=180)as c:
        replay(c,path)
        a=Maker(c)
        before=a.bodies()
        assert {str(b['id']):b for b in before}==src['poses']
        _,data=find_base64(a.call('solid_export_step',dict(body_ids=ids)))
        assert data.count(b'MANIFOLD_SOLID_BREP(')==3
        step.write_bytes(data)
        assert before==a.bodies()
        c.call('cad_new_project',{})
        c.call('solid_import_step',dict(file_name=step.name,data_base64=base64.b64encode(data).decode()))
        check=a.bodies()
        print('Reimport',[(v['bbox_min'],v['bbox_max']) for v in check],flush=True)
        assert check and all(v['triangle_count'] for v in check)
        p=[src['poses'][str(i)] for i in ids]
        def bounds(items):
            return [fn(t[k][j] for t in items) for fn,k in [(min,'bbox_min'),(max,'bbox_max')] for j in range(3)]
        assert math.dist(bounds(check),bounds(p))<.001
        if len(check)==3:
            assert all(math.dist(bounds([a]),bounds([b]))<.001 for a,b in zip(sorted(check,key=lambda t:t['bbox_min'][1]),sorted(p,key=lambda t:t['bbox_min'][1])))
        else:assert len(check)==1
        report.update(step=ref(step),native_reimport=check,source_solids=3,overall_bounds=bounds(check))
    read(src['model'])
    save(q/'interface.json',report)
if __name__=='__main__':run()
