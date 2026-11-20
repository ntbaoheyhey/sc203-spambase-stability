"""Permission tests: a release must never widen to an unrelated account/resource."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/lanes/c3'))
from account_pool_c3 import validate_output_audience


class OutputAudienceTests(unittest.TestCase):
    def setUp(self):
        self.lease = dict(authority='C1', version=3, leases={
            'C1':['integrator'], 'C2':['method'], 'C3':['owner'], 'C4':['baseline']})

    def test_authorized_cross_lane_viewers(self):
        for kind in ('kernel', 'dataset'):
            validate_output_audience(self.lease, kind, 'owner/sc203-c3-v33-stage8', {'method','baseline'})

    def test_wrong_owner_campaign_recipient_and_stale_lease(self):
        for ref, audience in [('method/sc203-c3-v33-stage8', {'baseline'}),
                              ('owner/sc203-c3-v32-stage8', {'method'}),
                              ('owner/sc203-c4-v33-stage8', {'method'}),
                              ('owner/sc203-c3-v33-stage8', {'outsider'}),
                              ('owner/sc203-c3-v33-stage8', {'integrator'}),
                              ('owner/sc203-c3-v33-stage8', set())]:
            with self.subTest(ref=ref, audience=audience), self.assertRaises(AssertionError):
                validate_output_audience(self.lease, 'kernel', ref, audience)
        with self.assertRaises(AssertionError):
            validate_output_audience(dict(self.lease, version=2), 'kernel',
                                     'owner/sc203-c3-v33-stage8', {'method'})


if __name__ == '__main__':
    unittest.main()
