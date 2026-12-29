"""Negative checks for the selected pin, its passage and offline slice."""
import unittest
from unittest.mock import patch
import verify6 as v
from flat6 import split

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
        self.alter('review/views',lambda d:d['files'].update(key=v.selected5()['key']),v.model)

    def test_wrong_stud(self):
        self.alter('fits',lambda d:d['files'].update(stub=d['files']['receiver']),v.screens)

    def test_missing_access(self):
        self.alter('fits',lambda d:d['groups'][1]['native_boolean_ledger'].pop(14),v.screens)

    def test_one_catch(self):
        def wrong(d):
            g=d['groups'][0]
            g['expect_empty']['catch -1']=True
            row,=[r for r in g['native_boolean_ledger'] if r['label']=='catch -1']
            row['empty_native_topology']=True
        self.alter('fits',wrong,v.screens)

    def test_no_control(self):
        self.alter('fits',lambda d:d['groups'][0]['controls'].pop(),v.screens)

    def test_insufficient_pinch(self):
        with patch.object(v.travel6,'SQUEEZE',.5),self.assertRaises(AssertionError):
            v.travel6.check()

    def test_closed_split(self):
        with patch.object(v.travel6,'SQUEEZE',.95),self.assertRaises(AssertionError):
            v.travel6.check()

    def test_bead_across_gap(self):
        layer=(b'; CHANGE_LAYER\n; FEATURE: Outer wall\nG1 X110 Y126.85\n'
               b'G1 X127 Y126.85 E.5\nG1 X127 Y129.15\nG1 X110 Y129.15 E.5\n')
        split(layer*16)
        with self.assertRaises(AssertionError):
            split(layer*16+b'G1 X110 Y126.85 E.5\n')

    def test_supports(self):
        self.alter('flat/slice',lambda d:d['toolpaths'].update(support_xy_moves=1),v.plates)

    def test_missing_wall(self):
        self.alter('flat/slice',lambda d:d['slot']['layers'][11].update(lower=0),v.plates)

    def test_stale_key_mass(self):
        self.alter('register',lambda d:d['printed']['key'].update(grams='1.14'),v.plates)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    unittest.main()
