import numpy as np
import pytest

from sonic_panel.metrics import paired_metrics, frechet_distance, clap_embedding


def test_target_sanity_and_scale_invariant_sdr():
    target = np.random.default_rng(5).normal(size=(2, 8192)).astype(np.float32) * 0.1
    same = paired_metrics(target, target)
    assert same["mel_ssim"] == pytest.approx(1)
    assert same["mr_stft"] == 0
    assert same["lsd"] == 0
    assert same["si_sdr"] == 100
    assert same["si_sdr_status"] == "positive_infinity_capped"
    scaled = paired_metrics(target * 0.5, target)
    assert scaled["si_sdr"] == 100
    assert scaled["lsd"] == pytest.approx(20 * np.log10(2), abs=1e-4)
    assert scaled["mr_stft"] > 0
    silent = paired_metrics(target, np.zeros_like(target))
    assert silent["si_sdr"] is None
    assert silent["si_sdr_status"] == "undefined_silent_target"


def test_fad_self_distance_and_translation():
    embeddings = np.random.default_rng(3).normal(size=(8, 12))
    assert frechet_distance(embeddings, embeddings) < 1e-7
    assert frechet_distance(embeddings + 2, embeddings) == pytest.approx(48, abs=1e-6)
    with pytest.raises(ValueError):
        frechet_distance(embeddings[:1], embeddings[:1])


def test_clap_crops_and_padding_are_deterministic():
    class RecordingModel:
        def get_audio_embedding_from_data(self, crops, use_tensor):
            self.crops = crops
            return np.array([[3., 4.], [0., 2.], [5., 0.]])

    model = RecordingModel()
    embedding = clap_embedding(model, np.ones((2, 44100 * 21), dtype=np.float32))
    assert model.crops.shape == (3, 480000)
    assert np.all(model.crops[2, 48000:] == 0)
    assert embedding == pytest.approx(np.array([1.6, 1.8]) / 3)
