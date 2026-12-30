"""Fault injection against the R05 release checks. No CAD or file mutation."""
from copy import deepcopy
import unittest
from unittest.mock import patch

import verify


class CarrierFaults(unittest.TestCase):
    def setUp(self):
        verify.contacts()

    def reject(self, name, changes, message):
        get = verify.rows
        data = deepcopy(get(name))
        for selector, change in changes:
            matches = [r for r in data if all(r[k] == v for k, v in selector.items())]
            self.assertEqual(len(matches), 1)
            matches[0].update(change)
        with patch.object(verify, "rows", side_effect=lambda n: data if n == name else get(n)):
            with self.assertRaisesRegex(ValueError, message):
                verify.contacts()

    def test_pin_faults(self):
        for ref, pin, net in [
                ("U1", "3", "OPT_5V"), ("U2", "3", "EN_A"), ("R1", "2", "PI_3V3"),
                ("U3", "8", "V3B"), ("U3", "4", "V3A"), ("U3", "3", "NC"),
                ("R7", "1", "V3B"), ("U3", "8", "PI_3V3"),
                ("J4", "1", "SYS_5V"), ("R6", "2", "FC_RX"), ("R5", "2", "FC_TX"),
                ("U5", "7", "GND"), ("J2", "2", "V3B")]:
            with self.subTest(ref=ref, pin=pin, net=net):
                self.reject("pin-map.csv", [({"reference": ref, "pin": pin}, {"net": net})],
                            "pin map")

    def test_dnp_and_values(self):
        for ref, group in [("R2", "depth_b"), ("U6", "vibration")]:
            with self.subTest(ref=ref):
                self.reject("bom.csv", [({"references": ref}, {"population": "base"})], group)
        self.reject("bom.csv", [({"references": "R5 R6"}, {"part": "RC0603FR-0710KL"})], "base build")
        self.reject("placement.csv", [({"Ref": "C2"}, {"Ref": "C3"})], "placement coverage")
        self.reject("base-bom.csv", [({"references": "R4"}, {"qty": "2"})], "base build")


if __name__ == "__main__":
    unittest.main()
