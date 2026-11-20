"""The attribution contrast needs a quality-matched control grid in addition to equal w."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts/lanes/c2'))
from request_devfit32 import matched_iad_s_request


class MatchedControl(unittest.TestCase):
    def test_targets_correct_x_and_interpolates_in_control_strength_order(self):
        strengths = ['0000', '0250', '0500', '0750', '1000']
        correct = ['IAD_SONIC_w' + w for w in strengths]
        control = ['IAD_S_SONIC_w' + w for w in strengths]
        pairing = dict(zip(reversed(control), reversed(correct)))
        request = matched_iad_s_request(pairing)
        self.assertEqual(request['target_arms'], correct)
        self.assertEqual(request['comparator_grid'], control)
        self.assertEqual(request['quality_metric'], 'Audiobox PQ')
        self.assertEqual(request['fidelity_metrics'], ['Mel-SSIM', 'Multi-Mel-SNR'])

    def test_interior_gap_cannot_be_silently_bridged(self):
        pairing = {'IAD_S_SONIC_w' + w: 'IAD_SONIC_w' + w for w in ['0000', '0250', '0750', '1000']}
        with self.assertRaises(ValueError):
            matched_iad_s_request(pairing)
