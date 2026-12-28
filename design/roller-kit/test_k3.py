"""Exercise failures of saved-data checks without editing artifacts or initiating CAD."""
import unittest
from unittest.mock import patch
import verify_k3 as v
import material_check as materials

class K3(unittest.TestCase):
    def reject(self,doc,change,fn):
        source=v.data
        value=source(doc)
        change(value)
        with patch.object(v,'data',side_effect=lambda k:value if k==doc else source(k)):
            with self.assertRaises(AssertionError):fn()

    def test_swap_to_bad_frame(self):
        self.reject('revision',lambda d:d['files'].update(frame=v.installed()['frame']),v.screens)

    def test_wheel_nut_insertion_collision(self):
        def fail(d):
            row,=[x for x in d['groups'][0]['native_boolean_ledger']if x['label']=='3 nut wheel']
            row['empty_native_topology']=False
        self.reject('final',fail,v.screens)

    def test_wrong_screw_quantity(self):
        self.reject('register',lambda d:d['hardware']['screw'].update(vehicle=24),v.inventory)

    def test_missing_nut_control(self):
        self.reject('mounting',lambda d:d['groups'][3]['controls'].pop(),v.screens)

    def test_width(self):
        def change(d):d['poses'][str(d['left']['rim-ring'])]['bbox_max'][1]=152
        self.reject('K3/views',change,v.model)

    def test_wrong_project_material(self):
        row=v.data('register')['printed']['liner']
        with v.zipfile.ZipFile(v.ARCHIVE)as z, v.zipfile.ZipFile(materials.io.BytesIO(z.read(row['archive_member'])))as project:
            cfg=v.json.loads(project.read(materials.CONFIG))
        materials.validate_filament(cfg,row)
        for key,value in [('filament_ids',['GFG99']),('filament_settings_id',['Generic TPU']),
                          ('filament_type',['PETG']),('filament_ids',[])]:
            with self.subTest(key=key,value=value),self.assertRaises(AssertionError):
                materials.validate_filament(cfg|{key:value},row)

    def test_wrong_slicer_tray(self):
        r=v.data('material-check')
        r['plates']['02-drive/cushion.3mf']['tray_info_idx']='GFG02'
        with self.assertRaises(AssertionError):materials.verify_materials(r)

    def test_wrong_tread_features(self):
        r=v.data('material-check')
        r['plates']['05-full-only/tread.3mf']['toolpaths']['flagged_layers']['Bridge']=[6]
        with self.assertRaises(AssertionError):materials.verify_materials(r)

    def test_support_move(self):
        plate=v.data('revised/plates')['plates']['frame-coupon']
        part=v.data('relief/build')['parts']['frame-coupon']
        v.validate_profile(plate,part)
        plate['toolpaths']['support_xy_moves']=1
        with self.assertRaises(AssertionError):v.validate_profile(plate,part)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    unittest.main()
