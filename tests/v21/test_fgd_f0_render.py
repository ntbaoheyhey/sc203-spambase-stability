"""Synthetic render ownership/checkpoint failures; no dataset/model metrics."""
import copy
import hashlib
import io
import json
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch

import numpy as np
import soundfile as sf
import torch
from torch import nn

import sonic_panel.fgd_f0_render as module
from sonic_panel.fgd_f0_evaluation import array_sha256
from sonic_panel.fgd_f0_gates import ARMS


class TinyAdapter(nn.Module):
    def __init__(self):
        super().__init__()
        self.decoder = nn.Linear(2, 2)
        self.adapter = nn.Linear(2, 2)

    def adapter_state_dict(self):
        return {k: v for k, v in self.state_dict().items() if not k.startswith('decoder.')}


class RenderTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.c = np.zeros((1, 2, 16), np.float32)
        self.x = self.c.copy()
        self.ec = np.zeros((1, 64, 2), np.float32)
        reference = io.BytesIO()
        sf.write(reference, self.c[0].T, 44100, format='WAV', subtype='PCM_16')
        self.clean_hash = hashlib.sha256(reference.getvalue()).hexdigest()
        self.rows = [dict(id='source_deg'+str(i), source_id='source', role='fgd-dev',
            official_split='train', prompt='unchanged prompt', specifics=['volume']) for i in range(1,8)]
        sigma = self.root/'sigma.json'
        sigma.write_text(json.dumps({'sigma':0.1})+'\n')
        self.spec = dict(rows=self.rows, sigma_receipt=dict(path=str(sigma),sha256=module.sha256_file(sigma)))
        for name in ('manifest','checkpoint','evaluation_spec','phase_r_analysis'):
            self.spec[name] = dict(path='unused-synthetic', sha256=hashlib.sha256(name.encode()).hexdigest())
        self.verified = dict(samples={row['id']:dict(metadata=row,
            audio_receipt={'sha256':'a'*64}, clean_latent={'sha256':'b'*64},
            clean_reference={'clean_sha256':self.clean_hash}) for row in self.rows},
            metric_binding='c'*64, inherited_clean_rows=[{'source_id':'source'}])
        self.feasibility = dict(projected_session_seconds=600, session_limit_seconds=700,
            sample_seconds_bound=60, finalization_seconds_bound=100)
        self.output = self.root/'renders'
        self.calls = []

    def render(self, model, ec, x, c, sample, prompt, sigma, device):
        self.assertTrue((self.output/sample/'render-intent.json').exists())
        self.assertEqual(device,'cpu')
        self.calls.append(sample)
        waves = {arm: np.full_like(c, 1.25 if arm=='oracle' else 0) for arm in ARMS}
        return waves, dict(sample_id=sample, prompt=prompt, model_calls=5, w0_bit_exact=False,
            shared_perturbed_latent=True, noise_rms_matched_to_X=True,
            rendered_hashes={arm:array_sha256(value) for arm,value in waves.items()})

    def run_render(self, render=None):
        with patch.object(module,'load_f0_sample',return_value=(self.ec,self.x,self.c)), \
             patch.object(module,'render_fixed_arms',side_effect=render or self.render):
            return module.render_partition(self.spec,self.verified,object(),self.output,
                                           self.feasibility,time.monotonic())

    def test_missing_execution_gate_precedes_mount_or_model(self):
        with patch.object(module,'verify_f0_mounted_assets') as mounts, \
             patch.object(module,'load_cpu_model') as model:
            with self.assertRaisesRegex(ValueError,'remains gated'):module.main({})
            mounts.assert_not_called(); model.assert_not_called()

    def test_complete_partition_keeps_failed_w0_and_clipping_evidence(self):
        result = self.run_render()
        self.assertEqual((result['samples'],result['sources'],result['metric_calls'],result['gpu_hours']),(7,1,0,0))
        self.assertEqual(result['model_calls'],35)
        self.assertFalse(result['rows'][0]['pairing']['w0_bit_exact'])
        self.assertEqual(result['rows'][0]['waves']['oracle']['clipped_samples'],32)
        self.assertEqual(result['rows'][0]['clean_sha256'],self.clean_hash)
        for row in result['rows']:
            self.assertEqual(set(row['waves']),set(ARMS))
            for item in row['waves'].values():
                self.assertEqual(module.sha256_file(self.output/item['path']),item['sha256'])
        self.assertFalse((self.output/'failure.json').exists())

    def test_cpu_profile_does_not_open_the_causal_gate(self):
        feasibility=dict(self.feasibility,setup_seconds_bound=100)
        with patch.object(module,'verify_cpu_render_execution',return_value=(feasibility,{})), \
             patch.object(module,'load_cpu_model') as model:
            with self.assertRaisesRegex(ValueError,'remains gated'):
                module.main({},session_started=time.monotonic())
            model.assert_not_called()

    def test_cpu_prebootstrap_clock_cannot_be_omitted_or_reset_to_future(self):
        feasibility=dict(self.feasibility,setup_seconds_bound=100)
        with patch.object(module,'verify_cpu_render_execution',return_value=(feasibility,{})), \
             patch.object(module,'verify_f0_mounted_assets') as mounts:
            for start in (None, True, float('nan'), time.monotonic()+100):
                with self.assertRaisesRegex(ValueError,'pre-bootstrap'):
                    module.main({},session_started=start)
            mounts.assert_not_called()

    def test_partial_failure_preserves_intent_and_cannot_replay(self):
        def failed(*args):
            if len(self.calls)==1:raise RuntimeError('synthetic model failure')
            return self.render(*args)
        with self.assertRaisesRegex(RuntimeError,'synthetic'):self.run_render(failed)
        saved={str(p.relative_to(self.output)):p.read_bytes() for p in self.output.rglob('*') if p.is_file()}
        self.assertEqual(json.loads((self.output/'failure.json').read_text())['completed_samples'],1)
        self.assertTrue((self.output/'source_deg2/render-intent.json').exists())
        self.assertFalse((self.output/'result.json').exists())
        with self.assertRaises(FileExistsError):self.run_render()
        self.assertEqual(saved,{str(p.relative_to(self.output)):p.read_bytes() for p in self.output.rglob('*') if p.is_file()})
        self.assertEqual(self.calls,['source_deg1'])

    def test_reference_mismatch_does_not_seal_result(self):
        self.verified['samples']['source_deg1']['clean_reference']['clean_sha256']='d'*64
        with self.assertRaisesRegex(ValueError,'inherited Cv'):self.run_render()
        self.assertFalse((self.output/'source_deg1/result.json').exists())
        self.assertTrue((self.output/'failure.json').exists())

    def test_missing_arm_or_changed_rendered_bytes_refuses(self):
        def wrong(*args):
            waves, receipt=self.render(*args)
            waves.pop('clean_condition')
            return waves,receipt
        with self.assertRaisesRegex(ValueError,'Missing/extra'):self.run_render(wrong)
        self.assertFalse((self.output/'result.json').exists())

    def test_partial_sources_or_unsafe_paths_refuse_before_render(self):
        self.spec['rows']=self.rows[:-1]
        self.verified['samples'].pop('source_deg7')
        with self.assertRaisesRegex(ValueError,'seven-variant'):self.run_render()
        self.assertFalse(self.output.exists())
        for name in ('../escape','/absolute','..','bad\\name'):
            with self.assertRaisesRegex(ValueError,'Unsafe'):module.safe_name(name)
        self.assertEqual(self.calls,[])

    def test_remaining_session_must_cover_next_sample_and_finalization(self):
        self.feasibility['sample_seconds_bound']=601
        with self.assertRaisesRegex(ValueError,'remaining session'):self.run_render()
        self.assertEqual(self.calls,[])
        self.assertTrue((self.output/'failure.json').exists())

    def test_exact_adapter_keys_leave_frozen_decoder_unchanged(self):
        model=TinyAdapter()
        frozen={k:v.clone() for k,v in model.decoder.state_dict().items()}
        state={k:torch.ones_like(v) for k,v in model.adapter_state_dict().items()}
        module.install_adapter(model,state)
        self.assertTrue(all(torch.equal(v,model.decoder.state_dict()[k]) for k,v in frozen.items()))
        self.assertTrue(all(torch.equal(v,model.adapter_state_dict()[k]) for k,v in state.items()))

    def test_partial_or_base_checkpoint_rejected_before_modification(self):
        model=TinyAdapter(); saved=copy.deepcopy(model.state_dict())
        for state in ({}, dict(model.state_dict())):
            with self.assertRaisesRegex(ValueError,'exactly the trainable'):module.install_adapter(model,state)
            self.assertTrue(all(torch.equal(v,model.state_dict()[k]) for k,v in saved.items()))

    def test_invalid_adapter_dtype_shape_or_nonfinite_rejected(self):
        model=TinyAdapter(); saved=copy.deepcopy(model.state_dict())
        key=next(iter(model.adapter_state_dict()))
        for value in (torch.zeros(1),model.adapter_state_dict()[key].half(),
                      torch.full_like(model.adapter_state_dict()[key],float('nan'))):
            state=copy.deepcopy(model.adapter_state_dict());state[key]=value
            with self.assertRaisesRegex(ValueError,'Invalid adapter tensor'):module.install_adapter(model,state)
            self.assertTrue(all(torch.equal(v,model.state_dict()[k]) for k,v in saved.items()))


if __name__=='__main__':
    unittest.main(verbosity=2)
