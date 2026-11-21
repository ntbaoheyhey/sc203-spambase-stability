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
