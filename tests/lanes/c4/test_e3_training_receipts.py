"""Metadata controls using immutable C2 E3 logs; no C4 training outcome claim."""
import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/lanes/c4'))
from verify_v33_e3_training import C2_METADATA_PIN, native_coordinates, read, training_validator


class E3TrainingReceiptControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = 'outputs/lanes/c2/jobs/c2-iad-e3-r1/collected/iad-train/'
        cls.delivery = json.loads((ROOT / 'outputs/lanes/c4/inputs/v33/dft0_e3_delivery.json').read_text())
        cls.history = [json.loads(line) for line in cls.raw('train.jsonl').splitlines() if line]
        cls.before, cls.after = cls.load('probe_before.json'), cls.load('probe_after.json')

    @classmethod
    def raw(cls, name):
        return read(C2_METADATA_PIN, cls.folder + name)

    @classmethod
    def load(cls, name):
        return json.loads(cls.raw(name))

    def test_real_c2_native_coordinates_match_frozen_training_release(self):
        receipt = native_coordinates(self.delivery, self.history, self.before, self.after)
        self.assertEqual(receipt['record_hashes_verified'], 147)
        self.assertEqual(receipt['training_coordinates'], 8000)
        self.assertEqual(receipt['fixed_probe_coordinates'], 16)

    def test_pinned_training_validator_accepts_real_c2_metadata(self):
        verify, _ = training_validator()
        checked = verify(self.delivery['c2_spec']['recipe'], self.load('result.json'),
                         self.load('gpu_preflight.json'), self.history, self.before, self.after)
        self.assertTrue(checked['complete'])
        self.assertEqual(checked['step'], 2000)

    def test_rejects_unknown_training_source(self):
        history = copy.deepcopy(self.history[:1]); history[0]['samples'][0]['source_id'] = 'unlisted'
        with self.assertRaisesRegex(AssertionError, 'outside'):
            native_coordinates(self.delivery, history, self.before, self.after)

    def test_rejects_padding_or_bad_native_coordinates(self):
        for field, value in [('start_sample', 1320960), ('start_sample', -2048),
                             ('start_sample', 1), ('chunk_index', 2), ('frames', 97)]:
            history = copy.deepcopy(self.history[:1]); history[0]['samples'][0][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(AssertionError):
                native_coordinates(self.delivery, history, self.before, self.after)

    def test_rejects_probe_outside_native_support(self):
        after = copy.deepcopy(self.after); after['rows'][0]['start_sample'] = 1320960
        with self.assertRaisesRegex(AssertionError, 'exceeds'):
            native_coordinates(self.delivery, self.history[:1], self.before, after)


if __name__ == '__main__':
    unittest.main()
