"""Exercise the C2-141 development decision using synthetic C3 operating tables."""
import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
with patch.object(sys, 'path', [str(ROOT / 'scripts/lanes/c2'), *sys.path]):
    import package_v34 as pkg
    from select_round2_v35 import GUARDS, select_round2

REQUEST = ROOT / 'outputs/lanes/c2/requests/v34_r2_prompt_vocal_devfit32_full.json'
RULE = json.loads(REQUEST.read_text())['requested_comparisons']['operating_point']
ARMS = RULE['target_arms']


def csv_text(rows):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


class RoundTwoSelection(unittest.TestCase):
    def setUp(self):
        # Higher strengths trade lower PQ for larger fidelity gains in this fixture.
        self.points = [
            dict(scope=RULE['panel'], arm=arm, seed=RULE['seed'], status='SUPPORTED', n_sources=28, n_pairs=140,
                 draws=10000, joint_wins=8500 - 500*i, supported_draws=9000, missing_crossings=1000,
                 target_pq=7.5 - i/8, s_pq=7.5, blend_mel_ssim=.01 + i/100, blend_mmsnr=.1 + i/10,
                 dft0_mel_ssim=.04, dft0_mmsnr=1.1) for i, arm in enumerate(ARMS)]
        self.guards = [dict(scope=RULE['panel'], arm=arm, seed=RULE['seed'], metric=metric, reference=ref,
                            mask='locked_single_' + metric.split('.')[1] if metric.startswith('attr.') else '',
                            status='COMPLETE', point_pass='True') for arm in ARMS for metric, ref in GUARDS.items()]

    def choose(self):
        return select_round2(csv_text(self.points), csv_text(self.guards), RULE)

    def test_pareto_and_joint_wins_use_the_full_denominator(self):
        self.points[0]['target_pq'] = 7.25  # w=0.50 dominates this highest-count point.
        self.points[1].update(joint_wins=7000, supported_draws=7000, missing_crossings=3000)
        self.points[3].update(status='OUTSIDE_MEAN_CURVE', joint_wins=8800)
        result = self.choose()
        self.assertEqual(result['selected_w'], .75)
        self.assertFalse(result['points'][ARMS[0]]['pareto'])
        self.assertEqual(result['selection_basis'], 'PREFERRED')

    def test_unknown_guards_and_fallback_are_distinct_from_qualified_points(self):
        fad = next(g for g in self.guards if g['arm'] == ARMS[0] and g['metric'] == 'fad_clap')
        fad.update(status='MISSING', point_pass='')
        self.points[1]['dft0_mel_ssim'] = 0
        result = self.choose()
        self.assertEqual((result['selected_w'], result['pending_eligibility']), (.75, [ARMS[0]]))
        self.assertEqual(result['points'][ARMS[0]]['missing_guards'], ['fad_clap'])
        for g in self.guards:
            if g['metric'] == 'kl':
                g['point_pass'] = 'False'
        fallback = self.choose()
        self.assertEqual((fallback['selection_basis'], fallback['selected_w']), ('DESCRIPTIVE_FALLBACK', .25))
        self.assertEqual(fallback['points'][ARMS[0]]['failed_guards'], ['kl'])
        self.assertEqual(fallback['pending_eligibility'], [])

    def test_ties_use_distance_to_s_then_smaller_strength(self):
        for point in self.points:
            point['joint_wins'] = 8000
        self.points[0].update(target_pq=7.625, blend_mel_ssim=.015)
        self.assertEqual(self.choose()['selected_w'], .25)  # 0.25 and 0.50 are equidistant.
        self.points[1]['target_pq'] = 7.5625
        self.assertEqual(self.choose()['selected_w'], .50)

    def test_missing_point_is_distinct_from_four_unsupported_points(self):
        self.points[2]['status'] = 'INCOMPLETE_FOCUS'
        result = self.choose()
        self.assertIsNone(result['selected_arm'])
        self.assertEqual(result['incomplete_arms'], [ARMS[2]])
        for p in self.points:
            p['status'] = 'OUTSIDE_MEAN_CURVE'
        self.assertEqual(self.choose()['selection_basis'], 'NO_MEAN_SUPPORT')

    def test_attribute_guard_uses_the_locked_single_degradation_subset(self):
        metric = 'attr.xband.cosine_abs_error_after'
        guard = next(g for g in self.guards if g['arm'] == ARMS[0] and g['metric'] == metric)
        guard['mask'] = 'all_variants'
        result = self.choose()
        self.assertEqual(result['selected_w'], .50)
        self.assertEqual(result['pending_eligibility'], [ARMS[0]])
        self.assertEqual(result['points'][ARMS[0]]['missing_guards'], [metric])

    def test_different_family_or_draw_denominator_cannot_select_a_strength(self):
        self.points[0]['draws'] = 9000
        with self.assertRaisesRegex(ValueError, 'unconditional'):
            self.choose()
        for p in self.points:
            p['arm'] = p['arm'].replace('PLABELS_VSTEM_', '')
        with self.assertRaisesRegex(ValueError, 'registered prompt-vocal'):
            self.choose()

    def test_packaged_cpu_worker_reads_released_tables_and_registered_request(self):
        pin = pkg.C3_PROBE_STATS_PIN
        source = pin + ':outputs/lanes/c3/devfit32_v34/sc203-c3-synthetic/'
        tables = {source + 'operating_points.csv': csv_text(self.points),
                  source + 'operating_guards.csv': csv_text(self.guards)}
        git_output = subprocess.check_output

        def read_with_fixture(command, **options):
            if command[:2] == ['git', 'show'] and command[2] in tables:
                return tables[command[2]]
            return git_output(command, **options)

        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
            jobs = Path(tmp)
            args = SimpleNamespace(operating_release=(pin, 'sc203-c3-synthetic'), job_id='c2-v34-fixture',
                                   account='hngnguynqucc', timeout=600, claim_id='H-C1')
            guard = SimpleNamespace(c2_guard=lambda account, ref: None)
            with patch.object(pkg, 'JOBS', jobs), patch.dict(sys.modules, account_pool_c2=guard), \
                    patch.object(subprocess, 'check_output', side_effect=read_with_fixture):
                pkg.round2_selection(args)
            folder = jobs / args.job_id
            metadata = pkg.read_json(folder / 'kernel-metadata.json')
            self.assertTrue(metadata['is_private'])
            self.assertFalse(metadata['enable_gpu'] or metadata['enable_internet'] or metadata['kernel_sources'])
            subprocess.run([sys.executable, '-B', 'run.py'], cwd=folder, check=True)
            result = pkg.read_json(folder / 'round2-selection/result.json')
            self.assertEqual((result['c3_commit'], result['request_commit']), (pin, pkg.C2_PROMPT_VOCAL_RELEASE))
            self.assertEqual((result['status'], result['selected_w']), ('COMPLETE_ROUND2_SELECTION', .25))
