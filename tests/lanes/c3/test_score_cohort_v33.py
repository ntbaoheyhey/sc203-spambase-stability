"""Metadata controls protect cohort membership and unchanged source rows."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from src.lanes.c3.score_cohort_v33 import bind_cohort, write_partitions, read_partitions


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


class CohortTests(unittest.TestCase):
    def setUp(self):
        arms = ['S', 'X', 'M1'] + [f'BLEND_{i:02d}' for i in range(1, 10)]
        self.spec = dict(score_results=[], membership=[], arms=dict.fromkeys(arms),
                         split_lock_sha256='split', numerical_source_hashes={'worker': 'pin'})
        self.results = []
        for shard in range(7):
            rows, ids, sources = [], [], []
            for source in range(shard * 4, shard * 4 + 4):
                source_id = f's{source:02d}'; sources.append(source_id)
                for variant in range(7):
                    row_id = f'{source_id}v{variant}'; ids.append(row_id)
                    member = dict(row_id=row_id, source_id=source_id, types=['eq'], groups=['spectral'], vocal_label='fixture')
                    self.spec['membership'].append(member)
                    for arm in arms:
                        rows.append(dict(member, arm=arm, split='DEV_FIT', request_sha256=f'request-{shard}',
                                         api_version='c3-v33-devfit-v1.1', profile='fast', alignment='raw', gain_fit=False,
                                         gate_eligible=False, sample_rate=44100, score_support=[0, 1320960],
                                         split_lock_sha256='split', source_hashes={'worker': 'pin'},
                                         scorer_binding='binding', audio_pins={arm: {'sha256': row_id + arm}}))
            result = dict(status='COMPLETE', failures=[], gate_eligible=False, profile='fast',
                          split_lock_sha256='split', request_sha256=f'request-{shard}', candidate_arms=arms, rows=rows)
            self.results.append(result)
            self.spec['score_results'].append(dict(row_ids=ids, source_ids=sources, request_sha256=f'request-{shard}'))
            self.rehash(shard)

    def rehash(self, shard):
        result = self.results[shard]
        result['rows_sha256'] = digest(''.join(json.dumps(r, allow_nan=False) + '\n' for r in result['rows']).encode())
        self.spec['score_results'][shard]['rows_sha256'] = result['rows_sha256']

    def test_disjoint_original_requests_and_rows_are_unchanged(self):
        before = copy.deepcopy(self.results)
        joined, origins = bind_cohort(self.spec, self.results)
        self.assertEqual(self.results, before)
        self.assertEqual(len(joined['rows']), 2352)
        self.assertEqual(len(origins), 7)
        self.assertIs(joined['rows'][336], self.results[1]['rows'][0])
        self.assertEqual(origins[1]['original_rows'][0]['original_request_sha256'], 'request-1')

    def test_duplicate_row_rejected_after_rehash(self):
        self.results[0]['rows'][1] = copy.deepcopy(self.results[0]['rows'][0]); self.rehash(0)
        with self.assertRaises(AssertionError): bind_cohort(self.spec, self.results)

    def test_overlapping_sources_rejected_with_consistent_membership(self):
        for row in self.results[1]['rows']:
            if row['source_id'] == 's04': row['source_id'] = 's00'
        for row in self.spec['membership']:
            if row['source_id'] == 's04': row['source_id'] = 's00'
        self.spec['score_results'][1]['source_ids'][0] = 's00'; self.rehash(1)
        with self.assertRaises(AssertionError): bind_cohort(self.spec, self.results)

    def test_scorer_change_rejected_after_transport_rehash(self):
        self.results[0]['rows'][0]['source_hashes'] = {'worker': 'changed'}; self.rehash(0)
        with self.assertRaises(AssertionError): bind_cohort(self.spec, self.results)

    def test_noncanonical_membership_rejected(self):
        self.results[0]['rows'][0]['vocal_label'] = 'changed'; self.rehash(0)
        with self.assertRaises(AssertionError): bind_cohort(self.spec, self.results)

    def test_changed_support_rejected(self):
        self.results[0]['rows'][0]['score_support'] = [0, 1323000]; self.rehash(0)
        with self.assertRaises(AssertionError): bind_cohort(self.spec, self.results)

    def test_hash_mismatch_rejected(self):
        self.results[0]['rows'][0]['scorer_binding'] = 'changed'
        with self.assertRaises(AssertionError): bind_cohort(self.spec, self.results)

    def test_partition_roundtrip_and_tamper_detection(self):
        _, origins = bind_cohort(self.spec, self.results)
        table = dict(stratum_kind='all', stratum='all', n_variants=196, opaque_value='unchanged')
        source = dict(stratum_kind='all', stratum='all', source_id='s00', opaque_value='source')
        result = dict(tables=[table], source_rows=[source])
        with tempfile.TemporaryDirectory(dir=ROOT / 'outputs/lanes/c3/process') as name:
            output = Path(name); write_partitions(output, result, origins)
            tables, sources, read_origins = read_partitions(output, result)
            self.assertEqual(tables, [dict(table, n_pairs=196)])
            self.assertEqual(sources, [source]); self.assertEqual(read_origins, origins)
            path = output / result['partitioned_tables'][0]['path']; path.write_text('{}')
            with self.assertRaises(AssertionError): read_partitions(output, result)


if __name__ == '__main__':
    unittest.main()
