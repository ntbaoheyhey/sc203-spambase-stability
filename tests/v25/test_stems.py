import unittest
import numpy as np
from stems import measures, cache_key, SETTINGS


class StemsTests(unittest.TestCase):
    def test_known_ratios_and_silence(self):
        x = np.tile(np.sin(2*np.pi*220*np.arange(44100)/44100), (2, 1))
        self.assertEqual(measures(.2*x, x, 44100)[2], 'vocal')
        self.assertAlmostEqual(measures(.2*x, x, 44100)[0], -13.9794000867)
        self.assertEqual(measures(.01*x, x, 44100)[2], 'no_vocal')
        self.assertEqual(measures(x*0, x*0, 44100)[1:], (0., 'no_vocal'))

    def test_activity_and_partial_frame(self):
        x = np.ones((2, 44100)); v = np.zeros_like(x); v[:, :4410*3] = .5
        self.assertEqual(measures(v, x, 44100)[1:], (.3, 'vocal'))
        self.assertEqual(measures(np.pad(v, ((0, 0), (0, 200))),
            np.pad(x, ((0, 0), (0, 200))), 44100)[1], .3)

    def test_cache_identity(self):
        self.assertEqual(cache_key('a'), cache_key('a'))
        self.assertNotEqual(cache_key('a'), cache_key('b'))
        self.assertNotEqual(cache_key('a'), cache_key('a', dict(SETTINGS, shifts=1)))
        self.assertNotEqual(cache_key('a'), cache_key('a', checkpoint_hashes=['changed']))

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            measures(np.zeros((2, 10)), np.zeros((2, 10)), 44100)
        with self.assertRaises(ValueError):
            measures(np.ones((1, 44100)), np.ones((1, 44100)), 44100)


if __name__ == '__main__':
    unittest.main()
