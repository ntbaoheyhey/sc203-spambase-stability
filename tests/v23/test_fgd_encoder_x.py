"""Synthetic contracts; execute only in the pinned Kaggle CPU runtime."""
import copy
import inspect
import unittest

import torch
from diffusers import AutoencoderOobleck

from sonic_panel.fgd import FGDDecoder, PromptRouter
from sonic_panel.fgd_encoder_x import EncoderXFGDDecoder, feature_receipt, verify_feature_reuse


TABLE = {'families': ['eq', 'reverb', 'stereo'], 'clauses': {
    'Fix the tone.': ['eq'], 'Remove the echo.': ['reverb'],
    'Make it more open.': ['eq', 'stereo']}}


class EncoderXContracts(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(203)
        torch.set_num_threads(1)
        self.vae = AutoencoderOobleck(encoder_hidden_size=128, decoder_channels=8,
            decoder_input_channels=4, downsampling_ratios=[2, 4], channel_multiples=[1, 2])
        self.model = EncoderXFGDDecoder(self.vae.encoder, self.vae.decoder, PromptRouter(TABLE))
        self.z = torch.randn(2, 4, 7)
        self.x = torch.randn(2, 2, 56)
        self.prompts = ['Fix the tone.', 'Remove the echo.']
        self.identity = dict(x_sha256='1' * 64, encoder_sha256='2' * 64,
                             start_sample=8, source_samples=80, hop=8)

    def activate(self):
        for adapter in self.model.adapters:
            torch.nn.init.normal_(adapter.zero_out.weight, std=0.03)
            torch.nn.init.normal_(adapter.zero_out.bias, std=0.01)

    def same_bits(self, a, b):
        self.assertTrue(torch.equal(a.view(torch.int32), b.view(torch.int32)))

    def test_zero_init_and_off_bypass_are_exact(self):
        expected = self.vae.decode(self.z).sample
        self.same_bits(expected, self.model(self.z, self.x, self.prompts))
        self.activate()
        self.same_bits(expected, self.model(self.z, None, None, strength=0))

    def test_frozen_encoder_and_decoder_survive_optimizer_step(self):
        self.model.train()
        self.activate()
        before = {k: v.clone() for k, v in self.model.state_dict().items()
                  if k.startswith(('encoder.', 'decoder.'))}
        optimizer = torch.optim.SGD([p for p in self.model.parameters() if p.requires_grad], lr=0.1)
        self.model(self.z, self.x, self.prompts).square().mean().backward()
        self.assertFalse(self.model.encoder.training)
        self.assertFalse(self.model.decoder.training)
        for module in (self.model.encoder, self.model.decoder):
            self.assertTrue(all(p.grad is None and not p.requires_grad for p in module.parameters()))
        optimizer.step()
        for k, v in before.items():
            self.same_bits(v, self.model.state_dict()[k])

    def test_all_active_adapter_parameters_receive_gradients(self):
        self.activate()
        self.model(self.z, self.x, self.prompts).square().mean().backward()
        for name, parameter in self.model.named_parameters():
            if parameter.requires_grad and name != 'gate.logits':
                self.assertIsNotNone(parameter.grad, name)
                self.assertGreater(parameter.grad.abs().sum().item(), 0, name)
        self.assertGreater(self.model.gate.logits.grad.abs().sum().item(), 0)

    def test_conditioner_uses_all_128_channels(self):
        self.activate()
        adapter = self.model.adapters[0]
        features = torch.randn(2, 128, 56, requires_grad=True)
        hidden = torch.randn(2, adapter.decoder_features.in_channels, 28)
        adapter(features, hidden).square().sum().backward()
        self.assertTrue(torch.all(features.grad.abs().sum(dim=(0, 2)) > 0))

    def test_changed_x_changes_features_and_output(self):
        self.activate()
        self.assertFalse(torch.equal(self.model.extract_x_features(self.x),
                                     self.model.extract_x_features(torch.zeros_like(self.x))))
        self.assertFalse(torch.equal(self.model(self.z, self.x, self.prompts),
                                     self.model(self.z, torch.zeros_like(self.x), self.prompts)))

    def test_target_and_hidden_labels_have_no_interface(self):
        names = set(inspect.signature(self.model.forward).parameters)
        self.assertEqual(names, {'z', 'waveform', 'prompts', 'strength', 'no_gate'})
        self.assertEqual(set(inspect.signature(self.model.extract_x_features).parameters), {'waveform'})
        with self.assertRaises(TypeError):
            self.model(self.z, self.x, self.prompts, clean=self.x)

    def test_unknown_prompt_bypasses_and_no_gate_works(self):
        self.activate()
        self.same_bits(self.vae.decode(self.z).sample,
                       self.model(self.z, self.x, ['', 'unrecognized']))
        self.assertFalse(torch.equal(self.vae.decode(self.z).sample,
                                     self.model(self.z, self.x, ['', 'unrecognized'], no_gate=True)))

    def test_feature_receipt_roundtrip_and_immutable_inputs(self):
        before = self.x.clone()
        features = self.model.extract_x_features(self.x)
        self.assertFalse(features.requires_grad)
        receipt = feature_receipt(features, **self.identity)
        verify_feature_reuse(features, receipt, **self.identity)
        self.same_bits(before, self.x)

    def test_corrupted_or_relabelled_features_reject(self):
        features = self.model.extract_x_features(self.x)
        receipt = feature_receipt(features, **self.identity)
        for field in ('x_sha256', 'encoder_sha256', 'tap', 'context', 'input_role', 'feature_sha256'):
            changed = dict(receipt, **{field: 'changed'})
            with self.assertRaises(ValueError):
                verify_feature_reuse(features, changed, **self.identity)
        changed = features.clone()
        changed[0, 0, 0] += 1
        with self.assertRaises(ValueError):
            verify_feature_reuse(changed, receipt, **self.identity)

    def test_window_alignment_and_context_are_explicit(self):
        full = torch.randn(2, 2, 80)
        window = full[..., 8:64]
        features = self.model.extract_x_features(window)
        full_features = self.model.extract_x_features(full)
        torch.testing.assert_close(features[..., 3:-3], full_features[..., 11:61], rtol=0, atol=0)
        self.assertFalse(torch.equal(features, full_features[..., 8:64]))
        for change in ({'start_sample': 7}, {'source_samples': 63}, {'hop': 0}):
            with self.assertRaises(ValueError):
                feature_receipt(features, **dict(self.identity, **change))

    def test_shape_dtype_and_strength_guards(self):
        for strength in (-1, 2, float('nan')):
            with self.assertRaises(ValueError):
                self.model(self.z, self.x, self.prompts, strength=strength)
        for bad in (self.x[..., :-1], self.x.double(), self.x * float('nan')):
            with self.assertRaises(ValueError):
                self.model(self.z, bad, self.prompts)

    def test_checkpoint_omits_both_frozen_modules(self):
        state = self.model.adapter_state_dict()
        self.assertTrue(state)
        self.assertTrue(all(not k.startswith(('encoder.', 'decoder.')) for k in state))
        self.assertEqual(set(state), {n for n, p in self.model.named_parameters() if p.requires_grad})

    def test_equal_capacity_on_pinned_architecture(self):
        vae = AutoencoderOobleck()
        table = {'families': ['type' + str(i) for i in range(19)], 'clauses': {'repair': ['type0']}}
        router = PromptRouter(table)
        torch.manual_seed(20261111)
        original = FGDDecoder(vae.decoder, router)
        torch.manual_seed(20261111)
        encoder_x = EncoderXFGDDecoder(vae.encoder, vae.decoder, router)
        count = lambda m: sum(p.numel() for p in m.parameters() if p.requires_grad)
        self.assertEqual(count(original), 182099)
        self.assertEqual(count(encoder_x), count(original))
        for old, new in zip(original.adapters, encoder_x.adapters):
            self.assertEqual(count(old.wave_features), count(new.wave_features))
            self.same_bits(old.decoder_features.weight, new.decoder_features.weight)
            self.same_bits(old.mix[0].weight, new.mix[0].weight)


if __name__ == '__main__':
    unittest.main()
