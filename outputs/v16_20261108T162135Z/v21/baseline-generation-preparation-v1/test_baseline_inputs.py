"""Data-boundary tests for the new fixed inference adapter, with no audio/model calls."""
import copy
import json
from pathlib import Path
import unittest
from fgd_baseline_generate_worker import validate_support

BASE = Path('outputs/v16_20261108T162135Z')


class InputContracts(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads((BASE/'v20b/fgd-audio-dev-pilot/inputs.json').read_text())
        self.summary = json.loads((BASE/'v20b/fgd-audio-dev-pilot/collected/fgd-audio/result.json').read_text())
        self.rows = copy.deepcopy(self.spec['rows'])

    def check(self):
        return validate_support(self.rows, self.summary, self.spec['manifest']['sha256'], self.spec['expected_lfs']['sha256'])

    def test_original_train_cluster(self):
        self.assertEqual(len(self.check()), 7)

    def test_reject_test_selection(self):
        self.rows[0]['official_split'] = 'test'
        with self.assertRaises(AssertionError):
            self.check()

    def test_reject_missing_variant(self):
        self.rows.pop()
        with self.assertRaises(AssertionError):
            self.check()

    def test_reject_repeated_input_owner(self):
        self.summary['rows'].append(self.summary['rows'][0])
        with self.assertRaises(AssertionError):
            self.check()

    def test_reject_changed_metadata_identity(self):
        self.summary['rows'][0]['metadata_row_sha256'] = '0'*64
        with self.assertRaises(AssertionError):
            self.check()

    def test_reject_unbound_manifest(self):
        self.summary['manifest_sha256'] = '0'*64
        with self.assertRaises(AssertionError):
            self.check()

    def test_reject_test_audio_receipt(self):
        self.summary['rows'][0]['official_split'] = 'test'
        with self.assertRaises(AssertionError):
            self.check()


if __name__ == '__main__':
    unittest.main(verbosity=2)
