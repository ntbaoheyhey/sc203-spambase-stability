import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import numpy as np
import torch

from sonic_panel.fgd_contracts import decoded_audio_digest, first_seen_receipt, verify_stored_shard, require_codec_branch
from sonic_panel.fgd_training import RestorationLoss, condition_augmentation, perturbed_clean_latents


class PreparationContracts(unittest.TestCase):
    def test_shard_identity_and_split_are_required(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'synthetic-asset'
            path.write_bytes(b'synthetic SC203 unit fixture')
            pin = dict(size=path.stat().st_size, expected_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                       whole_shard_download_allowed=True, stored_shard_official_rows={'train': 7})
            self.assertEqual(verify_stored_shard(path, pin)['status'], 'VERIFIED_LFS_BYTES')
            with self.assertRaises(ValueError):
                verify_stored_shard(path, dict(pin, stored_shard_official_rows={'train': 7, 'test': 1}))
            path.write_bytes(b'corrupt')
            with self.assertRaises(ValueError):
                verify_stored_shard(path, pin)

    def test_first_seen_audio_is_immutable(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'receipt.json'
            identity = decoded_audio_digest(np.zeros((32, 2)), 44100)
            self.assertEqual(first_seen_receipt(path, identity), first_seen_receipt(path, identity))
            changed = decoded_audio_digest(np.ones((32, 2)), 44100)
            with self.assertRaises(ValueError):
                first_seen_receipt(path, changed)
            self.assertEqual(json.loads(path.read_text()), identity)

    def test_missing_phase_r_cannot_open_training(self):
        with self.assertRaises(ValueError):
            require_codec_branch(None, None)

    def test_loss_identity_and_finite_gradient(self):
        torch.set_num_threads(1)
        torch.manual_seed(203)
        criterion = RestorationLoss()
        clean = torch.randn(2, 2, 4096)*0.05
        identity, parts = criterion(clean, clean)
        self.assertEqual(identity.item(), 0)
        pred = (clean + 0.001 * torch.randn_like(clean)).requires_grad_(True)
        loss, parts = criterion(pred, clean)
        self.assertEqual(set(parts), {'mr_stft', 'mel_l1', 'waveform_l1'})
        loss.backward()
        self.assertTrue(torch.isfinite(pred.grad).all())
        self.assertGreater(loss.item(), 0)

    def test_condition_roles_noise_rms_and_clean_target_unchanged(self):
        torch.manual_seed(203)
        x, clean = torch.randn(3, 2, 4096), torch.randn(3, 2, 4096)
        saved = clean.clone()
        result = condition_augmentation(x, clean, torch.tensor([0, 1, 2]), torch.Generator().manual_seed(4))
        self.assertTrue(torch.equal(result[0], x[0]))
        self.assertTrue(torch.equal(result[1], clean[1]))
        self.assertTrue(torch.equal(clean, saved))
        self.assertAlmostEqual(result[2].square().mean().item(), x[2].square().mean().item(), places=6)

    def test_noise_reproducibility_and_sigma_required(self):
        value = torch.ones(2, 64, 4)
        a = perturbed_clean_latents(value, 0.2, torch.Generator().manual_seed(7))
        b = perturbed_clean_latents(value, 0.2, torch.Generator().manual_seed(7))
        self.assertTrue(torch.equal(a, b))
        with self.assertRaises(ValueError):
            perturbed_clean_latents(value, None, torch.Generator())
