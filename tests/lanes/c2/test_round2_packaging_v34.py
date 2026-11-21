"""Exercise the private worker packager in a temporary directory outside the live job queue."""
import ast
import json
from pathlib import Path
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
