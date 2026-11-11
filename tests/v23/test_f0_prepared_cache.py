"""Synthetic transport, immutable reuse and exact sampler contracts on Kaggle."""
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import tarfile
import tempfile
import unittest

import numpy as np

from sonic_panel.f0_prepared_cache import PreparedF0Windows, sha, unpack_verified_cache
from sonic_panel.paired_decoder_training import window_schedule


class CacheContracts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.original = Path.cwd()
        os.chdir(self.tmp.name)
        self.addCleanup(os.chdir, self.original)

    def write_json(self, name, value):
        path = Path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, sort_keys=True) + '\n')
        return path

    def archive(self, entries=None, package_changes=None):
        entries = entries or {'manifest.json': b'{}', 'sigma.json': b'{"sigma":1}'}
        pins = [dict(path=name, size=len(data), sha256=hashlib.sha256(data).hexdigest())
                for name, data in entries.items()]
        with tarfile.open('prepared-f0.bin', 'w') as tar:
            for name, data in entries.items():
                info = tarfile.TarInfo(name); info.size = len(data)
                tar.addfile(info, io.BytesIO(data))
        package = dict(status='VERIFIED_ORIGINAL_F0_ARCHIVE', official_split='train',
                       model_calls=0, metric_calls=0, files=pins,
                       archive=dict(name='prepared-f0.bin', size=Path('prepared-f0.bin').stat().st_size,
                                    sha256=sha('prepared-f0.bin')))
        package.update(package_changes or {})
        self.write_json('package.json', package)
        return package

    def unpack(self):
        return unpack_verified_cache('prepared-f0.bin', 'package.json', sha('package.json'), 'cache')

    def window_fixture(self):
        root = Path('windows'); root.mkdir()
        rows = [dict(id=f'{s}_deg{i}', source_id=str(s), role='fgd-train', official_split='train')
                for s in range(570) for i in range(1, 8)]
        source = self.write_json('train.json', dict(role='fgd-train', sources=570, rows=rows))
        sigma = self.write_json(root / 'sigma.json', dict(sigma=0.5))
        cfg = dict(seed=20261111, max_steps=77, batch_size=4, latent_window=64, dtype='float32')
        records = []
        for step in range(1, 78):
            for index, chosen in enumerate(window_schedule(rows, cfg['seed'], step, 4, 645, 64)):
                identity = dict(step=step, index=index, **chosen,
                                audio_bounds=[chosen['offset'] * 2048, (chosen['offset'] + 64) * 2048])
                files = {}
                for kind in ('X', 'C', 'EC'):
                    # The single load test materializes only its one exact window.
                    path = root / f'{step}-{index}-{kind}.npy'
                    if step == 1 and index == 0:
                        shape = (64, 64) if kind == 'EC' else (2, 64 * 2048)
                        value = np.zeros(shape, dtype=np.float32)
                        np.save(path, value, allow_pickle=False)
                        header = json.dumps(dict(shape=list(value.shape), dtype='float32'), sort_keys=True).encode()
                        identity[kind] = hashlib.sha256(header + b'\n' + value.tobytes()).hexdigest()
                        files[kind] = dict(path=path.name, size=path.stat().st_size, sha256=sha(path))
                    else:
                        identity[kind] = '0' * 64
                        files[kind] = dict(path=path.name, size=0, sha256='0' * 64)
                records.append(dict(identity=identity, files=files))
        bindings = dict(original_manifest=dict(path=str(source), sha256=sha(source)),
                        original_cache=dict(path='original-cache.json', sha256='a' * 64),
                        sigma=dict(path='original-sigma.json', sha256=sha(sigma)), training=cfg)
        manifest = dict(status='PREPARED_EXACT_F0_WINDOWS_AND_ORIGINAL_EC', official_split='train',
                        model_calls=0, metric_calls=0, new_encodings=0, **bindings,
                        window_records=records,
                        full_ec=[dict(source_id=str(i), path=f'full-EC/{i}.npy') for i in range(570)])
        self.write_json(root / 'manifest.json', manifest)
        replay = dict(status='PASS_EXACT_ORIGINAL_F0_SAMPLER_REPLAY', tests=9, violations=[], hop=2048,
                      seed=20261111, arms={a: dict(steps=77, windows=308, trace_sha256='b'*64) for a in ('FGD', 'DFT')},
                      prepared_manifest=dict(sha256=sha(root / 'manifest.json')))
        self.write_json('replay.json', replay)
        options = dict(prepared_manifest_sha256=sha(root / 'manifest.json'), replay_path='replay.json',
                       replay_sha256=sha('replay.json'), bindings=bindings, train_manifest_path='train.json')
        return root, manifest, replay, options

    def test_verified_archive_and_byte_identical_reuse(self):
        self.archive()
        first = self.unpack()
        before = {p: p.stat().st_mtime_ns for p in Path('cache').rglob('*') if p.is_file()}
        self.assertEqual(first['status'], 'PASS_PREPARED_F0_MOUNT')
        self.assertEqual(first, self.unpack())
        self.assertEqual(before, {p: p.stat().st_mtime_ns for p in before})

    def test_unbound_or_corrupt_archive_refuses_before_write(self):
        self.archive()
        with self.assertRaises(ValueError):
            unpack_verified_cache('prepared-f0.bin', 'package.json', '0' * 64, 'cache')
        with Path('prepared-f0.bin').open('ab') as stream:
            stream.write(b'corrupt')
        with self.assertRaises(ValueError): self.unpack()
        self.assertFalse(Path('cache').exists())

    def test_changed_or_partial_destination_is_preserved(self):
        self.archive()
        Path('cache').mkdir(); Path('cache/partial').write_bytes(b'evidence')
        with self.assertRaises(ValueError): self.unpack()
        self.assertEqual(Path('cache/partial').read_bytes(), b'evidence')

    def test_changed_verified_member_refuses_reuse(self):
        self.archive(); self.unpack()
        Path('cache/sigma.json').write_bytes(b'corrupt')
        with self.assertRaises(ValueError): self.unpack()
        self.assertEqual(Path('cache/sigma.json').read_bytes(), b'corrupt')

    def test_nontrain_duplicate_and_traversal_refuse(self):
        self.archive(package_changes={'official_split': 'test'})
        with self.assertRaises(ValueError): self.unpack()
        package = self.archive()
        package['files'].append(copy.deepcopy(package['files'][0]))
        self.write_json('package.json', package)
        with self.assertRaises(ValueError): self.unpack()
        self.archive({'manifest.json': b'{}', 'sigma.json': b'{}', '../escape': b'bad'})
        with self.assertRaises(ValueError): self.unpack()
        self.assertFalse(Path('cache').exists())

    def test_tar_link_refuses_before_extraction(self):
        package = self.archive()
        with tarfile.open('prepared-f0.bin', 'w') as tar:
            info = tarfile.TarInfo('manifest.json'); info.type = tarfile.SYMTYPE; info.linkname = '../escape'
            tar.addfile(info)
            info = tarfile.TarInfo('sigma.json'); data = b'{"sigma":1}'; info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
        package['archive'].update(sha256=sha('prepared-f0.bin'), size=Path('prepared-f0.bin').stat().st_size)
        self.write_json('package.json', package)
        with self.assertRaises(ValueError): self.unpack()
        self.assertFalse(Path('cache').exists())

    def test_exact_window_load_rejects_f1_resampling_and_corruption(self):
        root, manifest, replay, options = self.window_fixture()
        windows = PreparedF0Windows(root, **options)
        x, c, z = windows.load(1, 0)
        self.assertEqual(x.shape, (2, 131072)); self.assertEqual(z.shape, (64, 64))
        for step, index in ((78, 0), (1, 4), (True, 0)):
            with self.assertRaises(ValueError): windows.load(step, index)
        Path(root / manifest['window_records'][0]['files']['X']['path']).write_bytes(b'changed')
        with self.assertRaises(ValueError): windows.load(1, 0)

    def test_replay_and_source_hash_changes_refuse(self):
        root, manifest, replay, options = self.window_fixture()
        Path('train.json').write_text('{}')
        with self.assertRaises(ValueError): PreparedF0Windows(root, **options)
        with self.assertRaises(ValueError):
            PreparedF0Windows(root, **dict(options, replay_sha256='0' * 64))

    def test_wrong_coordinates_are_not_silently_accepted(self):
        root, manifest, replay, options = self.window_fixture()
        item = manifest['window_records'][0]['identity']
        item['sample_id'] = 'other-source'
        self.write_json(root / 'manifest.json', manifest)
        replay['prepared_manifest']['sha256'] = sha(root / 'manifest.json')
        self.write_json('replay.json', replay)
        options.update(prepared_manifest_sha256=sha(root / 'manifest.json'), replay_sha256=sha('replay.json'))
        windows = PreparedF0Windows(root, **options)
        with self.assertRaises(ValueError): windows.load(1, 0)

    def test_root_stop_prevents_cache_use(self):
        self.archive(); Path('STOP').touch()
        with self.assertRaises(ValueError): self.unpack()
        self.assertFalse(Path('cache').exists())


if __name__ == '__main__':
    unittest.main()
