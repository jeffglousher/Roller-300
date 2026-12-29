"""Adversarial examples for K9 geometry and receiving evidence."""
import unittest
from unittest.mock import patch
import verify9 as v

class Reject(unittest.TestCase):
    def corrupt(self,name,mutation,check):
        original=v.data
        row=original(name)
        mutation(row)
        with patch.object(v,'data',side_effect=lambda k:row if k==name else original(k)):
            with self.assertRaises(AssertionError):check()

    def test_smooth_k7(self):
        self.corrupt('stops',lambda d:d['files'].update(receiver=d['files']['original']),v.fits)

    def test_lost_lip(self):
        self.corrupt('stops',lambda d:d['groups'][1]['native_boolean_ledger'].pop(12),v.fits)

    def test_pilot_control(self):
        self.corrupt('stops',lambda d:d['groups'][0]['controls'].pop(-5),v.fits)

    def test_coupon_missing_difference(self):
        self.corrupt('stops',lambda d:d['groups'][2]['expect_empty'].pop('coupon missing'),v.fits)

    def test_bad_seat(self):
        def move(d):
            d['poses'][str(d['right']['bearing2'])]['bbox_min'][1]+=.15
        self.corrupt('review/views',move,v.model)

    def test_wrong_frame(self):
        self.corrupt('section/views',lambda d:d['files'].update(frame=d['files']['frame-coupon']),v.model)

    def test_supports(self):
        self.corrupt('print/plates',lambda d:d['plates']['receiver']['toolpaths'].update(support_xy_moves=1),v.plates)

    def test_lost_land(self):
        def flat(d):
            r=next(iter(d['parts']['gauge']['rows'].values()))
            r[9]=r[8]
        self.corrupt('trace',flat,v.plates)

    def test_lost_layer(self):
        self.corrupt('trace',lambda d:d['parts']['receiver']['rows'].popitem(),v.plates)

    def test_archive_duplicate_receiver(self):
        self.corrupt('register',lambda d:d['gauges']['gauge'].update(archive_member='04-drive/receiver.3mf'),v.package)

    def test_masked_contact(self):
        self.corrupt('service',lambda d:d.update(unexpected=[]),v.release)

    def test_missing_service_boundary(self):
        self.corrupt('motion',lambda d:d['groups'][0]['controls'].pop(),v.release)

    def test_unearned_power(self):
        self.corrupt('register',lambda d:d.update(powered=True),v.package)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    unittest.main()
