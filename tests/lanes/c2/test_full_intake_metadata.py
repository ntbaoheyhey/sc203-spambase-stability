"""Reject incomplete/mismatched score identities without evaluating metrics."""
import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/lanes/c2'))
from intake_e2_full_v33 import sha, verify_component


class FullIntakeMetadata(unittest.TestCase):
    def setUp(self):
        self.item = dict(row_id='fixture-1', source_id='fixture', split='DEV_FIT', types=['eq'],
            groups=['EQ'], vocal_label=None, arms={'C': {'sha256': 'clean'}, 'X': {'sha256': 'input'}},
            reference_record={'sha256': 'reference'})
        self.spec = dict(items=[self.item], candidate_arms=['A', 'B'], request_sha256='request',
            split_lock_sha256='split', source_hashes={'worker.py': 'source'},
            vocal_pin={'extractor': 'fixture'}, vocal_pin_sha256='vocal-pin')
        self.rows = []
        for arm in self.spec['candidate_arms']:
            row = copy.deepcopy(self.item)
            row['audio_pins'] = row.pop('arms')
            row.update(arm=arm, gate_eligible=False, request_sha256='request', split_lock_sha256='split',
                source_hashes={'worker.py': 'source'}, score_support=[0, 1320960], profile='full',
                sample_rate=44100, alignment='raw', gain_fit=False,
                vocal={'status': 'MISSING_PINNED_SEPARATOR'}, coverage_status='FULL_INCOMPLETE',
                clap_recipe='C1_music_audioset_epoch15; separate from MSR_FAD_CLAP')
            self.rows.append(row)

    def result(self, rows=None, status='COMPLETE', failures=None):
        rows = copy.deepcopy(self.rows if rows is None else rows)
        serialized = ''.join(json.dumps(row, allow_nan=False) + '\n' for row in rows).encode()
        return dict(status=status, gate_eligible=False, request_sha256='request', split_lock_sha256='split',
            rows=rows, rows_sha256=sha(serialized) if rows else None, n_score_rows=len(rows),
            n_score_rows_requested=2, failures=[] if failures is None else failures, profile='full',
            candidate_arms=['A', 'B'], n_pairs_requested=1, n_sources=1 if rows else 0)

    def test_complete_identity_set_preserves_every_value(self):
        result = self.result(); before = copy.deepcopy(result)
        proof = verify_component(result, self.spec, 'main')
        self.assertTrue(proof['row_set_complete'])
        self.assertEqual(proof['missing_identities'], [])
        self.assertEqual(result, before)

    def test_partial_result_keeps_missing_rows_and_failure(self):
        failure = dict(row_id='fixture-1', arm='B', stage='metric', error_type='TimeoutError')
        result = self.result(self.rows[:1], 'PARTIAL_CHECKPOINT', [failure])
        proof = verify_component(result, self.spec, 'main')
        self.assertFalse(proof['row_set_complete'])
        self.assertEqual(proof['missing_identities'], [['fixture-1', 'B']])
        self.assertEqual(proof['failures'], [failure])
        result['status'] = 'COMPLETE'
        with self.assertRaises(AssertionError):
            verify_component(result, self.spec, 'main')

    def test_duplicate_or_unknown_arm_cannot_fill_coverage(self):
        for rows in [[self.rows[0], self.rows[0]], [dict(self.rows[0], arm='foreign'), self.rows[1]]]:
            with self.subTest(rows=rows), self.assertRaises(AssertionError):
                verify_component(self.result(rows), self.spec, 'main')

    def test_self_consistent_rows_with_wrong_audio_binding_are_rejected(self):
        rows = copy.deepcopy(self.rows)
        rows[0]['audio_pins']['C']['sha256'] = 'different-clean'
        with self.assertRaises(AssertionError):
            verify_component(self.result(rows), self.spec, 'main')

    def test_wrong_request_or_support_is_rejected(self):
        for key, value in [('request_sha256', 'foreign'), ('score_support', [0, 1323000])]:
            rows = copy.deepcopy(self.rows); rows[0][key] = value
            with self.subTest(field=key), self.assertRaises(AssertionError):
                verify_component(self.result(rows), self.spec, 'main')

    def test_undefined_vocal_value_remains_explicit(self):
        rows = copy.deepcopy(self.rows)
        for row in rows:
            row['separate_process_from_pq_clap'] = True
            row['vocal'] = dict(status='UNDEFINED_SILENT_REFERENCE', pin=self.spec['vocal_pin'],
                reference_kind='separator_pseudo_reference', separation_support=[0, 1320960],
                mmsnr=dict(status='UNDEFINED_SILENT_REFERENCE', value=None))
        result = self.result(rows)
        result.update(source_hashes=self.spec['source_hashes'], vocal_pin_sha256='vocal-pin', pq_clap_model_calls=0)
        before = copy.deepcopy(result)
        proof = verify_component(result, self.spec, 'vocal')
        self.assertTrue(proof['row_set_complete'])
        self.assertEqual(result, before)
        self.assertIsNone(result['rows'][0]['vocal']['mmsnr']['value'])


if __name__ == '__main__':
    unittest.main()
