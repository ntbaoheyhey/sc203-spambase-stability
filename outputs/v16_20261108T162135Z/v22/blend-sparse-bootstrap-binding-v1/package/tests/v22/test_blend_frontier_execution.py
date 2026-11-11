"""File-based synthetic ownership/seal faults and zero endpoint requests."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

import numpy as np
import soundfile as sf

from sonic_panel.blend_frontier import CONTRACT
from sonic_panel.blend_frontier_execution import (
    FRAMES, INTERIOR, STATUS, digest, main, mounted_samples, render_interior,
    score_interior, verify_inputs, verify_metric_values, verify_owner_order,
)


class BlendExecutionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.binding = 'a'*64
        self.visqol = dict(version='synthetic', binary_sha256='b'*64)

    def pin(self, path, value):
        path = self.root/path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, sort_keys=True)+'\n')
        return dict(path=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest())

    def fixture(self, kl_value=.2):
        rows = [dict(id=f'{i}_deg{j}', source_id=str(i), specifics=['volume'],
                     official_split='train', role='fgd-dev') for i in range(64) for j in range(1,8)]
        manifest = self.pin('manifest.json', dict(role='fgd-dev', sources=64, rows=rows))
        plan = self.pin('plan.json', dict(contract=CONTRACT, manifest_sha256=manifest['sha256'],
            dispatch='SERIAL_AFTER_ALL_PREDECESSORS_COLLECTED', jobs=[
                dict(name='first', sample_ids=[r['id'] for r in rows[:7]]),
                dict(name='second', sample_ids=[r['id'] for r in rows[7:]])]))
        spec = dict(contract=CONTRACT, manifest=manifest, rows=rows[:7], alpha_indices=list(INTERIOR),
                    selection=False, fresh_test=False, owner_name='first', ownership_plan=plan,
                    prior_blend_owners=[])
        root = self.root/'original'
        pins, scored_rows, requests = [], [], {}
        for meta in rows[:7]:
            row = dict(sample_id=meta['id'], source_id=meta['source_id'], role='fgd-dev', official_split='train',
                       attributes=meta['specifics'], clean_sha256='c'*64, manifest_sha256=manifest['sha256'],
                       selection=False, scores={}, audio_hashes={})
            for branch in ('input', 'sonicmaster', 'M1', 'B1-0'):
                audio = hashlib.sha256((meta['id']+branch).encode()).hexdigest()
                row['audio_hashes'][branch] = audio
                scores = dict(ssim=.65, kl_x1000=kl_value, pq=7.5, visqol=dict(value=4.1))
                row['scores'][branch] = scores
                items = [
                    ('metrics', dict(audio=audio, clean='c'*64, attributes=['volume'], kind='cheap', runtime=self.binding),
                     dict(ssim=scores['ssim'], kl_x1000=scores['kl_x1000'])),
                    ('metrics', dict(audio=audio, clean=None, attributes=[], kind='pq', runtime=self.binding), scores['pq']),
                    ('visqol-metrics', dict(audio=audio, reference='c'*64, metric='ViSQOLAudio-3.3.3',
                        build=self.visqol, runtime=self.binding, sample_rate=48000, resample='soxr_hq',
                        mixdown='stereo mean', transport='PCM16 clamped',
                        support='three disjoint equal crops covering all 1320960 frames; arithmetic MOS mean'), scores['visqol']),
                ]
                for directory, request, value in items:
                    key = directory+'/'+digest(request)
                    intent = self.pin('original/'+key+'/intent.json', request)
                    result = self.pin('original/'+key+'/result.json', dict(request=request, value=value))
                    complete = self.pin('original/'+key+'/complete.json', dict(result_sha256=result['sha256']))
                    pins.extend((intent, result, complete)); requests[key] = result['sha256']
            scored_rows.append(row)
        lock = self.pin('original/fgd-baseline-scored/run-lock.json', dict(manifest_sha256=manifest['sha256'],
            metric_binding=self.binding, visqol=self.visqol, official_split='train', role='fgd-dev', selection=False, training=False))
        audit = self.pin('original/fgd-baseline-scored/metric-audit.json', dict(status='PASS', pending_intents=0,
            changed_imported_results=0, sealed_requests=len(requests), imported_requests=0,
            new_requests=len(requests), new_request_results=requests))
        result = self.pin('original/fgd-baseline-scored/result.json', dict(status='COMPLETE_FIXED_TRAIN_DEV_BASELINES',
            rows=scored_rows, sources=1, samples=7, manifest_sha256=manifest['sha256'], metric_audit_sha256=audit['sha256'],
            official_split='train', role='fgd-dev', selection=False, training=False, fresh_test_accessed=False))
        collection = self.pin('original/collection.json', dict(status='COMPLETE', files=[*pins, lock, audit, result]))
        spec['baseline_owners'] = [dict(collection=collection, run_lock=lock, metric_audit=audit, result=result)]
        return spec, rows, scored_rows

    def test_original_endpoint_and_baseline_seals_are_reused(self):
        spec, _, _ = self.fixture()
        value = verify_inputs(spec)
        self.assertEqual(value['metric_calls'], 0)
        self.assertEqual(len(value['samples']), 7)
        self.assertEqual(set(value['samples']['0_deg1']['endpoints']), {'0', '10'})
        self.assertEqual(set(value['samples']['0_deg1']['arms']), {'M1', 'B1-0'})

    def test_aggregate_cannot_disagree_with_sealed_endpoint(self):
        _, _, rows = self.fixture()
        rows[0]['scores']['input']['ssim'] += .01
        with self.assertRaisesRegex(ValueError, 'aggregate disagrees'):
            verify_metric_values(self.root/'original', rows[0], 'input', self.binding, self.visqol)

    def test_sealed_signed_kl_endpoint_is_reused_exactly(self):
        signed = -0.00010283361189067364
        spec, _, _ = self.fixture(kl_value=signed)
        value = verify_inputs(spec)
        self.assertEqual(value['samples']['0_deg1']['endpoints']['10']['kl_x1000'], signed)
        self.assertEqual(value['metric_calls'], 0)

    def test_other_original_sources_can_supply_global_cache_without_waveforms(self):
        spec, rows, _ = self.fixture()
        original = spec['baseline_owners'][0]
        data = json.loads(Path(original['result']['path']).read_text())
        lock = json.loads(Path(original['run_lock']['path']).read_text())
        extra = copy.deepcopy(data)
        for row in extra['rows']:
            row['sample_id'] = row['sample_id'].replace('0_', '1_')
            row['source_id'] = '1'
        real = __import__('sonic_panel.fgd_f0_bindings', fromlist=['verify_baseline_owner']).verify_baseline_owner
        extra_owner = dict(original, global_cache_only=True)
        def verify(owner):
            return (extra, lock, {'unique-unrelated-seal':'a'*64}) if owner is extra_owner else real(owner)
        spec['baseline_owners'].append(extra_owner)
        with patch('sonic_panel.blend_frontier_execution.verify_baseline_owner', side_effect=verify):
            value = verify_inputs(spec)
        self.assertEqual(set(value['samples']), {row['id'] for row in rows[:7]})

    def test_changed_collected_seal_is_refused(self):
        spec, _, _ = self.fixture()
        owner = spec['baseline_owners'][0]
        collection = json.loads(Path(owner['collection']['path']).read_text())
        Path(collection['files'][1]['path']).write_text('changed')
        with self.assertRaisesRegex(ValueError, 'Changed collected'):
            verify_inputs(spec)

    def test_partial_source_and_duplicate_owner_are_refused(self):
        spec, _, _ = self.fixture()
        partial = copy.deepcopy(spec); partial['rows'].pop()
        with self.assertRaisesRegex(ValueError, 'whole original'):
            verify_inputs(partial)
        spec['baseline_owners'] *= 2
        with self.assertRaisesRegex(ValueError, 'Duplicate original metric'):
            verify_inputs(spec)

    def test_next_owner_requires_every_completed_predecessor(self):
        spec, rows, _ = self.fixture()
        spec['owner_name'], spec['rows'] = 'second', rows[7:]
        expected = {row['id']:row for row in rows}
        with self.assertRaisesRegex(ValueError, 'All completed predecessors'):
            verify_owner_order(spec, expected)
        previous = self.pin('previous.json', dict(status=STATUS, owner_name='first',
                        ownership_plan_sha256=spec['ownership_plan']['sha256']))
        spec['prior_blend_owners'] = [dict(result=previous)]
        verify_owner_order(spec, expected)

    def test_overlapping_global_plan_is_refused(self):
        spec, rows, _ = self.fixture()
        plan = json.loads(Path(spec['ownership_plan']['path']).read_text())
        plan['jobs'][1]['sample_ids'].extend(plan['jobs'][0]['sample_ids'])
        spec['ownership_plan'] = self.pin('bad-plan.json', plan)
        with self.assertRaisesRegex(ValueError, 'Overlapping'):
            verify_owner_order(spec, {row['id']:row for row in rows})

    def test_wrong_manifest_and_grid_are_refused(self):
        spec, _, _ = self.fixture()
        spec['alpha_indices'] = [0, *INTERIOR, 10]
        with self.assertRaisesRegex(ValueError, 'interior grid'):
            verify_inputs(spec)
        spec['alpha_indices'] = list(INTERIOR)
        manifest = json.loads(Path(spec['manifest']['path']).read_text())
        manifest['rows'][0]['official_split'] = 'test'
        spec['manifest'] = self.pin('bad-manifest.json', manifest)
        with self.assertRaisesRegex(ValueError, 'official-train'):
            verify_inputs(spec)

    def test_endpoint_render_and_metric_callbacks_are_forbidden(self):
        engine, extra = Mock(), Mock()
        for index in (0, 10, True, 1.0):
            with self.assertRaisesRegex(ValueError, 'Endpoint'):
                render_interior({}, index, self.root/'never.wav')
            with self.assertRaisesRegex(ValueError, 'Endpoint'):
                score_interior(engine, extra, {}, self.root/'never.wav', index)
        engine.score.assert_not_called(); extra.visqol.assert_not_called()

    def synthetic_audio(self):
        paths = {}
        for name, value in [('input', .25), ('sonicmaster', -.25), ('clean', .0)]:
            path = self.root/(name+'.wav')
            sf.write(path, np.full((FRAMES,2), value), 44100, subtype='PCM_16')
            paths[name] = path
        hashes = {name: hashlib.sha256(path.read_bytes()).hexdigest() for name,path in paths.items()}
        return dict(paths=paths, row=dict(audio_hashes=hashes, clean_sha256=hashes['clean'], attributes=['volume']))

    def test_interior_export_is_exact_and_existing_bytes_are_preserved(self):
        record = self.synthetic_audio()
        path = self.root/'alpha-5.wav'
        receipt = render_interior(record, 5, path)
        wave, _ = sf.read(path, dtype='float64', always_2d=True)
        self.assertTrue(np.array_equal(wave, np.zeros((FRAMES,2))))
        self.assertEqual(receipt['clipped_samples'], 0)
        with self.assertRaises(FileExistsError):
            render_interior(record, 5, path)
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), receipt['sha256'])

    def test_mutated_mount_is_refused_before_render(self):
        record = self.synthetic_audio()
        record['paths']['input'].write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'changed on reuse'):
            render_interior(record, 1, self.root/'never.wav')
        self.assertFalse((self.root/'never.wav').exists())

    def test_only_three_required_metric_kinds_are_requested(self):
        record = self.synthetic_audio()
        path = self.root/'alpha-5.wav'
        render_interior(record, 5, path)
        engine, extra = Mock(), Mock()
        engine.score.side_effect = [dict(ssim=.7, kl_x1000=.1), 7.5]
        extra.visqol.return_value = dict(value=4.2)
        values = score_interior(engine, extra, record, path, 5)
        self.assertEqual(values, dict(ssim=.7, kl_x1000=.1, pq=7.5, visqol=4.2))
        self.assertEqual([call.args[-1] for call in engine.score.call_args_list], ['cheap', 'pq'])
        extra.visqol.assert_called_once()

    def test_missing_runtime_refuses_before_mounted_audio(self):
        spec, _, _ = self.fixture()
        with patch('sonic_panel.blend_frontier_execution.mounted_samples') as mounted:
            with self.assertRaisesRegex(ValueError, 'complete-session bindings'):
                main(spec, input_root='DO_NOT_OPEN')
            mounted.assert_not_called()


if __name__ == '__main__':
    unittest.main(verbosity=2)
