"""Synthetic original-owner integrity checks; never load models or real audio."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from paired_f0_owner_transport_v22 import stage_bound_metadata


class CompactTransportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.inputs = self.root / 'input'
        self.output = self.root / 'output'
        self.output.mkdir()
        self.cache_source = dict(account='lquangnhtt', source_hashes={},
            cache=dict(manifest=dict(path='manifest.json', sha256='a' * 64), partitions=[]),
            metadata_transport=[])
        for index in range(21):
            audio_owner = 'lquangnhtt/sc203-audio-' + str(index)
            ec_owner = 'lquangnhtt/sc203-ec-' + str(index)
            ap = self.mounted(audio_owner, 'train-audio/result.json', 'original/audio-' + str(index) + '.json')
            ep = self.mounted(ec_owner, 'train-ec/result.json', 'original/ec-' + str(index) + '.json')
            self.cache_source['cache']['partitions'].append(dict(io_spec=dict(
                owner_refs=dict(audio=audio_owner, ec=ec_owner), cache=dict(audio_result=ap), ec_result=ep)))
            self.cache_source['metadata_transport'].extend([
                dict(owner_ref=audio_owner, logical_name='train-audio/result.json', pin=ap),
                dict(owner_ref=ec_owner, logical_name='train-ec/result.json', pin=ep)])
            self.cache_source['source_hashes'].update({p['path']: p['sha256'] for p in (ap, ep)})
        original = dict(owner_ref='lquangnhtt/sc203-full-cache')
        for name in ('result', 'cache', 'bootstrap'):
            original[name] = self.mounted(original['owner_ref'], 'full-train-cache-owner/' + name + '.json',
                                           'original/full-' + name + '.json')
        self.spec = dict(account='lquangnhtt', original_full_cache=original,
            oracle=dict(source_hashes=copy.deepcopy(self.cache_source['source_hashes']),
                        train_manifest=copy.deepcopy(self.cache_source['cache']['manifest']),
                        train_cache=original['cache'], runtime_bootstrap=original['bootstrap']))
        self.save_source()

    def mounted(self, owner, logical, destination):
        path = self.inputs / 'notebooks' / owner / logical
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(dict(synthetic=True, owner=owner, logical=logical)))
        return dict(path=destination, sha256=hashlib.sha256(path.read_bytes()).hexdigest())

    def save_source(self):
        path = self.root / 'source.json'
        path.write_text(json.dumps(self.cache_source))
        self.spec['original_cache_inputs'] = dict(path=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest())

    def stage(self):
        return stage_bound_metadata(self.spec, self.inputs, self.output)

    def test_exact_original_bytes_and_reuse(self):
        value = self.stage()
        self.assertEqual((value['files'], value['created']), (45, 45))
        before = {p: p.stat().st_mtime_ns for p in self.output.rglob('*.json')}
        self.assertEqual(self.stage()['reused'], 45)
        self.assertEqual(before, {p: p.stat().st_mtime_ns for p in before})

    def test_wrong_owner_refuses_without_writes(self):
        self.spec['original_full_cache']['owner_ref'] = 'lquangnhtt/sc203-wrong'
        with self.assertRaises(ValueError):
            self.stage()
        self.assertEqual(list(self.output.rglob('*.json')), [])

    def test_missing_partition(self):
        self.cache_source['cache']['partitions'].pop()
        self.save_source()
        with self.assertRaises(ValueError):
            self.stage()

    def test_changed_certified_pin(self):
        self.spec['oracle']['source_hashes']['original/audio-0.json'] = 'b' * 64
        with self.assertRaises(ValueError):
            self.stage()

    def test_changed_mounted_result(self):
        (self.inputs / 'notebooks/lquangnhtt/sc203-audio-0/train-audio/result.json').write_text('{}')
        with self.assertRaises(ValueError):
            self.stage()

    def test_existing_conflict_preserved(self):
        path = self.output / 'original/full-cache.json'
        path.parent.mkdir()
        path.write_text('preserve this evidence')
        with self.assertRaises(ValueError):
            self.stage()
        self.assertEqual(path.read_text(), 'preserve this evidence')

    def test_mismatched_cache_or_manifest(self):
        self.spec['oracle']['train_cache'] = dict(path='different.json', sha256='c' * 64)
        with self.assertRaises(ValueError):
            self.stage()
        self.spec['oracle']['train_cache'] = self.spec['original_full_cache']['cache']
        self.spec['oracle']['train_manifest']['sha256'] = 'd' * 64
        with self.assertRaises(ValueError):
            self.stage()


if __name__ == '__main__':
    unittest.main()
