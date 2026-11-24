"""Numerical guard fixtures; executed remotely on Kaggle only."""
import unittest
import torch
from src.lanes.c4.eval.msr import at_48khz, multi_mel_snr, frechet_from_embeddings


class MSRTests(unittest.TestCase):
    observations = {}

    def setUp(self):
        t = torch.arange(48000, dtype=torch.float32)/48000
        tone = .2*torch.sin(2*torch.pi*440*t)+.1*torch.sin(2*torch.pi*970*t)
        self.audio = torch.stack([tone, -tone])

    def test_antiphase_stereo_preserved_and_noise_control(self):
        own = multi_mel_snr(self.audio, self.audio, 48000)
        noise = torch.randn(self.audio.shape, generator=torch.Generator().manual_seed(203))*.05
        perturbed = multi_mel_snr(self.audio, self.audio+noise, 48000)
        self.assertEqual(own['status'], 'VALID')
        self.assertEqual(len(own['channels']), 2)
        self.assertGreater(own['value'], perturbed['value'])
        self.assertEqual(own, multi_mel_snr(self.audio, self.audio, 48000))
        self.observations.update(self_reference=own, deterministic_noise=perturbed)

    def test_resampling_is_explicit_and_support_preserved(self):
        x = self.audio[:, :44100]
        y = at_48khz(x, 44100)
        self.assertEqual(tuple(y.shape), (2, 48000))
        receipt = multi_mel_snr(x, x, 44100)
        self.assertEqual(receipt['metric_sample_rate'], 48000)
        self.assertIsNotNone(receipt['resample'])

    def test_invalid_or_mismatched_audio_rejected(self):
        for x in [self.audio.T, self.audio[:, :10], self.audio*float('nan')]:
            with self.assertRaises(ValueError): at_48khz(x, 48000)
        for pred in [self.audio[:1], self.audio[:, :-1]]:
            with self.assertRaises(ValueError): multi_mel_snr(self.audio, pred, 48000)
        with self.assertRaises(ValueError):
            multi_mel_snr(self.audio, self.audio[:, :-1], 96000)
        with self.assertRaises(ValueError): at_48khz(self.audio, 0)

    def test_silent_reference_is_missing_not_zero(self):
        row = multi_mel_snr(self.audio*0, self.audio, 48000)
        self.assertEqual(row['status'], 'UNDEFINED_SILENT_REFERENCE')
        self.assertIsNone(row['value'])

    def test_fad_cannot_be_a_single_stereo_clip_score(self):
        emb = [[0., 1.], [1., 0.]]
        name = 'msrkit_transformers_clap_htsat_unfused_stereo_channels'
        row = frechet_from_embeddings(emb, emb, source_count=1, embedding_id=name)
        self.assertEqual(row['status'], 'INSUFFICIENT_COHORT')
        with self.assertRaises(ValueError):
            frechet_from_embeddings(emb, emb, source_count=2, embedding_id='c1_clap')


if __name__ == '__main__': unittest.main()
