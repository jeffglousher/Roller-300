"""Verify the retained K33 pack without authoring, printing or connecting to hardware."""
import base64
import math
import sys
import tempfile
from pathlib import Path
import review33 as r
import audit33 as a
from coupon33 import D,F,G,k,BASE


def check_scan(scan,poses):
    assert scan['restored'] and 'error' not in scan and scan['padding']==.501
    assert scan['static_pairs']==math.comb(len(poses),2)==990
    candidates=k.candidates(poses,poses,.501)
    assert len(candidates)==scan['close']==121
    controls=r.ACTIVE|set(range(63,77))
    assert scan['controls']==len(controls)
    extra={(i,j) for i in range(69,77)for j in (31,55)}|{(i,j)for i in range(65,69)for j in (31,55,56)}
    expected=candidates|{(i,i)for i in controls}|extra
    assert len(scan['rows'])==len(expected)==208
    hits=[]
    for row in scan['rows']:
        i,j=row['pair']
        assert (i,j)in expected
        expected.remove((i,j))
        hit=not row['empty_native_topology']
        m=row['result_metrics']
        assert (m['triangle_count']>0)==(m['vertex_count']>0)==hit
        assert (row['native_topology_counts']['faces']>0)==hit
        if i==j:
            assert hit
            if i in poses:
                for key in ('bbox_min','bbox_max'):
                    assert math.dist(m[key],poses[i][key])<.01
        elif hit:
            hits.append([i,j])
    assert not expected and hits==scan['hits']==[[1,3],[2,4]]


def native():
    build=k.load(G/'build.json')
    views=k.load(F/'views.json')
    reopen=k.load(F/'reopen.json')
    scan=k.load(F/'scan.json')
    assert views['source']==build['base']==BASE['model']
    assert views['model']==reopen['model']==scan['model']
    assert build['runtime']==views['runtime']==reopen['runtime']==scan['runtime']==BASE['runtime']
    assert views['files']==build['files']
    assert build['part']['step']==views['files']['Shelf']
    for obj in (build['script'],build['native'],build['part']['stl'],scan['script'],*views['files'].values()):
        k.read(obj)
    # Only the control lookup changed after capture. Reconstruct the exact original for provenance.
    before=k.read(scan['script']).replace(b'math.dist(met[a][key],p[i][key])',b'math.dist(p[a][key],met[i][key])')
    assert k.sha(before)==views['script']['sha256']
    base=k.native(BASE['model'])
    doc=k.native(views['model'])
    assert doc['body_features'][:54]==base['body_features'] and doc['views'][:58]==base['views']
    for body,key in zip(doc['body_features'][54:],list(views['files'])[:8],strict=True):
        assert base64.b64decode(body['data_base64'])==k.read(views['files'][key])
    assert reopen['unchanged'] and reopen['views_match'] and not reopen['reopen']['error_count']
    assert len(doc['views'])==reopen['reopen']['named_views']==62
    assert len(doc['body_features'])==reopen['reopen']['feature_count']==62
    assert set(doc['views'][58]['visible_body_ids'])==r.ACTIVE
    for photo,view in zip(reopen['captures'],doc['views'][58:],strict=True):
        assert photo['view']==view['name']
        k.read(photo['photo'])
    poses={int(i):p for i,p in views['metrics'].items()}
    assert set(poses)==r.ACTIVE
    assert all(poses[i]==BASE['poses'][str(i)]for i in BASE['active'])
    check_scan(scan,poses)
    for field,value in [('restored',False),('hits',[]),('rows',scan['rows'][:-1]+scan['rows'][:1])]:
        try:
            check_scan(scan|{field:value},poses)
        except AssertionError:
            continue
        raise AssertionError(field+' was not rejected')
    print('CAD references, views, scan coverage and rejection checks passed')


def plates(fresh):
    record=k.load(a.RESULT)
    for f in [record['builder'],record['script'],*record['inserts']['files']]:
        k.read(f)
    for key,layout,rows in [('both',a.FIRST+a.SECOND,[a.FIRST,a.SECOND]),('shelf',a.EXTRA,[a.EXTRA])]:
        z=record[key]
        for ref in [z['project'],z['slice']]:
            k.read(ref)
        sliced=k.load(k.ROOT/z['slice']['path'])
        assert not sliced['return_code'] and sliced['wall_loops']==1 and sliced['sparse_infill_density']==5
        assert z['settings']['enable_support']=='0'
        assert z['geometry']['passed']
        for item,(name,*_) in zip(z['geometry']['normal_parts'],layout,strict=True):
            assert item['name']==name and max(item['source_error_mm'],item['maximum_vertex_coordinate_difference_mm'])<.0001
            k.read(item['stl'])
        for p,row,stats in zip(z['plates'],rows,sliced['sliced_plates'],strict=True):
            assert not stats['warning_message'] and p['grams']==stats['filaments'][0]['total_used_g']
            assert list(p['parts'])==[entry[0] for entry in row]
            assert max(b['max_interval_mm']for part in p['parts'].values()for b in part['bridges'])<28
        if fresh:
            assert a.pack.engine()==record['engine']
            with tempfile.TemporaryDirectory(dir=D)as tmp:
                dest=Path(tmp)/key
                src=k.ROOT/z['project']['path']
                a.slice_to(src,dest)
                new=a.verify(src,dest,rows)
                assert new['geometry']==z['geometry']
                for row,previous in zip(new['plates'],z['plates'],strict=True):
                    assert row['parts']==previous['parts'] and row.get('fit')==previous.get('fit')
                    assert abs(row['grams']-previous['grams'])<.01
    print('Editable projects and slice receipts passed')


if __name__=='__main__':
    assert __debug__ and sys.argv[1:]in ([],['--reslice'])
    native()
    plates(bool(sys.argv[1:]))
