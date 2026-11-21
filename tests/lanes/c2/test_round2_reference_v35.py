"""Check fixed-strength and matched-PQ contrasts against a synthetic two-root E3 curve."""
import csv
import importlib.util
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


def synthetic_table():
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(['scope', 'source_id', 'arm', 'metric', 'n_variants', 'n_eligible', 'complete', 'value'])
    for scope, n, pairs_per_source in [('DEV_FIT32', 32, 7), ('FOCUS_union', 28, 5), ('vocal_panel', 17, 7)]:
        for sid in range(n):
            arms = [('IAD_SONIC_w%04d' % w, pq, w / 1000, 1 - w / 1000)
                    for w, pq in zip((0, 250, 500, 750, 1000), (6, 7, 8, 7, 6))]
            arms.append(('IAD_PLABELS_VSTEM_SONIC_w0500', 12 if scope == 'vocal_panel' else 7, .9, .9))
            for arm, pq, mel, snr in arms:
                for metric, value in [('pq', pq), ('mel_ssim', mel), ('mmsnr', snr), ('visqol', None)]:
                    complete = value is not None
                    writer.writerow([scope, str(sid), arm, metric, pairs_per_source if complete else 0,
                                     pairs_per_source, complete, value if complete else ''])
    return stream.getvalue()


