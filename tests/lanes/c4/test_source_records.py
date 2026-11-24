"""Numerical/coverage controls execute only in the remote fixed-TRAIN worker."""
import unittest
from src.lanes.c4.eval.source_records import FRAMES, MODELS, valid_wave, coverage, source_endpoints


class SourceRecordTests(unittest.TestCase):
    def test_short_and_nonfinite_support_rejected(self):
        import numpy as np
        for wave in (np.zeros((FRAMES-1, 2)), np.zeros((FRAMES, 1)), np.full((FRAMES, 2), np.nan)):
            with self.assertRaises(ValueError):
                valid_wave(wave)

    def test_coverage_retains_denominator_and_duplicates_fail(self):
        row = dict(source_id='s', arm='C', stream='mixture', aligned=False, region='whole', status='VALID')
        summary = coverage([row], ['s'])
        self.assertEqual(summary['expected_records'], 48)
        self.assertEqual(summary['valid_records'], 1)
        self.assertEqual(len(summary['missing']), 47)
        with self.assertRaises(ValueError):
            coverage([row, row], ['s'])

    def test_two_extractors_never_become_mean_three(self):
        rows = [dict(source_id='s', arm='C', stream=stream, aligned=False, region='whole',
                     status='VALID', pq=2.0, visqol=3.0) for stream in ('mixture', *MODELS)]
        self.assertEqual(source_endpoints(rows, ['s'])[0]['mean_three_vocal_pq'], 2.0)
        incomplete = source_endpoints(rows[:-1], ['s'])[0]
        self.assertEqual(incomplete['status'], 'INCOMPLETE')
        self.assertIsNone(incomplete['mean_three_vocal_pq'])

    def test_h1_head_is_not_localisation_head(self):
        from k4_contract import windows
        regions = {r['region']: r for r in windows(FRAMES)}
        self.assertEqual(regions['head']['stop'], 877590)
        self.assertEqual(regions['tail']['start'], 882000)
        self.assertEqual(regions['whole']['stop'], FRAMES)
