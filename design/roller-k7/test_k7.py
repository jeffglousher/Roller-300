"""Negative checks for the selected pin, its passage and offline slice."""
import unittest
from unittest.mock import patch
import verify7 as v
from flat7 import split

class Reject(unittest.TestCase):
    def alter(self,name,change,fn):
        source=v.data
        d=source(name)
        change(d)
        with patch.object(v,'data',side_effect=lambda k:d if k==name else source(k)):
            with self.assertRaises(AssertionError):fn()

    def test_wrong_side(self):
        def wrong(d):d['poses'][str(d['right']['key'])]['bbox_max'][0]=19
        self.alter('review/views',wrong,v.model)

    def test_previous_clip(self):
        self.alter('review/views',lambda d:d['files'].update(key=v.selected6()['key']),v.model)

    def test_wrong_stud(self):
        self.alter('pin-fit',lambda d:d['files'].update(stub=d['files']['receiver']),v.screens)

    def test_missing_access(self):
        self.alter('pin-fit',lambda d:d['groups'][1]['native_boolean_ledger'].pop(14),v.screens)

    def test_one_catch(self):
        def wrong(d):
            g=d['groups'][0]
            g['expect_empty']['catch -1']=True
            row,=[r for r in g['native_boolean_ledger'] if r['label']=='catch -1']
            row['empty_native_topology']=True
        self.alter('pin-fit',wrong,v.screens)

    def test_no_control(self):
        self.alter('pin-fit',lambda d:d['groups'][0]['controls'].pop(),v.screens)

    def test_insufficient_pinch(self):
        with patch.object(v.travel7,'SQUEEZE',.5),self.assertRaises(AssertionError):
            v.travel7.check()

    def test_closed_split(self):
        with patch.object(v.travel7,'SQUEEZE',.95),self.assertRaises(AssertionError):
            v.travel7.check()

    def test_bead_across_gap(self):
        layer=(b'; CHANGE_LAYER\n; FEATURE: Outer wall\nG1 X106 Y126.85\n'
               b'G1 X122 Y126.85 E.5\nG1 X122 Y129.15\nG1 X106 Y129.15 E.5\n')
        split(layer*16)
        with self.assertRaises(AssertionError):
            split(layer*16+b'G1 X106 Y126.85 E.5\n')

    def test_supports(self):
        self.alter('flat/slice',lambda d:d['toolpaths'].update(support_xy_moves=1),v.plates)

    def test_missing_wall(self):
        self.alter('flat/slice',lambda d:d['slot']['layers'][11].update(lower=0),v.plates)

    def test_stale_key_mass(self):
        self.alter('register',lambda d:d['printed']['key'].update(grams='1.14'),v.plates)

    def test_lost_angular_control(self):
        self.alter('axial',lambda d:d['groups'][0]['controls'].pop(),v.axle)

    def test_mismatch_first_run(self):
        self.alter('phase',lambda d:d.update(status='screen passed'),v.axle)

    def test_sleeve_sweep_missing(self):
        self.alter('axial',lambda d:d['groups'][0]['native_boolean_ledger'].pop(10),v.axle)

    def test_wrong_drive(self):
        self.alter('axial',lambda d:d['files'].update(receiver=v.selected6()['receiver']),v.axle)

    def test_missing_drop(self):
        self.alter('service',lambda d:d['groups'][1]['native_boolean_ledger'].pop(),v.service)

    def test_lift_survey_relabelled(self):
        self.alter('float',lambda d:d.update(status='screen passed',unexpected=[]),v.lift_survey)

    def test_lost_free_lift(self):
        def wrong(d):
            row,=[i for i in d['groups'][0]['native_boolean_ledger'] if i['label']=='lift 10']
            row['empty_native_topology']=False
        self.alter('float',wrong,v.lift_survey)

    def test_lock_rotation_unchecked(self):
        self.alter('play',lambda d:d['groups'][0]['controls'].pop(),v.locked_play)

    def test_obsolete_pilot(self):
        self.alter('register',lambda d:d['gauges'].update(pilot={}),v.plates)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    unittest.main()
