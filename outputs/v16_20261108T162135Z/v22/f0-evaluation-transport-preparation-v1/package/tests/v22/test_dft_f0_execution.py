"""Synthetic DFT execution faults must preserve originals and refuse replay."""
import copy
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

import numpy as np
import soundfile as sf
import torch

from sonic_panel import dft_f0_execution as module
from sonic_panel import fgd_f0_assets as assets


class LatentOnly:
    training = False

    def __init__(self, fail_after=None):
        self.calls = []
        self.fail_after = fail_after

    def decoder(self, z):
        return torch.zeros((1, 2, 16), dtype=z.dtype, device=z.device)

    def __call__(self, z, *, strength):
        self.calls.append((z.clone(), strength))
        if self.fail_after is not None and len(self.calls) > self.fail_after:
            raise RuntimeError('synthetic interrupted render')
        return self.decoder(z) if strength == 0 else self.decoder(z)+1.25


class ExecutionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.output = self.root/'mount/owner/dft-f0-rendered'
        self.output.parent.mkdir(parents=True)
        self.clean = np.zeros((1, 2, 16), np.float32)
        self.ec = np.zeros((1, 64, 2), np.float32)
        clean_bytes = io.BytesIO()
        sf.write(clean_bytes, self.clean[0].T, 44100, format='WAV', subtype='PCM_16')
        self.clean_hash = hashlib.sha256(clean_bytes.getvalue()).hexdigest()
        self.rows = [dict(id=f'source_deg{i}', source_id='source', role='fgd-dev',
            official_split='train', prompt='metadata only', specifics=['volume']) for i in range(1,8)]
        self.spec = dict(arm='DFT', rows=self.rows, sigma_receipt=self.put(self.root/'sigma.json', {'sigma':.1}))
        for key in ('manifest', 'checkpoint', 'evaluation_spec', 'phase_r_analysis', 'matched_plans'):
            self.spec[key] = dict(path='unused-synthetic', sha256=hashlib.sha256(key.encode()).hexdigest())
        self.verified = dict(metric_binding='a'*64, sigma=.1,
            clean_rows=[dict(source_id='source', clean_sha256=self.clean_hash)],
            samples={r['id']: dict(metadata=r, clean_latent={'sha256':'b'*64},
                clean_reference={'clean_sha256':self.clean_hash}) for r in self.rows})
        self.feasibility = dict(projected_session_seconds=600, session_limit_seconds=700,
            sample_seconds_bound=60, finalization_seconds_bound=100, setup_seconds_bound=120)

    def pin(self, path):
        return dict(path=str(path), sha256=module.sha256_file(path))

    def put(self, path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, sort_keys=True)+'\n')
        return self.pin(path)

    def render(self, model=None):
        model = model or LatentOnly()
        with patch.object(module, 'load_f0_reference', return_value=(self.ec, self.clean)):
            result = module.render_partition(self.spec, self.verified, model, self.output,
                                             self.feasibility, time.monotonic())
        return result, model

    def owner(self):
        self.render()
        owner = {key:self.pin(self.output/name) for key,name in
                 (('result','result.json'),('run_lock','run-lock.json'))}
        owner['collection'] = self.put(self.root/'render-collection.json',
            dict(status='COMPLETE', files=[self.pin(p) for p in sorted(self.output.rglob('*.json'))]))
        self.spec['render_owners'] = [owner]
        return owner

    def test_unbound_main_refuses_before_mounts_models_or_metrics(self):
        with patch.object(module, 'verify_f0_mounted_assets') as mounted, patch.object(module, 'load_model') as load:
            for entry in (module.render_main, module.score_main):
                with self.assertRaisesRegex(ValueError, 'remains gated'): entry({})
            mounted.assert_not_called(); load.assert_not_called()

    def test_render_preserves_information_boundary_and_export_evidence(self):
        result, model = self.render()
        self.assertEqual((result['samples'],result['sources'],result['model_calls']), (7,1,21))
        self.assertEqual(len(model.calls), 14)
        self.assertEqual(result['metric_calls'], 0)
        for row in result['rows']:
            self.assertEqual(set(row['waves']), {'dft'})
            self.assertEqual(row['pairing']['model_inputs'], ['z'])
            self.assertTrue(row['pairing']['w0_bit_exact'])
            self.assertEqual(row['waves']['dft']['clipped_samples'], 32)
            self.assertEqual(row['clean_sha256'], self.clean_hash)
            self.assertNotIn('prompt', row['pairing'])

    def test_existing_output_is_preserved_without_model_replay(self):
        self.render()
        before = (self.output/'result.json').read_bytes()
        model = LatentOnly()
        with self.assertRaises(FileExistsError): self.render(model)
        self.assertFalse(model.calls)
        self.assertEqual(before, (self.output/'result.json').read_bytes())

    def test_partial_render_retains_completed_rows_and_intents(self):
        with self.assertRaises(RuntimeError): self.render(LatentOnly(fail_after=2))
        self.assertTrue((self.output/'source_deg1/result.json').exists())
        self.assertTrue((self.output/'source_deg2/render-intent.json').exists())
        self.assertFalse((self.output/'result.json').exists())
        failure = json.loads((self.output/'failure.json').read_text())
        self.assertEqual(failure['completed_samples'], 1)

    def test_wrong_reference_or_incomplete_sources_cannot_complete(self):
        self.verified['samples']['source_deg1']['clean_reference']['clean_sha256'] = 'c'*64
        with self.assertRaisesRegex(ValueError, 'Cv reference'): self.render()
        self.assertFalse((self.output/'result.json').exists())
        self.output = self.root/'another-render'
        self.spec['rows'] = self.rows[:-1]
        with self.assertRaisesRegex(ValueError, 'ownership'): self.render()
        self.assertFalse(self.output.exists())

    def test_session_envelope_refuses_before_next_model_call(self):
        self.feasibility['session_limit_seconds'] = 1
        model = LatentOnly()
        with self.assertRaisesRegex(ValueError, 'cannot finish'): self.render(model)
        self.assertFalse(model.calls)
        self.assertTrue((self.output/'failure.json').exists())

    def test_original_mounted_render_collection_verifies(self):
        self.owner()
        result = module.verify_render_owners(self.spec, self.root/'mount', self.verified)
        self.assertEqual(set(result), {r['id'] for r in self.rows})

    def test_changed_waveform_blocks_before_any_score_request(self):
        self.owner()
        (self.output/'source_deg1/dft.wav').write_bytes(b'changed synthetic bytes')
        with self.assertRaisesRegex(ValueError, 'waveform changed'):
            module.verify_render_owners(self.spec, self.root/'mount', self.verified)

    def test_missing_original_row_seal_or_duplicate_owner_refuses(self):
        owner = self.owner()
        self.spec['render_owners'] = [owner, owner]
        with self.assertRaisesRegex(ValueError, 'overlapping'):
            module.verify_render_owners(self.spec, self.root/'mount', self.verified)
        self.spec['render_owners'] = [owner]
        collection = json.loads(Path(owner['collection']['path']).read_text())
        collection['files'] = [p for p in collection['files'] if not p['path'].endswith('source_deg1/result.json')]
        owner['collection'] = self.put(self.root/'missing-row.json', collection)
        with self.assertRaisesRegex(ValueError, 'not sealed'):
            module.verify_render_owners(self.spec, self.root/'mount', self.verified)

    def test_score_requests_one_dft_arm_and_never_cv(self):
        self.owner()
        records = module.verify_render_owners(self.spec, self.root/'mount', self.verified)
        record = records['source_deg1']
        engine, extra = Mock(), Mock()
        engine.score.return_value = {'ssim':.7}
        extra.visqol.return_value = {'value':4.1}
        result = module.score_sample(engine, extra, record)
        engine.score.assert_called_once_with(record['path'],record['clean'],['volume'],'cheap')
        extra.visqol.assert_called_once_with(record['path'],record['clean'])
        self.assertEqual(set(result['scores']), {'dft'})
        (self.output/'source_deg1/dft.wav').write_bytes(b'changed after verification')
        engine.reset_mock(); extra.reset_mock()
        with self.assertRaises(ValueError): module.score_sample(engine, extra, record)
        engine.score.assert_not_called(); extra.visqol.assert_not_called()

    def test_nonfinite_score_refuses(self):
        self.owner()
        record = module.verify_render_owners(self.spec,self.root/'mount',self.verified)['source_deg1']
        engine, extra = Mock(), Mock()
        engine.score.return_value = {'ssim':float('nan')}
        extra.visqol.return_value = {'value':4.}
        with self.assertRaises(ValueError): module.score_sample(engine,extra,record)

    def test_runtime_and_cpu_budget_bindings(self):
        source = self.root/'synthetic-source.py'; source.write_text('# synthetic')
        self.spec['source_hashes'] = {str(source):module.sha256_file(source)}
        self.spec['runtime_bootstrap'] = self.put(self.root/'bootstrap.json', dict(
            status='PASS_SYNTHETIC_DFT_RENDER_SCORE_CONTRACTS',source_hashes=self.spec['source_hashes']))
        profile = dict(self.feasibility,status='PASS_CPU_DFT_F0_RENDER',samples=7,device='cpu',t4_count=0)
        self.spec['execution_feasibility'] = self.put(self.root/'profile.json',profile)
        self.spec['execution'] = dict(device='cpu',gpu=False,t4_count=0,remote_timeout_seconds=700)
        self.assertEqual(module.verify_execution(self.spec,'RENDER'),profile)
        self.spec['execution']['gpu'] = True
        with self.assertRaises(ValueError): module.verify_execution(self.spec,'RENDER')
        self.spec['execution']['gpu'] = False
        profile['projected_session_seconds'] = 601
        self.spec['execution_feasibility'] = self.put(self.root/'profile-bad.json',profile)
        with self.assertRaises(ValueError): module.verify_execution(self.spec,'RENDER')


