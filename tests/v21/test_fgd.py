"""Synthetic CPU contracts, independent of all scientific audio/metric caches."""
import unittest

import torch
from diffusers import AutoencoderOobleck

from sonic_panel.fgd import FGDDecoder, PromptRouter


TABLE = {'families': ['eq', 'reverb', 'stereo'], 'clauses': {
    'Fix the tone.': ['eq'], 'Remove the echo.': ['reverb'],
    'Make it more open.': ['eq', 'stereo'],
}}


class FGDContracts(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(203)
        torch.set_num_threads(1)
        self.vae = AutoencoderOobleck(encoder_hidden_size=8, decoder_channels=8,
            decoder_input_channels=4, downsampling_ratios=[2, 4], channel_multiples=[1, 2])
        self.router = PromptRouter(TABLE)
        self.model = FGDDecoder(self.vae.decoder, self.router, width=4)
        self.z = torch.randn(2, 4, 7)
        self.x = torch.randn(2, 2, 56)
        self.prompts = ['Fix the tone.', 'Remove the echo.']

    def activate(self):
        for adapter in self.model.adapters:
            torch.nn.init.normal_(adapter.zero_out.weight, std=0.03)
            torch.nn.init.normal_(adapter.zero_out.bias, std=0.01)

    def test_zero_strength_is_bit_exact_after_nonzero_weights(self):
        self.activate()
        expected = self.vae.decode(self.z).sample
        actual = self.model(self.z, None, None, strength=0)
        self.assertTrue(torch.equal(expected, actual))

    def test_zero_initialized_active_path_is_bit_exact(self):
        self.assertTrue(torch.equal(self.vae.decode(self.z).sample,
                                   self.model(self.z, self.x, self.prompts)))
        for adapter in self.model.adapters:
            self.assertEqual(torch.count_nonzero(adapter.zero_out.weight).item(), 0)
            self.assertEqual(torch.count_nonzero(adapter.zero_out.bias).item(), 0)

    def test_frozen_base_and_adapter_gradient(self):
        self.model.train()
        self.assertFalse(self.model.decoder.training)
        before = {k: v.detach().clone() for k, v in self.model.decoder.state_dict().items()}
        optimizer = torch.optim.SGD([p for p in self.model.parameters() if p.requires_grad], lr=0.1)
        loss = (self.model(self.z, self.x, self.prompts) - torch.randn_like(self.x)).square().mean()
        loss.backward()
        self.assertTrue(all(p.grad is None for p in self.model.decoder.parameters()))
        self.assertTrue(all(a.zero_out.weight.grad.abs().sum() > 0 for a in self.model.adapters))
        optimizer.step()
        self.assertTrue(all(torch.equal(before[k], v) for k, v in self.model.decoder.state_dict().items()))
        self.assertTrue(all(not k.startswith('decoder.') for k in self.model.adapter_state_dict()))

    def test_earlier_injection_and_gate_receive_gradient(self):
        self.activate()
        self.model(self.z, self.x, self.prompts).square().mean().backward()
        self.assertGreater(self.model.adapters[0].wave_features[0].weight.grad.abs().sum().item(), 0)
        self.assertGreater(self.model.gate.logits.grad.abs().sum().item(), 0)

    def test_waveform_changes_active_output(self):
        self.activate()
        a = self.model(self.z, self.x, self.prompts)
        b = self.model(self.z, torch.zeros_like(self.x), self.prompts)
        self.assertFalse(torch.equal(a, b))

    def test_prompt_routes_and_unknown(self):
        route = self.router.parse('FIX the tone! Also remove the echo.')
        self.assertEqual(route.families, ('eq', 'reverb'))
        self.assertTrue(route.known)
        self.assertTrue(self.router.parse('Make it more open.').ambiguous)
        self.assertFalse(self.router.parse('Fix the tone, and preserve something unknown.').known)
        self.assertFalse(self.router.parse('').known)

    def test_conservative_gate_and_unknown_exact_bypass(self):
        self.activate()
        with torch.no_grad():
            self.model.gate.logits.copy_(torch.tensor([2.0, -2.0, 0.0]))
        gate = self.model.gate(['Fix the tone and remove the echo.'])
        self.assertTrue(torch.equal(gate.flatten(), torch.tensor([-2.0]).sigmoid()))
        self.assertTrue(torch.equal(self.vae.decode(self.z).sample,
                                   self.model(self.z, self.x, ['', 'unseen command'])))

    def test_shape_and_strength_guards(self):
        for strength in [float('nan'), -0.1, 1.1]:
            with self.assertRaises(ValueError):
                self.model(self.z, self.x, self.prompts, strength=strength)
        with self.assertRaises(ValueError):
            self.model(self.z, self.x[..., :-1], self.prompts)
        with self.assertRaises(ValueError):
            self.model(self.z, self.x, ['Fix the tone.'])


if __name__ == '__main__':
    unittest.main()
