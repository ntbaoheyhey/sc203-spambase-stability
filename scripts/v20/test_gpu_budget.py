"""Boundary controls for simultaneous reservations; no API or GPU access."""
import unittest
from submit_gpu import gate

class Budget(unittest.TestCase):
    def test_removed_new_cap(self):
        self.assertAlmostEqual(gate(35.49552038198444,10.5,1.5),47.49552038198444)
        self.assertGreater(gate(35.49552038198444,12,4),47.49552038198444)
    def test_removed_project_cap(self):
        self.assertEqual(gate(57,0,1),58)
        self.assertEqual(gate(57,12,4),73)
    def test_invalid_reservation(self):
        with self.assertRaises(AssertionError):gate(35,0,0)
        with self.assertRaises(AssertionError):gate(35,0,-1)

if __name__=='__main__':unittest.main()
