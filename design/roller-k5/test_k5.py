"""Negative cases for saved K5 evidence. No CAD, printer, or hardware needed."""
import unittest
from unittest.mock import patch
import verify5 as v

class Reject(unittest.TestCase):
    def alter(self,name,change,fn):
        source=v.data
        d=source(name)
        change(d)
        with patch.object(v,'data',side_effect=lambda k:d if k==name else source(k)):
            with self.assertRaises(AssertionError):fn()

    def test_over_width(self):
        def wrong(d):d['poses'][str(d['right']['key'])]['bbox_min'][1]=-151.
        self.alter('review/views',wrong,v.model)

    def test_free_liner_in_assembly(self):
        def wrong(d):d['left']['liner']=d['left'].pop('liner_contact')
        self.alter('review/views',wrong,v.model)

    def test_lost_hook(self):
        def wrong(d):
            g=d['groups'][0]
            g['expect_empty']['cam must lift']=True
            row,=[r for r in g['native_boolean_ledger']if r['label']=='cam must lift']
            row['empty_native_topology']=True
        self.alter('fits',wrong,v.screens)

    def test_missing_phase_check(self):
        self.alter('fits',lambda d:d['groups'][2]['native_boolean_ledger'].pop(5),v.screens)

    def test_missing_control(self):
        self.alter('fits',lambda d:d['groups'][0]['controls'].pop(),v.screens)

    def test_wrong_guide(self):
        self.alter('fits',lambda d:d['groups'][6]['expect_empty'].update({'old pilot rejected':True}),v.screens)

    def test_mesh_swap(self):
        self.alter('review/views',lambda d:d['files'].update(receiver=d['files']['nut']),v.model)

    def test_support(self):
        self.alter('print/plates',lambda d:d['plates']['key']['toolpaths'].update(support_xy_moves=1),v.plates)

    def test_wrong_sample(self):
        self.alter('trial',lambda d:d['files'].update({'thread-stud':d['files']['receiver']}),v.screens)

    def test_false_clearance(self):
        def wrong(d):
            g=d['groups'][0]
            g['expect_empty']['key/nut']=False
            row,=[r for r in g['native_boolean_ledger']if r['label']=='key/nut']
            row['empty_native_topology']=False
        self.alter('fits',wrong,v.screens)

    def test_reversed_clip(self):
        self.alter('review/views',lambda d:d['poses'][str(d['left']['key'])]['bbox_max'].__setitem__(1,146.7),v.model)

    def test_changed_trial_mass(self):
        self.alter('register',lambda d:d['totals'].update({'01-cross-lock':'7.04'}),v.plates)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    unittest.main()
