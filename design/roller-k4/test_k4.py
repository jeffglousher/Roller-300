"""Negative cases for saved K4 evidence. No CAD, printer, or hardware needed."""
import unittest
from unittest.mock import patch
import verify4 as v

class Reject(unittest.TestCase):
    def alter(self,name,change,fn):
        source=v.data
        d=source(name)
        change(d)
        with patch.object(v,'data',side_effect=lambda k:d if k==name else source(k)):
            with self.assertRaises(AssertionError):fn()

    def test_over_width(self):
        def wrong(d):d['poses'][str(d['right']['key'])]['bbox_min'][1]=-151.
        self.alter('release-study/views',wrong,v.model)

    def test_free_liner_in_assembly(self):
        def wrong(d):d['left']['liner']=d['left'].pop('liner_contact')
        self.alter('release-study/views',wrong,v.model)

    def test_lost_hook(self):
        def wrong(d):
            g=d['groups'][0]
            g['expect_empty']['pull caught']=True
            row,=[r for r in g['native_boolean_ledger']if r['label']=='pull caught']
            row['empty_native_topology']=True
        self.alter('retention',wrong,v.screens)

    def test_missing_phase_check(self):
        self.alter('retention',lambda d:d['groups'][1]['native_boolean_ledger'].pop(5),v.screens)

    def test_missing_control(self):
        self.alter('indexing',lambda d:d['groups'][0]['controls'].pop(),v.screens)

    def test_wrong_guide(self):
        self.alter('fit4',lambda d:d['groups'][1]['expect_empty'].update({'old pilot rejected':True}),v.screens)

    def test_mesh_swap(self):
        self.alter('release-study/views',lambda d:d['files'].update(receiver=d['files']['nut']),v.model)

    def test_support(self):
        self.alter('print/plates',lambda d:d['plates']['key']['toolpaths'].update(support_xy_moves=1),v.plates)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    unittest.main()
