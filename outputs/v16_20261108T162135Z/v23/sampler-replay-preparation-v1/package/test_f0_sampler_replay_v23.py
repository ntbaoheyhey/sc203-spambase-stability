"""Run only in the pinned Kaggle CPU diagnostic."""
import unittest
from f0_sampler_replay_v23 import check_bounds


class BoundsTests(unittest.TestCase):
    def check(self, offset, window, z=(64, 645), x=(2, 1323000), c=(2, 1323000), hop=2048):
        return check_bounds(offset, window, z, x, c, hop)

    def test_first_window(self):
        self.assertEqual(self.check(0, 64), (0, 131072))

    def test_last_window(self):
        self.assertEqual(self.check(581, 64), (1189888, 1320960))

    def test_one_past_end(self):
        with self.assertRaises(ValueError):
            self.check(582, 64)

    def test_negative_offset(self):
        with self.assertRaises(ValueError):
            self.check(-1, 64)

    def test_short_audio(self):
        with self.assertRaises(ValueError):
            self.check(0, 64, x=(2, 1320959), c=(2, 1320959))

    def test_wrong_latent_length(self):
        with self.assertRaises(ValueError):
            self.check(0, 64, z=(64, 644))

    def test_wrong_hop(self):
        with self.assertRaises(ValueError):
            self.check(0, 64, hop=2047)

    def test_unpaired_audio(self):
        with self.assertRaises(ValueError):
            self.check(0, 64, c=(2, 1320960))

    def test_empty_and_noninteger(self):
        for off, win in ((0, 0), (0.0, 64), (False, 64)):
            with self.assertRaises(ValueError):
                self.check(off, win)
