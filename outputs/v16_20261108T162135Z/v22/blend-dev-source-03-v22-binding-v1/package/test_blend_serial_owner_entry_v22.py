"""Synthetic checks for general serial inheritance; no scientific requests."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from blend_serial_owner_entry_v22 import main, validate_certificate


class SerialEntryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.code = self.root / 'synthetic.py'
        self.code.write_text('# synthetic transport\n')
        sources = {str(self.code): hashlib.sha256(self.code.read_bytes()).hexdigest()}
        owner = dict(collection=dict(path='first.json', sha256='a' * 64))
        self.proof = dict(status='PASS_PINNED_SPARSE_BLEND_PREDECESSOR', account='lquangnhtt',
            tests=12, source_hashes=sources, original_sparse_owner=owner,
            model_calls=0, metric_calls=0, new_metric_requests=0, training_steps=0, gpu_hours=0)
        self.spec = dict(account='lquangnhtt', sparse_source_hashes=copy.deepcopy(sources),
            prior_blend_owners=[copy.deepcopy(owner)], serial_entry_source_hashes={})
        self.save()

    def save(self):
        path = self.root / 'certificate.json'
        path.write_text(json.dumps(self.proof))
        self.spec['sparse_certificate'] = dict(path=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest())

    def test_valid_original_transport(self):
        self.assertEqual(validate_certificate(self.spec), self.proof)

    def test_two_distinct_predecessors(self):
        self.spec['prior_blend_owners'].append(dict(collection=dict(path='second.json', sha256='b' * 64)))
        self.assertEqual(validate_certificate(self.spec), self.proof)

    def test_wrong_first_predecessor(self):
        self.spec['prior_blend_owners'][0]['collection']['sha256'] = 'b' * 64
        with self.assertRaises(ValueError):
            validate_certificate(self.spec)

    def test_missing_or_repeated_predecessor(self):
        for owners in ([], self.spec['prior_blend_owners'] * 2):
            with self.assertRaises(ValueError):
                validate_certificate(dict(self.spec, prior_blend_owners=owners))

    def test_changed_source(self):
        self.code.write_text('# changed\n')
        with self.assertRaises(ValueError):
            validate_certificate(self.spec)

    def test_metric_bearing_certificate_refused(self):
        self.proof['metric_calls'] = 1
        self.save()
        with self.assertRaises(ValueError):
            validate_certificate(self.spec)

    def test_only_cache_functions_change_and_restore(self):
        import sonic_panel.blend_frontier_execution as scorer
        from blend_sparse_cache_v22 import import_verified_cache, verified_cache_root
        old = (scorer.import_verified_cache, scorer.verified_cache_root, scorer.score_interior)

        def fake(spec, start):
            self.assertIs(scorer.import_verified_cache, import_verified_cache)
            self.assertIs(scorer.verified_cache_root, verified_cache_root)
            self.assertIs(scorer.score_interior, old[2])
            return 'NO_METRIC_EXECUTION'

        with patch('blend_owner_entry_binary_v22.main', fake):
            self.assertEqual(main(self.spec, 1.0), 'NO_METRIC_EXECUTION')
        self.assertEqual((scorer.import_verified_cache, scorer.verified_cache_root, scorer.score_interior), old)

    def test_cache_wiring_restored_after_failure(self):
        import sonic_panel.blend_frontier_execution as scorer
        old = (scorer.import_verified_cache, scorer.verified_cache_root)
        with patch('blend_owner_entry_binary_v22.main', side_effect=ValueError('synthetic')):
            with self.assertRaises(ValueError):
                main(self.spec, 1.0)
        self.assertEqual((scorer.import_verified_cache, scorer.verified_cache_root), old)


if __name__ == '__main__':
    unittest.main()