class SharedAssetBoundaryTests(unittest.TestCase):
    def test_independent_dft_gate_precedes_mount_access(self):
        with patch.object(assets,'locate') as locate:
            with self.assertRaisesRegex(ValueError,'remains gated'):
                assets.verify_f0_mounted_assets({},'/unavailable',arm='DFT')
            with self.assertRaisesRegex(ValueError,'Unknown'):
                assets.verify_f0_mounted_assets({},'/unavailable',arm='unknown')
            locate.assert_not_called()

    def test_no_x_is_decoded_by_reference_loader(self):
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v21'))
        from test_fgd_f0_assets import MountedAssetTests
        fixture = MountedAssetTests(); fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        spec = fixture.fixture()
        with patch('sonic_panel.dft_f0.verify_bindings',return_value=fixture.verified):
            verified = assets.verify_f0_mounted_assets(spec,fixture.mount,arm='DFT')
        original = verified['samples'][spec['rows'][0]['id']]
        original['audio'].pop('X')
        with patch.object(sf,'read',wraps=sf.read) as read:
            ec, clean = assets.load_f0_reference(original)
        self.assertEqual(ec.shape,(1,64,645))
        self.assertEqual(clean.shape,(1,2,assets.FRAMES))
        self.assertEqual(read.call_count,2)
        self.assertTrue(all('/C' in str(call.args[0]) for call in read.call_args_list))


if __name__ == '__main__':
    unittest.main()
