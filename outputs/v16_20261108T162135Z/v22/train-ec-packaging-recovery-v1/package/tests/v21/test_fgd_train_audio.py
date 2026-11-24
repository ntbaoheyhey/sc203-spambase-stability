"""Synthetic extraction boundaries; no dataset, model, network or metric call."""
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import soundfile as sf

from sonic_panel import fgd_train_audio as worker
from sonic_panel.fgd_contracts import sha256_file


class ExtractionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        wave = np.zeros((1323000, 2), dtype='float32')
        buffer = io.BytesIO()
        sf.write(buffer, wave, 44100, format='FLAC', subtype='PCM_16')
        self.body = buffer.getvalue()
        meta = dict(split='train', source_id='source1', prompt='Restore equalization.',
            degradations_specifics=['eq_lowpass'], degradations=['EQ'], genre_group='unknown',
            clip_start=0, clip_end=30, hidden_clipping=[False])
        self.items = [dict(id='source1_deg'+str(i), meta=json.dumps(meta), input_sr=44100,
            gt_sr=44100, input_flac=self.body, gt_flac=self.body) for i in range(1, 8)]
        self.rows = [dict(id=item['id'], source_id='source1', role='fgd-train', official_split='train',
            shard='data/123.parquet', ordinal=i, prompt=meta['prompt'], specifics=meta['degradations_specifics'],
            group='EQ', genre='unknown', clip_start=0, clip_end=30, hidden_clipping=False,
            input_sr=44100, gt_sr=44100, metadata_row_sha256='a'*64) for i, item in enumerate(self.items)]
        self.shard = self.root/'123.parquet'
        self.spec = dict(dataset_revision='b'*40, manifest=dict(path='unused',sha256='c'*64))
        self.resolved = dict(rows=self.rows, reused={}, new_shards=['data/123.parquet'],
            partition=dict(index=1, stored_shards=['data/123.parquet']))
        self.paths = {'data/123.parquet': str(self.shard)}
        self.refresh()

    def refresh(self):
        pq.write_table(pa.Table.from_pylist(self.items), self.shard)
        pin = dict(path='data/123.parquet', size=self.shard.stat().st_size,
            expected_sha256=sha256_file(self.shard), whole_shard_download_allowed=True,
            stored_shard_official_rows={'train':7})
        self.expected = self.root/'expected.json'
        self.expected.write_text(json.dumps(dict(dataset_revision='b'*40, files=[pin])))
        self.spec['expected_lfs'] = dict(path=str(self.expected),sha256=sha256_file(self.expected))

    def run_extract(self, output='out'):
        with patch.object(worker, 'gated_partition', return_value=self.resolved):
            return worker.extract_partition(self.spec, {}, self.paths, self.root/output)

    def test_seven_original_variants_and_clean_identity(self):
        original = self.shard.stat().st_mtime_ns
        result = self.run_extract()
        self.assertEqual((result['sources'],result['samples']), (1,7))
        self.assertEqual(result['model_calls'], 0)
        self.assertEqual(result['audio_downloads'], 0)
        self.assertEqual(self.shard.stat().st_mtime_ns, original)
        for row in result['rows']:
            for key in ('X','C','first_seen_X','first_seen_C','stored_shard_receipt'):
                self.assertEqual(sha256_file(row[key]['path']),row[key]['sha256'])
            self.assertEqual(Path(row['X']['path']).read_bytes(), self.body)

    def test_missing_gate_refuses_before_audio_access(self):
        with patch.object(worker, 'gated_partition', side_effect=ValueError('closed')):
            with patch.object(worker, 'pinned_json') as read:
                with self.assertRaisesRegex(ValueError,'closed'):
                    worker.extract_partition(self.spec,{},self.paths,self.root/'out')
                read.assert_not_called()
        self.assertFalse((self.root/'out').exists())

    def test_reused_original_is_never_new_download_or_copy(self):
        self.resolved['new_shards'] = []
        self.resolved['reused'] = {'data/123.parquet':dict(path=str(self.shard),
            size=self.shard.stat().st_size,sha256=sha256_file(self.shard),status='VERIFIED_LFS_BYTES',
            method='REUSE_VERIFIED_ORIGINAL_MOUNT',copied=False,downloaded=False)}
        with patch.object(worker,'gated_partition',return_value=self.resolved):
            with self.assertRaisesRegex(ValueError,'unique owners'):
                worker.verified_shards(self.spec,{},self.paths)
            self.paths = {}
            result = self.run_extract()
        transfer = json.loads(Path(result['transfers']['data/123.parquet']['path']).read_text())
        self.assertFalse(transfer['copied'])
        self.assertFalse(transfer['downloaded'])

    def test_changed_staged_hash_and_symlink_refused_before_output(self):
        original = self.shard.read_bytes()
        self.shard.write_bytes(original+b'bad')
        with self.assertRaisesRegex(ValueError,'SHA256'):
            self.run_extract()
        self.assertFalse((self.root/'out').exists())
        self.shard.write_bytes(original)
        linked = self.root/'link.parquet'
        linked.symlink_to(self.shard)
        self.paths['data/123.parquet'] = str(linked)
        with self.assertRaisesRegex(ValueError,'symlinks'):
            self.run_extract()

    def test_mixed_split_and_wrong_metadata_preserve_failure_evidence(self):
        meta = json.loads(self.items[0]['meta'])
        meta['split'] = 'test'
        self.items[0]['meta'] = json.dumps(meta)
        self.refresh()
        with self.assertRaisesRegex(ValueError,'non-train'):
            self.run_extract()
        failure = json.loads((self.root/'out/failure.json').read_text())
        self.assertEqual(failure['samples_completed'],0)
        meta['split'] = 'train'
        meta['prompt'] = 'Changed prompt'
        self.items[0]['meta'] = json.dumps(meta)
        self.refresh()
        with self.assertRaisesRegex(ValueError,'frozen train metadata'):
            self.run_extract('other')

    def test_clean_inconsistency_keeps_completed_receipts(self):
        wave = np.full((1323000,2),0.25,dtype='float32')
        buffer = io.BytesIO()
        sf.write(buffer,wave,44100,format='FLAC',subtype='PCM_16')
        self.items[-1]['gt_flac'] = buffer.getvalue()
        self.refresh()
        with self.assertRaisesRegex(ValueError,'Clean target differs'):
            self.run_extract()
        failure = json.loads((self.root/'out/failure.json').read_text())
        self.assertEqual(failure['samples_completed'],6)
        self.assertTrue((self.root/'out/source1_deg1/receipt.json').is_file())
        self.assertFalse((self.root/'out/result.json').exists())

    def test_original_output_never_rewritten(self):
        self.run_extract()
        result = self.root/'out/result.json'
        before = (result.read_bytes(),result.stat().st_mtime_ns)
        with self.assertRaises(FileExistsError):
            self.run_extract()
        self.assertEqual((result.read_bytes(),result.stat().st_mtime_ns),before)

    def test_wrong_revision_and_path_refused(self):
        self.spec['dataset_revision'] = 'd'*40
        with self.assertRaisesRegex(ValueError,'revision'):
            self.run_extract()
        self.spec['dataset_revision'] = 'b'*40
        self.rows[0]['id'] = '../bad'
        with self.assertRaisesRegex(ValueError,'Unsafe'):
            self.run_extract()
        self.assertFalse((self.root/'out').exists())

    def test_invalid_audio_shape_keeps_typed_failure(self):
        buffer = io.BytesIO()
        sf.write(buffer,np.zeros((100,2)),44100,format='FLAC',subtype='PCM_16')
        self.items[0]['input_flac'] = buffer.getvalue()
        self.refresh()
        with self.assertRaisesRegex(ValueError,'30-second'):
            self.run_extract()
        self.assertEqual(json.loads((self.root/'out/failure.json').read_text())['error_type'],'ValueError')


if __name__ == '__main__':
    unittest.main()
