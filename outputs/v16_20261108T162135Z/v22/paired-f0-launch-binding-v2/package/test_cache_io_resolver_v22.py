"""Exercise seven variant receipts sharing one original clean-latent owner."""
import copy
import json
from pathlib import Path
import shutil
import unittest
from unittest.mock import patch

import test_fgd_clean_cache as fixture
from sonic_panel.fgd_contracts import sha256_file
from f0_cache_io_worker_v22 import resolve_partition


class ResolverTests(unittest.TestCase):
    def setUp(self):
        self.fixture = fixture.CleanCacheTests('test_one_mode_call_for_seven_variants')
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.root = self.fixture.root
        result = self.fixture.run_cache()
        self.input_root = self.root / 'input'
        self.audio_mount = self.input_root / 'notebooks/account/audio-owner'
        self.ec_mount = self.input_root / 'notebooks/account/ec-owner'
        shutil.copytree(self.root / 'out', self.audio_mount / 'train-audio')
        shutil.copytree(self.root / 'ec', self.ec_mount / 'train-ec')
        audio = copy.deepcopy(self.fixture.audio)
        for row in audio['rows']:
            for key in ('X', 'C', 'first_seen_X', 'first_seen_C', 'stored_shard_receipt'):
                row[key] = dict(row[key], path=str(Path('train-audio') / Path(row[key]['path']).relative_to(self.root / 'out')))
        self.audio_path = self.audio_mount / 'train-audio/result.json'
        self.audio_path.write_text(json.dumps(audio))
        for row in result['rows']:
            for key in ('EC', 'clean_latent_receipt'):
                row[key] = dict(row[key], path=str(Path('train-ec') / Path(row[key]['path']).relative_to(self.root / 'ec')))
        result['audio_result'] = fixture.pin(self.audio_path)
        self.ec_path = self.ec_mount / 'train-ec/result.json'
        self.ec_path.write_text(json.dumps(result))
        self.spec = dict(cache=copy.deepcopy(self.fixture.spec), model_files={}, ec_result=fixture.pin(self.ec_path))
        self.spec['owner_refs'] = dict(audio='account/audio-owner', ec='account/ec-owner')
        self.spec['cache'].update(audio_result=fixture.pin(self.audio_path), audio_logical_root='.')
        for key in ('vae_weights', 'vae_config'):
            original = Path(self.fixture.spec[key]['path'])
            target = self.input_root / original.name
            shutil.copyfile(original, target)
            self.spec['model_files'][key] = dict(name=target.name, sha256=sha256_file(target))

    def resolve(self):
        with patch('sonic_panel.fgd_clean_cache.require_codec_branch', return_value='CODEC_G2_ALLOWED'):
            return resolve_partition(self.spec, self.input_root)

    def test_all_seven_variants_share_single_clean_owner(self):
        rows = self.resolve()
        self.assertEqual(len(rows), 7)
        self.assertEqual(len({row['EC']['sha256'] for row in rows.values()}), 1)
        self.assertEqual(len({row['first_seen_C']['sha256'] for row in rows.values()}), 7)

    def test_foreign_clean_receipt_rejected(self):
        result = json.loads(self.ec_path.read_text())
        receipt_path = self.ec_mount / result['rows'][0]['clean_latent_receipt']['path']
        receipt = json.loads(receipt_path.read_text())
        receipt['first_seen_C']['sha256'] = '0' * 64
        receipt_path.write_text(json.dumps(receipt))
        for row in result['rows']:
            row['clean_latent_receipt']['sha256'] = sha256_file(receipt_path)
        self.ec_path.write_text(json.dumps(result))
        self.spec['ec_result'] = fixture.pin(self.ec_path)
        with self.assertRaisesRegex(ValueError, 'clean latent receipt mismatch'):
            self.resolve()

    def test_partial_ec_support_rejected(self):
        result = json.loads(self.ec_path.read_text())
        result['rows'].pop()
        self.ec_path.write_text(json.dumps(result))
        self.spec['ec_result'] = fixture.pin(self.ec_path)
        with self.assertRaisesRegex(ValueError, 'support/provenance'):
            self.resolve()

    def test_corrupted_mounted_latent_rejected(self):
        result = json.loads(self.ec_path.read_text())
        (self.ec_mount / result['rows'][0]['EC']['path']).write_bytes(b'corrupted')
        with self.assertRaisesRegex(ValueError, 'changed'):
            self.resolve()


    def test_identical_echo_does_not_steal_native_mount(self):
        echo = self.ec_mount / 'outputs/previous/collected/train-audio/result.json'
        echo.parent.mkdir(parents=True)
        shutil.copyfile(self.audio_path, echo)
        rows = self.resolve()
        self.assertEqual(len(rows), 7)
        self.assertTrue(all(str(self.audio_mount) in row['X']['path'] for row in rows.values()))

    def test_wrong_bound_owner_rejected_despite_identical_echo(self):
        self.spec['owner_refs']['audio'] = 'account/missing'
        with self.assertRaisesRegex(ValueError, 'bound original notebook result'):
            self.resolve()

    def test_owner_symlink_rejected(self):
        alias = self.input_root / 'notebooks/account/alias'
        alias.symlink_to(self.audio_mount, target_is_directory=True)
        self.spec['owner_refs']['audio'] = 'account/alias'
        with self.assertRaisesRegex(ValueError, 'Symlink'):
            self.resolve()


if __name__ == '__main__':
    unittest.main()
