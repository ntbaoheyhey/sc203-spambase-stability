"""Technical mixture coverage for complete inputs, finite cells, and registered populations."""
import csv
import hashlib
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts/lanes/c3'))
from sonic_mixture_coverage_v35 import (
    BASELINE, EVALUATION_SHA, H, PIPELINE_SHA, REQUIRED_METRICS, ROLE, SUPPORT,
    group_membership, measured_slots, panel_counts,
)


class MixtureCoverage(unittest.TestCase):
    def test_early_checkpoint_uses_pr5_binding_and_both_waveform_hashes(self):
        def write_csv(path, row):
            with path.open('w', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=row)
                writer.writeheader()
                writer.writerow(row)

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            cache = root / 'x-cache'
            cache.mkdir()
            native_status = dict(release='C1-174', numeric_values_released=False, scoring_support=SUPPORT,
                                 population=dict(stage_ref='stage', stage_sha256='native-hash'))
            raw = json.dumps(native_status).encode()
            (cache / 'status.json').write_bytes(raw)
            descriptor = dict(cache='owner/x-cache', stage='stage', shared='pr5', metadata_sha256={
                'owner/x-cache': hashlib.sha256(raw).hexdigest(), 'stage': 'native-hash', 'pr5': 'pr5-hash'})
            x_row = dict(row_id='r', source_id='s', arm='X', c_sha256='clean', x_sha256='original')
            x_row.update({m + '_status': 'READY' for m in REQUIRED_METRICS})
            write_csv(cache / 'coverage.csv', x_row)

            batch = root / 'sc203-c3-v34-val-assess-mix-e001-hc1-r1'
            batch.mkdir()
            scope = dict(release='C1-183', role=ROLE, stage_ref='stage', shared_ref='pr5',
                         shared_sha256='pr5-hash', scoring_support=SUPPORT,
                         roster_sha256=EVALUATION_SHA, pipeline_sha256=PIPELINE_SHA)
            status = dict(numeric_values_released=False, kind='mix', population=scope)
            (batch / 'status.json').write_text(json.dumps(status))
            h_row = dict(row_id='r', source_id='s', arm=H, metric='pq', status='READY',
                         clean_sha256='clean', audio_sha256='restored')
            write_csv(batch / 'coverage.csv', h_row)
            native = {'r': dict(source_id='s', x={'sha256': 'original'}, c={'sha256': 'clean'},
                                arms={H: {'sha256': 'restored'}})}
            self.assertEqual(measured_slots(root, 'e001', descriptor, native)['r', H], {'pq'})
            for field in ('audio_sha256', 'clean_sha256'):
                with self.subTest(field=field):
                    write_csv(batch / 'coverage.csv', {**h_row, field: 'other'})
                    with self.assertRaisesRegex(ValueError, 'Unpaired'):
                        measured_slots(root, 'e001', descriptor, native)
            scope['shared_sha256'] = 'other'
            (batch / 'status.json').write_text(json.dumps(status))
            with self.assertRaisesRegex(ValueError, 'Incorrect coverage population'):
                measured_slots(root, 'e001', descriptor, native)

    def test_inputs_baselines_and_full_measurements_have_separate_denominators(self):
        eligible = {'complete', 'no_h', 'one_metric_missing', 'missing_alias', 'unscored'}
        arms = BASELINE | {H}
        inputs = {(key, arm) for key in eligible | {'excluded'} for arm in arms}
        inputs.remove(('no_h', H))
        inputs.remove(('missing_alias', 'X'))
        measured = {slot: set(REQUIRED_METRICS) for slot in inputs if slot[0] != 'unscored'}
        measured['one_metric_missing', 'BLEND_005'].remove('mel_ssim')
        measured['missing_alias', 'X'] = set(REQUIRED_METRICS)

        result = group_membership(eligible, inputs, measured)
        self.assertEqual(result['input_17'], {'complete', 'one_metric_missing', 'unscored'})
        self.assertEqual(result['mix_ready_16_blend'], {'complete', 'no_h'})
        self.assertEqual(result['mix_ready_17'], {'complete'})

    def test_credits_count_distinct_tracks_on_each_input_panel(self):
        sources = [('a1', 'vocals_a', 'vocal'), ('a2', 'vocals_a', 'vocal'),
                   ('b1', 'vocals_b', 'vocal'), ('c1', 'instrumental', 'instrumental')]
        roster = {key: dict(source_id=source, vocal_label=label) for key, source, label in sources}
        credits = {key: dict(credited_artist=name) for key, name in
                   [('vocals_a', 'One artist'), ('vocals_b', 'One artist'), ('instrumental', '')]}
        membership = dict(eligible=set(roster), input_17=set(roster), mix_ready_16_blend={'a1'},
                          mix_ready_17=set())
        union, vocal = panel_counts('e001', membership, roster, credits)
        self.assertEqual((union['input_17_tracks'], union['input_17_variants']), (3, 4))
        self.assertEqual((vocal['input_17_tracks'], vocal['input_17_variants']), (2, 3))
        self.assertEqual((union['input_17_unknown_credit_tracks'], vocal['input_17_unknown_credit_tracks']), (1, 0))
        self.assertEqual((union['input_17_distinct_credits'], vocal['input_17_distinct_credits']), (1, 1))
