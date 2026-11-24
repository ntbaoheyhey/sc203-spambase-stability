"""Synthetic seal/ownership boundaries; no models, audio, or metric calls."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import blend_sparse_cache_v22 as module


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, sort_keys=True) + '\n')
    return dict(path=str(path), sha256=module.sha256_file(path), bytes=path.stat().st_size)


class SparseCacheTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.base = self.owner('base', ['old'], [])
        self.blend = self.owner('blend', ['new'], [self.base])

    def owner(self, name, request_ids, inherited, override_new=None):
        root = self.root / name / 'collected'
        scope = root / ('blend-frontier-scored' if inherited else 'fgd-baseline-scored')
        files, new = [], {}
        for request_id in request_ids:
            request = dict(example=request_id, runtime='pinned')
            key = 'metrics/' + hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()
            files.append(put(root / key / 'intent.json', request))
            result_pin = put(root / key / 'result.json', dict(request=request, value=1.0))
            files.append(result_pin)
            files.append(put(root / key / 'complete.json', dict(result_sha256=result_pin['sha256'])))
            new[key] = result_pin['sha256']
        previous = {}
        reused = []
        for source in inherited:
            _, seals, _ = module.verified_cache_root(source)
            previous.update(seals)
            reused.append(dict(collection=source['collection'], requests=len(seals)))
        if override_new is not None:
            new = override_new
        audit = dict(status='PASS', new_request_results=new, new_requests=len(new),
            imported_requests=len(previous), sealed_requests=len(previous) + len(new),
            pending_intents=0, changed_imported_results=0)
        audit_pin = put(scope / 'metric-audit.json', audit)
        lock_pin = put(scope / 'run-lock.json', dict(metric_binding='pinned',
            visqol={'build': 'fixed'}, manifest_sha256='train-dev-manifest'))
        result_pin = put(scope / 'result.json', dict(
            status='COMPLETE_FIXED_TRAIN_DEV_BLEND_FRONTIER' if inherited else 'COMPLETE_FIXED_TRAIN_DEV_BASELINES',
            metric_audit_sha256=audit_pin['sha256'], official_split='train', role='fgd-dev',
            manifest_sha256='train-dev-manifest', selection=False, fresh_test_accessed=False))
        files += [audit_pin, lock_pin, result_pin]
        collection = dict(status='COMPLETE', metadata_only=True, files=files)
        if inherited:
            collection.update(reused_original_collections=reused, imported_requests=len(previous),
                              new_requests=len(new))
        collection_pin = put(root.parent / 'metadata-collection.json', collection)
        return {key: {k: v for k, v in value.items() if k != 'bytes'} for key, value in
            dict(collection=collection_pin, result=result_pin, run_lock=lock_pin, metric_audit=audit_pin).items()}

    def rewrite_collection(self, owner, change):
        path = Path(owner['collection']['path'])
        value = json.loads(path.read_text())
        change(value)
        pin = put(path, value)
        owner['collection'] = dict(path=pin['path'], sha256=pin['sha256'])

    def test_full_and_sparse_support(self):
        self.assertEqual(len(module.verified_cache_root(self.base)[1]), 1)
        self.assertEqual(len(module.verified_cache_root(self.blend)[1]), 2)

    def test_import_once_and_unchanged_reuse(self):
        target = self.root / 'imported'
        seals, _ = module.import_verified_cache(self.blend, target)
        before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in target.rglob('*.json')}
        self.assertEqual(len(before), 6)
        module.import_verified_cache(self.blend, target)
        self.assertEqual(before, {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in before})
        self.assertEqual(len(seals), 2)

    def test_changed_original_import_refused(self):
        Path(self.base['metric_audit']['path']).write_text('{}\n')
        with self.assertRaises(ValueError):
            module.verified_cache_root(self.blend)

    def test_missing_new_seal_refused(self):
        Path(next(iter((self.root / 'blend/collected/metrics').iterdir())) / 'complete.json').unlink()
        with self.assertRaises((ValueError, FileNotFoundError)):
            module.verified_cache_root(self.blend)

    def test_missing_import_count_refused(self):
        self.rewrite_collection(self.blend, lambda value: value.update(reused_original_collections=[]))
        with self.assertRaises(ValueError):
            module.verified_cache_root(self.blend)

    def test_duplicate_import_refused(self):
        self.rewrite_collection(self.blend, lambda value: value['reused_original_collections'].append(
            copy.deepcopy(value['reused_original_collections'][0])))
        with self.assertRaises(ValueError):
            module.verified_cache_root(self.blend)

    def test_conflict_preserved_before_writes(self):
        destination = self.root / 'conflict'
        key = next(iter(module.verified_cache_root(self.base)[1]))
        conflict = destination / key / 'result.json'
        conflict.parent.mkdir(parents=True)
        conflict.write_bytes(b'preserve existing evidence')
        with self.assertRaises(ValueError):
            module.import_verified_cache(self.blend, destination)
        self.assertEqual(conflict.read_bytes(), b'preserve existing evidence')
        self.assertEqual(list(destination.rglob('*.json')), [conflict])

    def test_owned_request_cannot_repeat_import(self):
        duplicate = self.owner('duplicate', ['old'], [self.base])
        with self.assertRaises(ValueError):
            module.verified_cache_root(duplicate)

    def test_recursive_inheritance_deduplicates_identical_seals(self):
        third = self.owner('third', ['third'], [self.base, self.blend])
        self.assertEqual(len(module.verified_cache_root(third)[1]), 3)

    def test_cycle_guard(self):
        identity = tuple(self.blend['collection'][k] for k in ('path', 'sha256'))
        with self.assertRaises(ValueError):
            module._verify(self.blend, (identity,))

    def test_incomplete_original_import_is_preserved_and_not_used(self):
        original_root, seals, _ = module.verified_cache_root(self.base)
        key = next(iter(seals))
        partial = self.root / 'blend/collected' / key / 'intent.json'
        partial.parent.mkdir(parents=True)
        partial.write_bytes((original_root / key / 'intent.json').read_bytes())
        before = partial.read_bytes(), partial.stat().st_mtime_ns
        destination = self.root / 'complete-output'
        combined, _ = module.import_verified_cache(self.blend, destination)
        self.assertEqual(len(combined), 2)
        self.assertTrue((destination / key / 'complete.json').is_file())
        self.assertFalse((partial.parent / 'complete.json').exists())
        self.assertEqual(before, (partial.read_bytes(), partial.stat().st_mtime_ns))

    def test_conflicting_unused_import_is_refused(self):
        _, seals, _ = module.verified_cache_root(self.base)
        key = next(iter(seals))
        path = self.root / 'blend/collected' / key / 'intent.json'
        path.parent.mkdir(parents=True)
        path.write_bytes(b'conflicting unused bytes')
        with self.assertRaises(ValueError):
            module.verified_cache_root(self.blend)
        self.assertEqual(path.read_bytes(), b'conflicting unused bytes')


if __name__ == '__main__':
    unittest.main(verbosity=2)
