"""Synthetic control-arm integrity: information boundary, capacity and gradients."""
import inspect
import unittest

import torch
from diffusers import AutoencoderOobleck

from sonic_panel.dft import DFTDecoder
from sonic_panel.fgd import FGDDecoder, PromptRouter


class DFTContracts(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(203)
        torch.set_num_threads(1)
        self.vae = AutoencoderOobleck(encoder_hidden_size=8, decoder_channels=8,
            decoder_input_channels=4, downsampling_ratios=[2, 4], channel_multiples=[1, 2])
        self.model = DFTDecoder(self.clone_decoder(), width=4, gate_groups=3)
        self.z = torch.randn(2, 4, 7)

    def clone_decoder(self):
        # weight_norm creates non-leaf weights: clone through the public state
        # contract instead of Python deepcopy, which cannot copy those tensors.
        vae = AutoencoderOobleck.from_config(self.vae.config)
        vae.decoder.load_state_dict(self.vae.decoder.state_dict())
        return vae.decoder

    def activate(self):
        for adapter in self.model.adapters:
            torch.nn.init.normal_(adapter.zero_out.weight, std=0.03)
            torch.nn.init.normal_(adapter.zero_out.bias, std=0.01)

    def test_only_latent_information_can_enter(self):
        self.assertEqual(set(inspect.signature(self.model.forward).parameters),
                         {'z', 'strength', 'no_gate'})
        with self.assertRaises(TypeError):
            self.model(self.z, waveform=torch.randn(2, 2, 56))
        with self.assertRaises(TypeError):
            self.model(self.z, prompts=['a', 'b'])
        self.activate()
        self.assertFalse(torch.equal(self.model(self.z), self.model(self.z + 0.1)))

    def test_identical_capacity_and_core_initialization(self):
        router = PromptRouter({'families': ['a', 'b', 'c'], 'clauses': {'fix': ['a']}})
        base_a, base_b = self.clone_decoder(), self.clone_decoder()
        torch.manual_seed(22)
        fgd = FGDDecoder(base_a, router, width=4)
        torch.manual_seed(22)
        dft = DFTDecoder(base_b, width=4, gate_groups=3)
        count = lambda m: sum(p.numel() for p in m.parameters() if p.requires_grad)
        self.assertEqual(count(fgd), count(dft))
        self.assertTrue(all(torch.equal(v, dft.adapters.state_dict()[k])
                            for k, v in fgd.adapters.state_dict().items()))

    def test_zero_init_and_trained_off_path_exact(self):
        reference = self.vae.decode(self.z).sample
        self.assertTrue(torch.equal(reference, self.model(self.z)))
        self.activate()
        self.assertTrue(torch.equal(reference, self.model(self.z, strength=0)))
        self.assertFalse(torch.equal(reference, self.model(self.z)))

    def test_all_control_parameters_used_and_base_frozen(self):
        self.activate()
        self.model.train()
        self.assertFalse(self.model.decoder.training)
        before = {k: v.clone() for k, v in self.model.decoder.state_dict().items()}
        optimizer = torch.optim.SGD([p for p in self.model.parameters() if p.requires_grad], lr=0.1)
        self.model(self.z).square().mean().backward()
        self.assertTrue(all(p.grad is None for p in self.model.decoder.parameters()))
        self.assertTrue(all(p.grad is not None and p.grad.abs().sum() > 0
                            for p in self.model.parameters() if p.requires_grad))
        self.assertTrue(torch.all(self.model.gate_logits.grad != 0))
        optimizer.step()
        self.assertTrue(all(torch.equal(before[k], v) for k, v in self.model.decoder.state_dict().items()))

    def test_adapter_round_trip_and_no_gate(self):
        self.activate()
        state = self.model.adapter_state_dict()
        self.assertFalse(any(k.startswith('decoder.') for k in state))
        other = DFTDecoder(self.clone_decoder(), width=4, gate_groups=3)
        missing, extra = other.load_state_dict(state, strict=False)
        self.assertFalse(extra)
        self.assertTrue(all(k.startswith('decoder.') for k in missing))
        self.assertTrue(torch.equal(self.model(self.z), other(self.z)))
        self.assertFalse(torch.equal(self.model(self.z), self.model(self.z, no_gate=True)))

    def test_invalid_inputs_and_unused_gate_refused(self):
        for value in [-0.1, 1.1, float('nan'), float('inf')]:
            with self.assertRaises(ValueError):
                self.model(self.z, strength=value)
        for z in [self.z[:0], self.z[..., :0], self.z * float('nan')]:
            with self.assertRaises(ValueError):
                self.model(z)
        with self.assertRaises(ValueError):
            DFTDecoder(self.clone_decoder(), gate_groups=1000)


if __name__ == '__main__':
    unittest.main()
