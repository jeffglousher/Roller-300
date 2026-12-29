"""Keep only small receipts from the rejected shared-bed strategies."""
from arrange import *

def test(layout,expected):
    r=dict(layout=layout,accepted_for_print=False)
    with tempfile.TemporaryDirectory(dir=D)as t:
        tmp=Path(t)
        inp,out=tmp/'control.3mf',tmp/'rejected.3mf'
        compose('control',layout,tmp,inp)
        with ZipFile(inp)as z:
            c=json.loads(z.read(CONF))
            r.update(sequence=c['print_sequence'],filaments=c['filament_settings_id'],
                     first_layer_C=c['textured_plate_temp_initial_layer'],later_layers_C=c['textured_plate_temp'])
        try:result=slice(inp,tmp,out)
        except RuntimeError:
            result=load(tmp/'result.json')
        assert result['return_code']==expected
        r.update(code=expected,message=result['error_string'])
        if expected:
            assert 'Object conflicts' in r['message']
        else:
            with ZipFile(out)as z:
                data=z.read('Metadata/plate_1.gcode')
                labels=ET.fromstring(z.read('Metadata/slice_info.config')).findall('.//object')
            r['gcode_sha256']=sha(data)
            r['labels']={m.get('identify_id'):m.get('name')for m in labels}
            r['ams_requests']=[int(i)for i in re.findall(rb'^[ \t]*M620 S(\d+)A',data,re.M)]
            r['bed_commands_C']=[int(i)for i in re.findall(rb'^[ \t]*M1[49]0 S(\d+)',data,re.M)]
            r['first_label']=re.search(rb'^; OBJECT_ID: (\d+)',data,re.M)[1].decode()
            assert r['labels'][r['first_label']]=='K10 liner'
            assert r['ams_requests'][0]==1 and r['first_layer_C']==['70','35']
            assert set(r['bed_commands_C'])=={70,0}
    return r

if __name__=='__main__':
    assert __debug__ and not (D/'controls.json').exists()
    crowded=[('liner',128,32),('bearing1',39,39),('bearing2',217,39),
             ('wheel-center',36,128),('nut',128,128),('tool',225,128),
             ('key',44,226),('short-inner',128,222),('coupon',219,219)]
    save(D/'controls.json',dict(engine=digest(slicer.INSTALL/'BambuStudio.dll'),
        source=ref(D/'controls.py'),generator=ref(D/'arrange.py'),
        packed=test(crowded,-63),bed=test([('liner',120,40),('bearing1',120,200)],0)))
    print('Two rejected plate controls confirmed.')
