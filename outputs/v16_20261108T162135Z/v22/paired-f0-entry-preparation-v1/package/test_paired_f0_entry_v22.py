"""Synthetic integrity tests for explicit original-cache F0 bindings."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from paired_f0_entry_v22 import prepare_oracle_spec


class EntryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.inputs = self.root / 'input'
        self.owner = self.inputs / 'notebooks/lquangnhtt/sc203-full-cache/full-train-cache-owner'
        self.owner.mkdir(parents=True)
        self.sources = {'certified.py': 'b' * 64}
        self.manifest_sha = 'a' * 64
        cache = dict(status='VERIFIED_TRAIN_AUDIO_AND_EC', sources=570, samples=3990,
                     manifest_sha256=self.manifest_sha)
        bootstrap = dict(status='PASS_SYNTHETIC_PAIRED_F0_CONTRACTS', tests=39,
                         source_hashes=self.sources, target_account='lquangnhtt')
        cache_pin = self.original('cache.json', cache)
        bootstrap_pin = self.original('bootstrap.json', bootstrap)
        result = dict(status='PASS_COMPLETE_ORIGINAL_TRAIN_CACHE_CPU_AUDIT', sources=570,
            samples=3990, partitions=21, tests=39, complete_original_source_support=True,
            model_calls=0, metric_calls=0, scientific_training_steps=0,
            cache=dict(sha256=cache_pin['sha256']), source_hashes=self.sources)
        result_pin = self.original('result.json', result)
        model_files = {}
        for key in ('vae_config', 'vae_weights'):
            path = self.inputs / (key + '.bin')
            path.write_bytes(('synthetic ' + key).encode())
            model_files[key] = dict(name=path.name, bytes=path.stat().st_size,
                                    sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        feasibility = self.local('feasibility.json', dict(account='lquangnhtt'))
        oracle = dict(train_manifest=dict(sha256=self.manifest_sha), train_cache=cache_pin,
            runtime_bootstrap=bootstrap_pin, source_hashes=self.sources,
            execution_feasibility=feasibility,
            **{key:dict(path=key, sha256=value['sha256']) for key,value in model_files.items()})
        self.spec = dict(account='lquangnhtt', oracle=oracle, model_files=model_files,
            original_full_cache=dict(owner_ref='lquangnhtt/sc203-full-cache',
                result=result_pin, cache=cache_pin, bootstrap=bootstrap_pin))

    def local(self, name, value):
        path = self.root / name
        path.write_text(json.dumps(value))
        return dict(path=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest())

    def original(self, name, value):
        pin = self.local(name, value)
        (self.owner / name).write_bytes(Path(pin['path']).read_bytes())
        return pin

    def replace_original(self, key, mutate):
        value = json.loads(Path(self.spec['original_full_cache'][key]['path']).read_text())
        mutate(value)
        self.spec['original_full_cache'][key] = self.original(key + '.json', value)

    def test_exact_original_binding_and_no_mutation(self):
        before = copy.deepcopy(self.spec)
        resolved = prepare_oracle_spec(self.spec, self.inputs)
        self.assertEqual(self.spec, before)
        self.assertEqual(resolved['train_cache'], before['oracle']['train_cache'])
        self.assertTrue(Path(resolved['vae_weights']['path']).is_file())

    def test_changed_mounted_cache(self):
        (self.owner / 'cache.json').write_text('{}')
        with self.assertRaises(ValueError):
            prepare_oracle_spec(self.spec, self.inputs)

    def test_wrong_original_owner(self):
        self.spec['original_full_cache']['owner_ref'] = 'aajayagh/sc203-full-cache'
        with self.assertRaises(ValueError):
            prepare_oracle_spec(self.spec, self.inputs)

    def test_incomplete_support(self):
        self.replace_original('result', lambda r: r.update(sources=569))
        with self.assertRaises(ValueError):
            prepare_oracle_spec(self.spec, self.inputs)

    def test_wrong_manifest(self):
        self.spec['oracle']['train_manifest']['sha256'] = 'c' * 64
        with self.assertRaises(ValueError):
            prepare_oracle_spec(self.spec, self.inputs)

    def test_uncertified_sources(self):
        self.spec['oracle']['source_hashes'] = {'changed.py': 'd' * 64}
        with self.assertRaises(ValueError):
            prepare_oracle_spec(self.spec, self.inputs)

    def test_foreign_account_budget(self):
        self.spec['oracle']['execution_feasibility'] = self.local('changed-budget.json', dict(account='aajayagh'))
        with self.assertRaises(ValueError):
            prepare_oracle_spec(self.spec, self.inputs)

    def test_changed_frozen_model(self):
        (self.inputs / 'vae_weights.bin').write_bytes(b'changed')
        with self.assertRaises(ValueError):
            prepare_oracle_spec(self.spec, self.inputs)


if __name__ == '__main__':
    unittest.main()
