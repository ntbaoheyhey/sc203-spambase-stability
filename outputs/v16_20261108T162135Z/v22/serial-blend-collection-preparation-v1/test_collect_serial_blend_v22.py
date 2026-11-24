"""Actual sealed predecessor plus corrupt-ownership rejection; no metrics."""
import copy
import unittest
from pathlib import Path

import collect_serial_blend_v22 as subject


class CollectionBoundaries(unittest.TestCase):
    def setUp(self):
        self.old = {'metrics/' + 'a' * 64: 'b' * 64}
        self.audit = dict(status='PASS', pending_intents=0, changed_imported_results=0,
            new_requests=1, imported_requests=1, sealed_requests=2,
            new_request_results={'metrics/' + 'c' * 64: 'd' * 64})

    def test_only_new_seals_requested(self):
        paths = subject.new_seal_paths(self.audit, self.old)
        self.assertEqual(len(paths), 3)
        self.assertTrue(all(path.startswith('metrics/' + 'c' * 64 + '/') for path in paths))

    def test_duplicate_metric_ownership_refused(self):
        value = copy.deepcopy(self.audit)
        value['new_request_results'] = self.old
        with self.assertRaises(ValueError):
            subject.new_seal_paths(value, self.old)

    def test_incomplete_union_refused(self):
        with self.assertRaises(ValueError):
            subject.new_seal_paths(self.audit, {})

    def test_pending_original_intent_refused(self):
        value = dict(self.audit, pending_intents=1)
        with self.assertRaises(ValueError):
            subject.new_seal_paths(value, self.old)

    def test_untrusted_request_path_refused(self):
        value = dict(self.audit, new_request_results={'metrics/../../outside': 'd' * 64})
        with self.assertRaises(ValueError):
            subject.new_seal_paths(value, self.old)
        with self.assertRaises(ValueError):
            subject.metadata_paths(dict(rows=[dict(id='../outside')]))

    def test_original_first_owner_passes_without_recollection(self):
        folder = subject.BASE / 'blend-dev-source-01-v22'
        inputs = subject.read(folder / 'inputs.json')
        inherited, _ = subject.inherited_seals(inputs)
        audit = subject.check_summary(inputs, folder / 'collected')
        wanted = subject.metadata_paths(inputs) | subject.new_seal_paths(audit, inherited)
        original = subject.read(folder / 'metadata-collection.json')
        files = {str(Path(row['path']).relative_to(folder / 'collected')): row for row in original['files']}
        self.assertTrue(wanted <= set(files))
        self.assertTrue(all(subject.sha(files[name]['path']) == files[name]['sha256'] for name in wanted))
        self.assertEqual(len(inherited), original['imported_requests'])
        self.assertEqual(audit['new_requests'], original['new_requests'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
