"""Numerical checks on a tiny frozen encoder/decoder with native time axes."""
from math import log
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

import torch
import numpy as np
from torch import nn
from iad.data import file_hash
from iad.model import IADDecoder
from iad.round2 import Round2Inputs, TYPES, type_vector
from round2_gate_worker import checkpoint_gates, gate_shifts, panel_responses


class Upsample(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv_t1 = nn.ConvTranspose1d(4,4,2,stride=2)

    def forward(self, x):
        return self.conv_t1(x)


class TinyDecoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv1d(2,4,1)
        self.block = nn.ModuleList([Upsample()])
        self.snake1 = nn.Identity()
        self.conv2 = nn.Conv1d(4,2,1)

    def forward(self,z):
        return self.conv2(self.block[0](self.conv1(z)))


def model(prompt='labels', vocal='stem'):
    torch.manual_seed(20333)
    vae = nn.Module()
    vae.config = SimpleNamespace(audio_channels=2)
    vae.decoder = TinyDecoder()
    vae.encoder = nn.Module()
    vae.encoder.conv1 = nn.Conv1d(2,4,1)
    vae.encoder.block = nn.ModuleList([nn.Identity()])
    return IADDecoder(vae,width=3,prompt_mode=prompt,vocal_mode=vocal)


class RoundTwo(unittest.TestCase):
    def test_frozen_gate_readout_uses_actual_labels_and_balances_songs_before_layers(self):
        weights = torch.zeros(5, len(TYPES))
        weights[:, TYPES.index('dark')] = log(3)
        weights[-1, TYPES.index('dark')] *= -1
        weights[:, TYPES.index('comp')] = -weights[:, TYPES.index('dark')]
        training, paths = {}, []
        with tempfile.TemporaryDirectory() as tmp:
            for variant, mode in [('prompt-vocal','labels'), ('no-prompt','null')]:
                path = Path(tmp) / (variant + '.pt')
                learned = {'extra.gate.weight': weights if mode == 'labels' else torch.ones_like(weights),
                           'extra.gate.bias': torch.zeros(5) if mode == 'labels' else torch.full((5,), -log(3))}
                torch.save(dict(schema=1, step=2000, learned=learned,
                                recipe=dict(seed=20333, prompt_mode=mode, vocal_mode='stem', torch_version=torch.__version__)), path)
                paths.append(path)
                training[variant] = dict(checkpoint_sha256=file_hash(path))
            gates = checkpoint_gates(reversed(paths), training, len(TYPES), file_hash)
            with self.assertRaisesRegex(ValueError, 'Missing a frozen checkpoint'):
                checkpoint_gates(paths[:1], training, len(TYPES), file_hash)
        labels = torch.cat([type_vector(names, 'cpu') for names in [('dark',), ('dark',), ('dark','comp')]])
        shifts, bias_gap, null_span = gate_shifts(labels, gates)
        self.assertAlmostEqual(bias_gap, 25., places=4)
        self.assertEqual(null_span, 0)
        items = [dict(row_id='a1', source_id='a'), dict(row_id='a2', source_id='a'), dict(row_id='b1', source_id='b')]
        def draws(n):
            return np.array([[0,0],[0,1],[1,0],[1,1]]) if n == 2 else np.array([[0]])
        rows = panel_responses(items, shifts, {'panel': {'a1','a2','b1'}, 'single_dark': {'a1','a2'}}, draws, 1)
        overall = next(r for r in rows if r['scope']=='panel' and r['layer']=='mean_of_five')
        self.assertEqual((overall['n_sources'],overall['n_pairs']), (2,3))
        self.assertAlmostEqual(overall['within_signed'], 7.5, places=4)
        self.assertAlmostEqual(overall['within_abs'], 12.5, places=4)
        self.assertAlmostEqual(overall['vs_no_prompt_abs'], 32.5, places=4)
        self.assertAlmostEqual(overall['within_abs_lo'], .9375, places=4)
        self.assertAlmostEqual(overall['within_abs_hi'], 24.0625, places=4)
        self.assertEqual(len([r for r in rows if r['scope']=='single_dark']), 1)

    def test_w0_gradients_and_state(self):
        net = model()
        z,x = torch.randn(2,2,9), torch.randn(2,2,18)
        labels = torch.cat([type_vector(['dark'],'cpu'),type_vector(['comp','volume'],'cpu')])
        stem = x*0.5
        self.assertTrue(torch.equal(net.vae.decoder(z),net(z,None,w=0)))
        self.assertTrue(torch.equal(net.vae.decoder(z),net(z,x,labels=labels,vocal=stem)))
        with torch.no_grad():
            net.adapters[0].out.weight.fill_(0.1)
            net.extra['vocal'][0].out.weight.fill_(0.1)
            net.extra['gate'].weight[:,TYPES.index('dark')].fill_(1)
        y = net(z,x,labels=labels,vocal=stem)
        y.square().mean().backward()
        self.assertGreater(net.extra['gate'].weight.grad.abs().sum().item(),0)
        self.assertGreater(net.extra['vocal'][0].out.weight.grad.abs().sum().item(),0)
        self.assertTrue(all(p.grad is None for p in net.vae.parameters()))
        other = model()
        other.load_learned_state(net.learned_state())
        self.assertTrue(torch.equal(y,other(z,x,labels=labels,vocal=stem)))
        self.assertFalse(torch.equal(y,other(z,x,labels=labels.flip(0),vocal=stem)))
        self.assertFalse(torch.equal(y,other(z,x,labels=labels,vocal=-stem)))

    def test_null_branches_keep_parameters_and_avoid_source_reads(self):
        null = model('null','null')
        self.assertEqual(null.architecture()['trainable_parameters'],model().architecture()['trainable_parameters'])
        row = {'row_id':'a','degradations':['dark']}
        data = SimpleNamespace(rows=[row])
        cache = Mock()
        inputs = Round2Inputs(null,data,'cpu',cache=cache)
        self.assertEqual(inputs.for_row(row,0,18),{})
        cache.window.assert_not_called()
        z,x = torch.randn(2,2,9), torch.randn(2,2,18)
        self.assertEqual(null(z,x).shape,x.shape)
        with self.assertRaises(ValueError):
            null(z,x,vocal=x)

    def test_native_crop_and_labels(self):
        net=model()
        row={'row_id':'a','degradations':['dark','comp']}
        data=SimpleNamespace(rows=[row])
        cache=Mock()
        cache.window.return_value=torch.ones(2,18)
        inputs=Round2Inputs(net,data,'cpu',cache=cache)
        result=inputs.for_coordinate({'variant_id':'a','start_sample':12,'frames':9})
        cache.window.assert_called_once_with(data,row,12,18)
        self.assertEqual(tuple(result['vocal'].shape),(1,2,18))
        self.assertEqual(result['labels'].sum().item(),2)
        with self.assertRaises(ValueError):
            type_vector(['unknown'],'cpu')

    def test_base_state_keeps_legacy_keys(self):
        net=model('off','off')
        self.assertEqual(set(net.learned_state()),set(net.adapters.state_dict()))
        self.assertNotIn('prompt_mode',net.architecture())

    def test_shuffle_takes_stem_from_donor_and_prompt_from_target(self):
        target = {'row_id': 'target', 'degradations': ['dark']}
        donor = {'row_id': 'donor', 'degradations': ['volume']}
        data = SimpleNamespace(rows=[target, donor])
        cache = Mock()
        stem = torch.ones(2, 18)
        cache.window.return_value = stem
        inputs = Round2Inputs(model(), data, 'cpu', cache=cache)

        result = inputs.for_row(target, 0, 18, waveform_row=donor)

        cache.window.assert_called_once_with(data, donor, 0, 18)
        self.assertTrue(torch.equal(result['labels'], type_vector(['dark'], 'cpu')))
        self.assertTrue(torch.equal(result['vocal'], stem[None]))


if __name__ == '__main__':
    unittest.main()
