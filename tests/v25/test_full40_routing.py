"""Metadata contracts run on Kaggle; no audio, detector, or model execution."""
import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch
from full40_routing import eligible_route, plan_sources
from prepare_ear_pair import measurement_hashes


class RoutingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = json.loads(Path('full40-routing-fixture.json').read_text())

    def setUp(self):
        self.f = copy.deepcopy(self.fixture)

    def routes(self):
        return [eligible_route(self.f['spec'], self.f['assets'], t, w) for t, w in self.f['receipts']]

    def test_complete_disjoint_with_partial_source(self):
        remaining = self.f['spec']['source_ids'][18:]
        groups = plan_sources(self.f['spec'], remaining, self.routes())
        flat = [sid for g in groups for sid in g['source_ids']]
        self.assertEqual(set(flat), set(remaining))
        self.assertEqual(len(flat), len(set(flat)))
        self.assertTrue(all(1 <= len(g['source_ids']) <= 6 for g in groups))

    def test_every_assignment_has_both_pinned_roles(self):
        routes = self.routes()
        for group in plan_sources(self.f['spec'], self.f['spec']['source_ids'], routes):
            match = next(r for r in routes if r['dataset_sources'] == group['dataset_sources'])
            self.assertTrue(set(group['source_ids']) <= set(match['source_ids']))

    def test_stem_code_rejected(self):
        for code in ['E1', 'E2']:
            self.f['spec']['code'] = code
            with self.assertRaises(AssertionError): self.routes()

    def test_public_or_sharing_change_rejected(self):
        t, w = self.f['receipts'][0]
        t['private_verified'] = False
        with self.assertRaises(AssertionError): eligible_route(self.f['spec'], self.f['assets'], t, w)
        t['private_verified'] = True; t['sharing_changes'] = True
        with self.assertRaises(AssertionError): eligible_route(self.f['spec'], self.f['assets'], t, w)

    def test_wrong_owner_rejected(self):
        t, w = self.f['receipts'][0]; w['owner'] = 'unapproved'
        with self.assertRaises(AssertionError): eligible_route(self.f['spec'], self.f['assets'], t, w)

    def test_changed_evaluator_and_asset_manifest_rejected(self):
        t, w = self.f['receipts'][0]
        for name in ['t5-assets/result.json', 'visqol-build/visqol', 'visqol-build/libsvm_nu_svr_model.txt']:
            changed = copy.deepcopy(t)
            next(p for p in changed['pins'] if p['path'] == name)['sha256'] = '0'*64
            with self.assertRaises(AssertionError): eligible_route(self.f['spec'], self.f['assets'], changed, w)

    def test_changed_runtime_rejected(self):
        t, w = self.f['receipts'][0]; w['archive_sha256'] = '0'*64
        with self.assertRaises(AssertionError): eligible_route(self.f['spec'], self.f['assets'], t, w)

    def test_missing_coverage_rejected(self):
        routes = [r for r in self.routes() if r['kind'] != 'basic']
        with self.assertRaises(AssertionError): plan_sources(self.f['spec'], self.f['spec']['source_ids'], routes)

    def test_duplicate_or_foreign_remaining_rejected(self):
        sid = self.f['spec']['source_ids'][0]
        for remaining in [[sid, sid], ['not-in-TRAIN']]:
            with self.assertRaises(AssertionError): plan_sources(self.f['spec'], remaining, self.routes())

    def test_missing_one_role_cannot_route_source(self):
        t, w = self.f['receipts'][0]
        route = eligible_route(self.f['spec'], self.f['assets'], t, w); sid = route['source_ids'][0]
        source = next(r for r in self.f['assets']['rows'] if r['source_id'] == sid)
        t['pins'] = [r for r in t['pins'] if r['path'] != 't5-assets/'+source['Cv_file']]
        self.assertNotIn(sid, eligible_route(self.f['spec'], self.f['assets'], t, w)['source_ids'])

    def test_measurement_origin_hashes_retained(self):
        origin = self.f['origin']; manifest = self.f['origin_manifest']
        result = Path('outputs/v25/jobs/ear-pair-e3-full40-aggregate-r1/collected/ear-pair/result.json')
        with patch('prepare_ear_pair.resolve_job', return_value='ear-pair-e3-full40-aggregate-r1'):
            hashes = measurement_hashes(result, dict(phase='full40_aggregate', resume_origin=origin))
        self.assertEqual(hashes, manifest['source_hashes'])
        self.assertIn('ear_transport.py', hashes)

    def test_wrong_resolved_aggregate_rejected(self):
        with patch('prepare_ear_pair.resolve_job', return_value='another-aggregate'):
            with self.assertRaises(AssertionError):
                measurement_hashes(Path('outputs/v25/jobs/expected/collected/ear-pair/result.json'),
                                   dict(phase='full40_aggregate', resume_origin=self.f['origin']))

    def test_direct_result_keeps_source_hashes(self):
        manifest = self.f['origin_manifest']
        self.assertEqual(measurement_hashes(Path('unused'), manifest), manifest['source_hashes'])


if __name__ == '__main__':
    unittest.main()
