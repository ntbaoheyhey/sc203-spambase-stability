"""Exercise the private worker packager in a temporary directory outside the live job queue."""
import ast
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
from unittest.mock import Mock, patch

with patch.object(sys, 'path', [str(Path(__file__).resolve().parents[3] / 'scripts/lanes/c2'), *sys.path]):
    import package_v34 as pkg


class RoundTwoPackages(unittest.TestCase):
    def setUp(self):
        storage = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(storage.cleanup)
        self.jobs = Path(storage.name)
        for name in ('c2-iad-e3-r1', 'c2-v34-round2-smoke-r1', 'c2-v34-iads-train-r2'):
            (self.jobs/name).symlink_to(pkg.JOBS/name, target_is_directory=True)
        guard = SimpleNamespace(c2_guard=Mock())
        for replacement in (patch.object(pkg, 'JOBS', self.jobs), patch.dict(sys.modules, account_pool_c2=guard)):
            replacement.start()
            self.addCleanup(replacement.stop)

    def training(self, variant, job, resume_job=None):
        args = SimpleNamespace(task='train-round2' if variant else 'train-s', variant=variant,
            job_id=job, account='doanemily', claim_id='C1b', timeout=1800, resume_job=resume_job)
        pkg.train_adapter(args)
        return self.package(job)

    def package(self, job):
        folder = self.jobs/job
        source = (folder/'run.py').read_text()
        _, spec = pkg.read_spec(source)
        functions = {n.name for n in ast.parse(source).body if isinstance(n, ast.FunctionDef)}
        return spec, pkg.read_json(folder/'kernel-metadata.json'), functions

    def result(self, job, spec, status, step):
        folder = self.jobs/job/'collected/iad-train'
        folder.mkdir(parents=True)
        modes = pkg.ROUND2_VARIANTS[spec['round2_variant']]
        data = dict(status=status, step=step, sources=147, x_source='x', no_x=False, latent_source='sonic',
            checkpoint_sha256='a'*64, architecture=dict(trainable_parameters=spec['trainable_parameters'],
                                                       prompt_mode=modes[0], vocal_mode=modes[1]))
        (folder/'result.json').write_text(json.dumps(data))

    def test_three_matched_variants_reach_the_full_render_entry(self):
        for variant, modes in pkg.ROUND2_VARIANTS.items():
            with self.subTest(variant=variant):
                job = 'train-' + variant
                spec, mounts, functions = self.training(variant, job)
                recipe = spec['recipe']
                self.assertEqual((recipe['prompt_mode'], recipe['vocal_mode']), modes)
                self.assertEqual((recipe['steps'], recipe['require_sources'], recipe['seed']), (2000, 147, 20333))
                self.assertEqual(spec['trainable_parameters'], 459812)
                uses_stem = modes[1] == 'stem'
                self.assertEqual('install_vocal_runtime' in functions, uses_stem)
                self.assertEqual(bool(mounts['dataset_sources']), uses_stem)
                self.result(job, spec, 'COMPLETE', 2000)

                render_job = 'render-' + variant
                pkg.expand_render(SimpleNamespace(job_id=render_job, account='doanemily', claim_id='C1b',
                    timeout=1800, render_devices=2, x_source='x', training_job=job, resume_job=None))
                render, inputs, code = self.package(render_job)
                self.assertEqual(render['training']['checkpoint_sha256'], 'a'*64)
                self.assertEqual(render['code_commit'], spec['code_commit'])
                self.assertIn(spec['kernel_ref'], inputs['kernel_sources'])
                self.assertEqual(render.get('separator'), spec.get('separator'))
                self.assertEqual('install_vocal_runtime' in code, uses_stem)
                self.assertEqual(sum(len(g['row_ids']) for g in render['segments']), 224)
                self.assertEqual(sum(g['n_sources'] for g in render['segments']), 32)

    def test_resume_binds_variant_and_the_previous_checkpoint(self):
        first, _, _ = self.training('no-prompt', 'first')
        self.result('first', first, 'RESUME_REQUIRED', 1500)
        resumed, inputs, _ = self.training('no-prompt', 'continued', 'first')
        self.assertEqual(resumed['resume'], dict(kernel_ref=first['kernel_ref'], checkpoint_sha256='a'*64))
        self.assertIn(first['kernel_ref'], inputs['kernel_sources'])
        self.assertEqual(resumed['recipe'], first['recipe'])
        with self.assertRaises(ValueError):
            self.training('prompt-vocal', 'wrong', 'first')

    def test_released_iad_s_resume_keeps_its_source_and_recipe(self):
        spec, inputs, functions = self.training(None, 'continued-s', 'c2-v34-iads-train-r2')
        self.assertEqual(spec['recipe']['x_source'], 's_reencode')
        self.assertNotIn('separator', spec)
        self.assertNotIn('install_vocal_runtime', functions)
        self.assertIn('doanemily/sc203-c2-v34-iads-train-r2', inputs['kernel_sources'])

    def test_xband_job_uses_only_complete_controls_and_their_available_visqol(self):
        pin = '2c3ad082ea8d3a8c28e7e04d56604cad3c6553c4'
        source = 'sc203-c3-xband-fixture'
        key = pin + ':outputs/lanes/c3/devfit32_v34/' + source + '/round_two_xband_variants.csv'
        body = io.StringIO()
        writer = csv.writer(body)
        writer.writerow(['arm', 'row_id', 'pq', 'mel_ssim', 'mmsnr', 'visqol', 'attr.xband.cosine_abs_error_after'])
        for family in ('IAD_SONIC', 'IAD_PLABELS_VSTEM_SONIC', 'IAD_PNULL_VSTEM_SONIC', 'IAD_PLABELS_VNULL_SONIC'):
            for w in (0, 250, 500, 750, 1000):
                for i in range(9):
                    quality = 1 if family == 'IAD_SONIC' or not w else ''
                    mel = '' if family == 'IAD_PLABELS_VNULL_SONIC' and w == 500 and i == 8 else 1
                    writer.writerow([f'{family}_w{w:04d}', i, 1, mel, 1, quality, .01])
        check_output = subprocess.check_output

        def read_fixture(command, **options):
            if command == ['git', 'show', key]:
                return body.getvalue()
            return check_output(command, **options)

        args = SimpleNamespace(job_id='c2-v34-xband-test', operating_release=(pin, source), account='vientaifjs',
                               timeout=600, claim_id='H-C1')
        with patch.object(subprocess, 'check_output', side_effect=read_fixture):
            pkg.round2_xband(args)
        spec, meta, functions = self.package(args.job_id)
        self.assertIn('main_round2_xband', functions)
        self.assertFalse(meta['enable_gpu'] or meta['enable_internet'])
        self.assertEqual(spec['unavailable_controls'], ['no_vocal'])
        self.assertEqual({c['name']: c['visqol'] for c in spec['comparisons']},
                         {'full_vs_e3': False, 'full_vs_no_prompt': False,
                          'full_vs_blend16': False, 'e3_vs_blend16': True})

        # The ablation has all nine xband variants but is missing one FOCUS SNR source.
        panel_table = io.StringIO()
        panel_writer = csv.writer(panel_table)
        panel_writer.writerow(['scope', 'source_id', 'arm', 'metric', 'n_variants', 'n_eligible', 'complete', 'value'])
        for scope, n, pairs in [('DEV_FIT32', 32, 7), ('FOCUS_union', 28, 5)]:
            for i in range(n):
                for family in ('IAD_SONIC', 'IAD_PLABELS_VSTEM_SONIC', 'IAD_PNULL_VSTEM_SONIC'):
                    for w in (0, 250, 500, 750, 1000):
                        for metric in ('pq', 'mel_ssim', 'mmsnr'):
                            complete = (scope, i, family, w, metric) != ('FOCUS_union', 27, 'IAD_PNULL_VSTEM_SONIC', 500, 'mmsnr')
                            panel_writer.writerow([scope, i, f'{family}_w{w:04d}', metric, pairs if complete else 0,
                                                   pairs, complete, 1 if complete else ''])
        panel_key = key.replace('round_two_xband_variants.csv', 'round_two_source_arm_metric.csv')

        def read_panel_fixture(command, **options):
            if command == ['git', 'show', panel_key]:
                return panel_table.getvalue()
            return read_fixture(command, **options)

        args.job_id = 'c2-v34-xband-panel-test'
        with patch.object(subprocess, 'check_output', side_effect=read_panel_fixture):
            pkg.round2_xband(args, panel=True)
        spec, meta, functions = self.package(args.job_id)
        self.assertIn('main_round2_xband_panel', functions)
        self.assertFalse(meta['enable_gpu'] or meta['enable_internet'])
        self.assertEqual([c['name'] for c in spec['comparisons']], ['full_vs_e3'])
        self.assertEqual(spec['unavailable_controls'], ['no_prompt', 'no_vocal'])

    @unittest.skipUnless(importlib.util.find_spec('numpy'), 'The probe worker uses NumPy')
    def test_cpu_worker_pairs_three_completed_train_results_offline(self):
        jobs = []
        for arm, (variant, modes) in enumerate(pkg.ROUND2_VARIANTS.items(), 1):
            job = 'c2-train-' + variant
            jobs.append(job)
            folder = self.jobs / job
            output = folder / 'collected/iad-train'
            output.mkdir(parents=True)
            pkg.write_json(folder / 'manifest.json', dict(kernel_ref='owner/' + job, data_scope='POOL_TRAIN',
                                                           result_path='iad-train/result.json'))
            recipe = dict(seed=20333, probe_sources=8, manifest_sha256='manifest', latent_contract_sha256='latents',
                          loss='reconstruction', lr=.001, frames=16, halo_frames=2, accumulation=4)
            pkg.write_json(output / 'recipe.json', recipe)
            rows = [dict(source_id=str(i), variant_id=str(i), chunk_index=0, start_sample=i, frames=16,
                         loss=arm, wave_l1=arm / 4, mrstft=arm * 3 / 4) for i in range(8)]
            result = dict(status='COMPLETE', step=2000, sources=147, x_source='x', no_x=False,
                          latent_source='sonic', checkpoint_sha256=str(arm) * 64,
                          architecture=dict(trainable_parameters=459812, prompt_mode=modes[0], vocal_mode=modes[1]),
                          fixed_probe_before=dict(rows=rows), fixed_probe_after=dict(rows=list(reversed(rows))))
            pkg.write_json(output / 'result.json', result)
        args = SimpleNamespace(job_id='c2-v34-round2-probes-test', account='doanemily', claim_id='H-C1',
                               timeout=600, probe_jobs=jobs)
        no_prompt = self.jobs / jobs[1] / 'collected/iad-train/result.json'
        saved = pkg.read_json(no_prompt)
        pkg.write_json(no_prompt, dict(saved, status='RESUME_REQUIRED', step=1978))
        with self.assertRaisesRegex(ValueError, 'completed 2,000-step no-prompt'):
            pkg.round2_probes(args)
        self.assertFalse((self.jobs / args.job_id).exists())
        pkg.write_json(no_prompt, saved)
        pkg.round2_probes(args)
        folder = self.jobs / args.job_id
        meta = pkg.read_json(folder / 'kernel-metadata.json')
        self.assertTrue(meta['is_private'])
        self.assertFalse(meta['enable_gpu'] or meta['enable_internet'] or meta['kernel_sources'] or meta['dataset_sources'])
        subprocess.run([sys.executable, '-B', folder / 'run.py'], cwd=folder, check=True)
        manifest = pkg.read_json(folder / 'manifest.json')
        measured = pkg.read_json(folder / manifest['result_path'])
        self.assertEqual(measured['full_minus_control_loss'], {'no-prompt': -1, 'no-vocal': -2})
        self.assertEqual(measured['n_sources'], 8)
        with (folder / 'round2-train-probes/paired_train_probes.csv').open(newline='') as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual({(row['reference'], row['metric']) for row in rows},
                         {(ref, metric) for ref in ('no-prompt', 'no-vocal') for metric in ('loss', 'wave_l1', 'mrstft')})
        self.assertTrue(all((row['n_windows'], row['draws']) == ('8', '10000') for row in rows))
