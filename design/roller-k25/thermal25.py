"""Check bed commands on a small PETG Basic + TPU for AMS job, entirely offline."""
from packed25 import *
def control():
    assert __debug__ and not (D/'bed.json').exists()
    names=['donor-servo-adapter','cushion']
    result=dict(script=ref(Path(__file__)),runtime=engine(),inputs=[STOCK[k]['stl']for k in names])
    with tempfile.TemporaryDirectory(dir=D)as t:
        tmp=Path(t)
        print11.SLOTS=dict(zip(names,[1,4]))
        print11.stock=lambda: STOCK
        project=tmp/'control.3mf'
        out=tmp/'control.gcode.3mf'
        print11.make(project,[(names[0],55,60),(names[1],197,190)],tmp)
        data=slice_project(project,tmp,out)
        result.update(code=data['return_code'],message=data['error_string'])
        if data['return_code']==0:
            with ZipFile(out)as z:
                c=json.loads(z.read(CONF))
                raw=z.read('Metadata/plate_1.gcode')
                result.update(sequence=c['print_sequence'],bed=c['curr_bed_type'],materials=c['filament_settings_id'],
                        setpoints=c['textured_plate_temp'],first_layer=c['textured_plate_temp_initial_layer'],
                        gcode=sha(raw),bed_commands_C=list(map(int,re.findall(rb'^[ \t]*M1[49]0 S(\d+)',raw,re.M))),
                        changes=data['sliced_plates'][0]['filament_change_times'],
                        warnings=data['sliced_plates'][0]['warning_message'])
        save(D/'bed.json',result)
        print(result)
if __name__=='__main__':control()
