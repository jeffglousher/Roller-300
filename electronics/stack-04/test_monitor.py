"""Synthetic telemetry only, no radio, USB, vehicle, or external dependencies."""
from datetime import datetime, timedelta
from types import SimpleNamespace
import unittest
from monitor import board_watts, pack_percent


class Monitoring(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026,12,30,12)
        self.report = SimpleNamespace(connected=True, available=True,
            last_update=self.now-timedelta(seconds=1), battery_percentage=61)
        self.options = dict(selected_id='unit A', source_id='unit A',
            session_start=self.now-timedelta(seconds=3), now=self.now)

    def read(self, **kwargs):
        return pack_percent(self.report, **(self.options | kwargs))

    def test_same_Dc_output_can_have_different_charge(self):
        for pct in [0, 12, 89, 100]:
            self.report.battery_percentage=pct
            self.assertEqual(self.read(),pct)
            self.assertEqual(board_watts(14, 2, valid=True, age_s=.2),28)

    def test_no_pack_or_cross_read(self):
        self.assertIsNone(self.read(source_id='unit B'))
        self.assertIsNone(self.read(source_id='', selected_id=''))
        self.report=None
        self.assertIsNone(self.read())
        self.assertEqual(board_watts(14, 2, valid=True, age_s=.2),28)

    def test_disconnect_or_uninitialized(self):
        self.report.connected=False
        self.assertIsNone(self.read())
        self.report.connected=True
        self.report.available=False
        self.report.battery_percentage=0
        self.assertIsNone(self.read())

    def test_fresh_packet_required_after_reset_and_after_timeout(self):
        self.assertIsNone(self.read(session_start=self.report.last_update))
        self.assertIsNone(self.read(now=self.now+timedelta(seconds=9)))
        self.assertIsNone(self.read(now=self.now-timedelta(seconds=2)))
        self.report.last_update=None
        self.assertIsNone(self.read())

    def test_bad_charge(self):
        for x in [-1, 101, None, True, '61', 6.5]:
            self.report.battery_percentage=x
            self.assertIsNone(self.read())

    def test_bus_fault_does_not_erase_percent(self):
        for v,i,t,ok in [(14,-1,1,True),(0,2,0,True),(14,1,2,True),
                         (14,2,1,False),(float('nan'),2,1,True)]:
            self.assertIsNone(board_watts(v,i,age_s=t,valid=ok))
            self.assertEqual(self.read(),61)

if __name__=='__main__':
    unittest.main()
