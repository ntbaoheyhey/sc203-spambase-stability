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

    def test_legacy_wheels_grant_is_scoped_to_the_authorized_resource_and_reader(self):
        lease=dict(authority='C1',version=4,leases={'C1':[],'C2':['doanemily','sirvesta128'],
                                                   'C3':['lquangnhtt'],'C4':['baseline']})
        wheels='lquangnhtt/sc203-v25-analysis-wheels'
        weights='lquangnhtt/sc203-v25-t6-vocals-train198-r1'
        validate_output_audience(lease,'dataset',wheels,{'doanemily'})
        validate_output_audience(lease,'kernel',weights,{'sirvesta128'})
        for kind,ref,readers in [('kernel',weights,{'doanemily'}),('dataset',wheels,{'baseline'})]:
            with self.assertRaises(AssertionError):
                validate_output_audience(lease,kind,ref,readers)
        with self.assertRaises(AssertionError):
            validate_output_audience(dict(lease,version=3),'dataset',wheels,{'doanemily'})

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
