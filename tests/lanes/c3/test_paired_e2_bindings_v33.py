"""Metadata-only tests protect independent requests and canonical joins."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from src.lanes.c3.aggregate_paired_e2_v33 import load_bound


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


class BindingTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(dir=ROOT / 'outputs/lanes/c3/process')
        self.root = Path(self.temporary.name)
        self.item = dict(row_id='r1', source_id='s1', split='DEV_FIT', types=['eq'], groups=['spectral'],
                         vocal_label='fixture', reference_record=dict(path='record.json', sha256='reference'),
                         arms={arm: dict(path=arm + '.wav', sha256=arm, pcm_float32_sha256=arm + '-pcm') for arm in ['C', 'X', 'IAD', 'DFT0']})
        self.spec = dict(split_lock_sha256='split', numerical_source_hashes={'worker.py': 'digest'}, arms=['IAD', 'DFT0'])

    def tearDown(self):
        self.temporary.cleanup()

    def fixture(self, arm, request):
        row = {key: copy.deepcopy(self.item[key]) for key in ['row_id', 'source_id', 'split', 'types', 'groups', 'vocal_label', 'reference_record']}
        row.update(arm=arm, api_version='c3-v33-devfit-v1.1', profile='fast', alignment='raw', gain_fit=False,
                   gate_eligible=False, score_support=[0, 1320960], sample_rate=44100, request_sha256=request,
                   split_lock_sha256='split', source_hashes={'worker.py': 'digest'}, scorer_binding='binding',
                   audio_pins={key: self.item['arms'][key] for key in ['C', 'X', arm]})
        result = dict(status='COMPLETE', failures=[], profile='fast', gate_eligible=False,
                      split_lock_sha256='split', request_sha256=request, candidate_arms=[arm], rows=[row],
                      n_score_rows=1, n_score_rows_requested=1)
        return result

    def write(self, result, name):
        raw_rows = ''.join(json.dumps(row, allow_nan=False) + '\n' for row in result['rows']).encode()
        result['rows_sha256'] = sha(raw_rows)
        path = self.root / name; path.write_text(json.dumps(result))
        return dict(path=name, sha256=sha(path.read_bytes()), rows_sha256=result['rows_sha256'],
                    request_sha256=result['request_sha256'], candidate_arms=result['candidate_arms'],
                    scorer_bindings=['binding'], audio_pins_by_row={row['row_id']: copy.deepcopy(row['audio_pins']) for row in result['rows']})

    def test_distinct_original_requests_are_retained(self):
        for arm, request in [('IAD', 'request-a'), ('DFT0', 'request-b')]:
            result = self.fixture(arm, request); pin = self.write(result, arm + '.json')
            loaded = load_bound(pin, self.spec, {'r1': self.item}, self.root)
            self.assertEqual(loaded, result)
            self.assertEqual(loaded['rows'][0]['request_sha256'], request)

    def test_canonical_reference_support_source_and_binding_mismatch_rejected(self):
        mutations = [lambda r: r['audio_pins']['C'].update(sha256='different'),
                     lambda r: r.update(score_support=[0, 1323000]),
                     lambda r: r.update(source_hashes={'worker.py': 'different'}),
                     lambda r: r.update(scorer_binding='different')]
        for i, mutate in enumerate(mutations):
            with self.subTest(i=i):
                result = self.fixture('IAD', 'request-a')
                result = copy.deepcopy(result); mutate(result['rows'][0])
                pin = self.write(result, 'bad' + str(i) + '.json')
                with self.assertRaises(AssertionError):
                    load_bound(pin, self.spec, {'r1': self.item}, self.root)

    def test_duplicate_rows_rejected_even_with_matching_transport_hash(self):
        result = self.fixture('IAD', 'request-a'); result['rows'] *= 2
        pin = self.write(result, 'duplicates.json')
        with self.assertRaises(AssertionError):
            load_bound(pin, self.spec, {'r1': self.item}, self.root)

    def test_disjoint_shard_keeps_its_membership_and_rejects_unknown_rows(self):
        result = self.fixture('IAD', 'shard-request')
        pin = self.write(result, 'shard.json')
        second = copy.deepcopy(self.item)
        second.update(row_id='r2', source_id='s2')
        loaded = load_bound(pin, self.spec, {'r1': self.item, 'r2': second}, self.root)
        self.assertEqual(loaded, result)
        with self.assertRaises(AssertionError):
            load_bound(pin, self.spec, {'r2': second}, self.root)

    def test_equal_content_transport_alias_is_preserved_without_normalizing(self):
        result = copy.deepcopy(self.fixture('IAD', 'request-a'))
        result['rows'][0]['audio_pins']['C'].update(path='latent-copy/C.flac', frames=1323000, channels=2)
        pin = self.write(result, 'alias.json')
        loaded = load_bound(pin, self.spec, {'r1': self.item}, self.root)
        self.assertEqual(loaded, result)
        self.assertEqual(self.item['arms']['C']['path'], 'C.wav')
        result['rows'][0]['audio_pins']['C']['frames'] = 1320960
        pin = self.write(result, 'bad-geometry.json')
        with self.assertRaises(AssertionError):
            load_bound(pin, self.spec, {'r1': self.item}, self.root)


if __name__ == '__main__':
    unittest.main()