class FrozenReferenceComparison(unittest.TestCase):
    @unittest.skipUnless(importlib.util.find_spec('numpy'), 'The numerical worker uses NumPy')
    def test_packaged_job_keeps_pairing_roots_and_missing_support(self):
        pin = '2c3ad082ea8d3a8c28e7e04d56604cad3c6553c4'
        job = 'sc203-c3-synthetic'
        key = pin + ':outputs/lanes/c3/devfit32_v34/' + job + '/round_two_source_arm_metric.csv'
        git_output = subprocess.check_output

        def read_with_fixture(command, **options):
            if command == ['git', 'show', key]:
                return synthetic_table()
            return git_output(command, **options)

        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
            jobs = Path(tmp)
            args = SimpleNamespace(operating_release=(pin, job), job_id='c2-v34-reference-fixture',
                                   account='vientaifjs', claim_id='H-C1', timeout=600)
            guard = SimpleNamespace(c2_guard=lambda account, ref: None)
            with patch.object(pkg, 'JOBS', jobs), patch.dict(sys.modules, account_pool_c2=guard), \
                    patch.object(subprocess, 'check_output', side_effect=read_with_fixture):
                pkg.round2_reference(args)
            folder = jobs / args.job_id
            meta = pkg.read_json(folder / 'kernel-metadata.json')
            self.assertTrue(meta['is_private'])
            self.assertFalse(meta['enable_gpu'] or meta['enable_internet'] or meta['kernel_sources'])
            subprocess.run([sys.executable, '-B', 'run.py'], cwd=folder, check=True)
            result = json.loads((folder / 'round2-e3-reference/result.json').read_text())
            self.assertEqual(result['freeze_commit'], pkg.C2_ROUND2_FREEZE)
            focus = result['panels']['FOCUS_union']
            frozen, same = (focus['direct'][key]['metrics'] for key in ('frozen_e3', 'same_w_e3'))
            self.assertAlmostEqual(frozen['mel_ssim']['delta'], .65)
            self.assertAlmostEqual(same['mel_ssim']['lo'], .4)
            self.assertEqual(same['pq']['delta'], -1.)
            self.assertEqual(same['visqol']['status'], 'INCOMPLETE')
            self.assertEqual(focus['matched_e3']['mean_crossings_e3_w'], [[.25, .25], [.75, .75]])
            self.assertEqual(focus['matched_e3']['joint_fidelity_wins'], 10000)
            for metric in ('mel_ssim', 'mmsnr'):
                self.assertAlmostEqual(focus['matched_e3'][metric]['delta'], .15)
                self.assertAlmostEqual(focus['matched_e3'][metric]['conditional_hi'], .15)
            missing = result['panels']['vocal_panel']['matched_e3']
            self.assertEqual((missing['supported_draws'], missing['missing_crossings']), (0, 10000))
            self.assertIsNone(missing['mmsnr']['delta'])
            self.assertIsNone(missing['mmsnr']['conditional_lo'])

    @unittest.skipUnless(importlib.util.find_spec('numpy'), 'The numerical worker uses NumPy')
    def test_source_pairs_use_the_panel_roots_and_a_separately_released_control(self):
        reader = csv.DictReader(io.StringIO(synthetic_table()))
        streams = {kind: io.StringIO() for kind in ('target', 'control')}
        writers = {k: csv.DictWriter(stream, fieldnames=reader.fieldnames) for k, stream in streams.items()}
        for writer in writers.values():
            writer.writeheader()
        for row in reader:
            if row['arm'].startswith('IAD_SONIC_'):
                if (row['scope'], row['source_id'], row['arm'], row['metric']) == (
                        'DEV_FIT32', '3', 'IAD_SONIC_w0500', 'mmsnr'):
                    row.update(value='', n_variants=6, complete=False)
                row['arm'] = row['arm'].replace('IAD_SONIC', 'IAD_PLABELS_VNULL_SONIC')
                writers['control'].writerow(row)
            else:
                if row['source_id'] == '0' and row['metric'] in ('mel_ssim', 'mmsnr'):
                    row['value'] = '.1'
                writers['target'].writerow(row)

        pin = '2c3ad082ea8d3a8c28e7e04d56604cad3c6553c4'
        job = 'sc203-c3-no-vocal-fixture'
        git_output = subprocess.check_output

        def read_fixture(command, **options):
            if command[:2] == ['git', 'show'] and command[2].endswith('/round_two_source_arm_metric.csv'):
                return streams['control' if job in command[2] else 'target'].getvalue()
            return git_output(command, **options)

        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as tmp:
            jobs = Path(tmp)
            args = SimpleNamespace(operating_release=(pin, job), job_id='c2-v34-source-pair-fixture',
                                   account='vientaifjs', claim_id='H-C2', timeout=600)
            guard = SimpleNamespace(c2_guard=lambda account, ref: None)
            with patch.object(pkg, 'JOBS', jobs), patch.dict(sys.modules, account_pool_c2=guard), \
                    patch.object(subprocess, 'check_output', side_effect=read_fixture):
                with self.assertRaisesRegex(ValueError, 'no-prompt score release lacks'):
                    pkg.round2_reference(args, control='no-prompt')
                pkg.round2_reference(args, control='no-vocal')
            folder = jobs / args.job_id
            subprocess.run([sys.executable, '-B', 'run.py'], cwd=folder, check=True)
            output = folder / 'round2-source-pairs'
            result = json.loads((output / 'result.json').read_text())
            self.assertEqual(result['control'], 'no-vocal')
            self.assertEqual(result['focus_both_higher_sources'], {'same_w': 27, 'matched_panel_pq': 27})
            partial = result['panels']['DEV_FIT32']
            self.assertEqual((result['n_sources'], result['n_pairs']), (31, 217))
            self.assertEqual(partial['same_w']['mmsnr']['status'], 'INCOMPLETE')
            self.assertIsNone(partial['same_w']['mmsnr']['delta'])
            self.assertEqual(partial['matched_panel_pq']['status'], 'INCOMPLETE_CONTROL_GRID')
            self.assertEqual(partial['matched_panel_pq']['complete_grid_sources'], 31)
            missing = result['panels']['vocal_panel']['matched_panel_pq']
            self.assertEqual((missing['supported_draws'], missing['evaluated_sources']), (0, 0))
            self.assertIsNone(missing['both_higher_sources'])
            with (output / 'paired_sources.csv').open() as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows), 2 * (32 + 28 + 17))
            first = next(r for r in rows if (r['scope'], r['comparison'], r['source_id']) ==
                         ('FOCUS_union', 'matched_panel_pq', '0'))
            self.assertEqual((first['control_w_mel_ssim'], first['control_w_mmsnr']), ('0.75', '0.25'))
            self.assertAlmostEqual(float(first['delta_mel_ssim']), -.65)
            self.assertAlmostEqual(float(first['delta_mmsnr']), -.65)
            self.assertTrue(all(r['delta_mel_ssim'] == r['delta_mmsnr'] == '' for r in rows
                                if r['scope'] == 'vocal_panel' and r['comparison'] == 'matched_panel_pq'))
