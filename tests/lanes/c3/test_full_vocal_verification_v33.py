"""Synthetic metadata only; no audio, tensor, model or statistics."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/lanes/c3'))
from verify_full_vocal_session_v33 import SETTINGS, bind_rows, component, parse_rows, sha


class FullVocalVerificationTests(unittest.TestCase):
    def setUp(self):
        self.item = dict(row_id='r', source_id='s', split='DEV_FIT', types=['eq'], groups=['spectral'],
                         vocal_label='vocal', reference_record={'sha256': 'record'},
                         arms={arm: {'sha256': arm} for arm in ['C', 'X', 'S', 'IAD']})
        self.spec = dict(items=[self.item], candidate_arms=['S', 'IAD'], request_sha256='request',
                         split_lock_sha256='split', source_hashes={'worker': 'hash'}, vocal_pin={'recipe': 'pin'})
        self.main = []
        self.vocal = []
        for arm in self.spec['candidate_arms']:
            row = dict(copy.deepcopy(self.item), arm=arm, audio_pins=copy.deepcopy(self.item['arms']),
                       request_sha256='request', split_lock_sha256='split', source_hashes={'worker': 'hash'},
                       score_support=[0, 1320960], gate_eligible=False)
            row.pop('arms')
            self.main.append(dict(row, api_version='c3-v33-devfit-v1.1', profile='full', sample_rate=44100,
                                  alignment='raw', gain_fit=False))
            vocal = dict(pin={'recipe': 'pin'}, reference_kind='separator_pseudo_reference',
                         separation_support=[0, 1320960], mmsnr={'metric': 'msrkit_mmsnr_48k', 'status': 'VALID'},
                         status='VALID', extractor=copy.deepcopy(SETTINGS),
                         clean_vocal_pcm_sha256='a' * 64, candidate_vocal_pcm_sha256='b' * 64,
                         clean_separation={'native_vocal_unchanged': True},
                         candidate_separation={'native_vocal_unchanged': True})
            self.vocal.append(dict(row, separate_process_from_pq_clap=True, vocal=vocal))

    def test_complete_bindings_preserve_input(self):
        original = copy.deepcopy(self.main)
        self.assertEqual(bind_rows('main', self.spec, self.main), [])
        self.assertEqual(bind_rows('vocal', self.spec, self.vocal), [])
        self.assertEqual(self.main, original)

    def test_missing_rows_remain_explicit(self):
        self.assertEqual(bind_rows('main', self.spec, self.main[:1]), [dict(row_id='r', arm='IAD')])

    def test_duplicate_rows_are_rejected(self):
        with self.assertRaises(AssertionError):
            bind_rows('main', self.spec, self.main + self.main[:1])

    def test_changed_audio_or_request_is_rejected(self):
        for field in ['request_sha256', 'audio_pins', 'source_hashes', 'score_support']:
            rows = copy.deepcopy(self.main); rows[0][field] = 'different'
            with self.subTest(field=field), self.assertRaises(AssertionError):
                bind_rows('main', self.spec, rows)

    def test_vocal_recipe_is_not_generator_recipe(self):
        rows = copy.deepcopy(self.vocal); rows[0]['vocal']['extractor']['shifts'] = 1
        with self.assertRaises(AssertionError):
            bind_rows('vocal', self.spec, rows)

    def test_truncated_last_jsonl_record_is_explicit(self):
        raw = json.dumps(self.main[0]).encode() + b'\n{"row_id":'
        rows, trailing = parse_rows(raw)
        self.assertEqual(rows, self.main[:1])
        self.assertEqual(trailing['sha256'], sha(b'{"row_id":'))

    def test_interior_jsonl_corruption_is_rejected(self):
        with self.assertRaises(AssertionError):
            parse_rows(b'invalid\n' + json.dumps(self.main[0]).encode())

    def test_result_only_rows_are_bound_without_claiming_jsonl_collection(self):
        rows_raw = ''.join(json.dumps(r, allow_nan=False) + '\n' for r in self.main).encode()
        body = dict(status='COMPLETE', gate_eligible=False, failures=[], rows=self.main,
                    rows_sha256=sha(rows_raw), request_sha256='request', split_lock_sha256='split',
                    n_score_rows=2, n_score_rows_requested=2, profile='full', candidate_arms=['S', 'IAD'])
        with tempfile.TemporaryDirectory(dir=ROOT / 'outputs/lanes/c3/process') as name:
            root = Path(name); folder = root / 'main/c3-v33-devfit-scores'; folder.mkdir(parents=True)
            raw = json.dumps(body).encode(); (folder / 'result.json').write_bytes(raw)
            record = dict(result_sha256=sha(raw), rows_sha256=sha(rows_raw), result_status='COMPLETE',
                          returncode=0, timed_out=False, timeout_s=1, process_wall_s=0)
            _, rows, proof = component('main', self.spec, record, root)
            self.assertEqual(rows, self.main)
            self.assertTrue(proof['complete'])
            self.assertEqual(proof['row_evidence'], 'PRODUCER_SERIALIZATION_FROM_COLLECTED_RESULT')
            record['rows_sha256'] = 'different'
            with self.assertRaises(AssertionError):
                component('main', self.spec, record, root)


if __name__ == '__main__':
    unittest.main()
