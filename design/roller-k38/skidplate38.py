"""Match the earlier four-wall carrier profile. Skid contact sides and counterbores face up."""
from plate38 import *
from skid38 import S


def make_pair():
    source=k.load(S/'build.json')
    out=S/'K38-Runner.3mf'
    assert not out.exists() and source['replayed']
    pack.NAME='K38-Runner'
    pack.D=D
    pack.LAYOUT=[('carrier','carrier',106,128,0),('bar','runner',209,128,0)]
    pack.STOCK.update(source['parts'])
    prior=k.load(D.parent/'roller-k32/carrier/slice.json')
    assert prior['engine']==pack.engine()
    with ZipFile(k.ROOT/prior['project']['path'])as z:
        settings=z.read(pack.CONF)
        cfg=json.loads(settings)
        assert cfg['print_sequence']=='by object'
        cfg['print_sequence']='by layer'
        cfg['different_settings_to_system'][0]+=';print_sequence'
        settings=json.dumps(cfg).encode()
        assert prior['profile']=={key:cfg[key] for key in prior['profile']}
    k.read(prior['project'])
    with tempfile.TemporaryDirectory(dir=S)as t:
        tmp=Path(t)
        draft=tmp/'draft.3mf'
        pack.compose(draft,tmp)
        with ZipFile(draft) as z,ZipFile(out,'x',ZIP_DEFLATED)as dest:
            for n in z.namelist():
                raw=z.read(n)
                if n==pack.CONF:
                    raw=settings
                if n in (pack.XML,pack.META):
                    raw=raw.replace(b'K25 ',b'K38 ').replace(b'K11 ',b'K38 ').replace(b' DS10 review HOLD',b' K38 study')
                dest.writestr(n,raw)
        job=tmp/'sliced.gcode.3mf'
        result=pack.slice_project(out,tmp,job)
        k.save(S/'result.json',result)
        assert result['return_code']==0 and not result['sliced_plates'][0]['warning_message']
        with ZipFile(job)as z:
            data=z.read('Metadata/plate_1.gcode')
            assert not re.search(rb'^; FEATURE: (Support|Prime tower)',data,re.M)
            check=json.loads(z.read(pack.CONF))
            assert check['print_sequence']=='by layer'
            assert prior['profile']=={key:check[key]for key in prior['profile']}
            info,=ET.fromstring(z.read('Metadata/slice_info.config')).findall('plate')
            meta={m.get('key'):m.get('value') for m in info.findall('metadata')}
            assert meta['outside']==meta['support_used']=='false' and not info.findall('warning')
        geo=SLICER.verify_sliced_geometry(out,job)
        assert geo['passed']
        get=SLICER.verify_sliced_geometry.__globals__['placed_normal_meshes']
        for row,mesh,(_,role,x,y,_) in zip(geo['normal_parts'],get(out),pack.LAYOUT,strict=True):
            stl=source['parts'][role]['stl']
            k.read(stl)
            tris=SLICER.create_project.__globals__['read_stl'](k.ROOT/stl['path'])
            def project(u,v,w):
                return (x+41+u,y+v,w-30) if role=='carrier' else (x+103+u,y-v,30-w)
            err=max(abs(u-v)for s,t in zip(tris,mesh,strict=True)for p,q in zip(s,t,strict=True)
                    for u,v in zip(project(*p),q,strict=True))
            assert err<.0001,(role,err)
            row.update(stl=stl,role=role,pose_error_mm=err)
        ev=dict(project=k.ref(out),report=k.ref(S/'result.json'),script=k.ref(Path(__file__)),profile=prior['profile'],
                grams=float(meta['weight']),seconds=int(meta['prediction']),engine=pack.engine(),geometry=geo,
                gcode_sha256=k.sha(data),support_paths=False,warnings=[])
        k.save(S/'slice.json',ev)
        print('Runner and carrier',ev['grams'],ev['seconds'],flush=True)


if __name__=='__main__':
    make_pair()
