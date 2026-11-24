import numpy as np

from sonic_panel.metrics import frechet_distance
from sonic_panel.v7b_analysis import GramFrechet, PAIRED, compare


def test_gram_fad_preserves_cutoffs_repeated_sources_and_self_reference():
    rng = np.random.default_rng(51)
    a, b = rng.normal(size=(9, 24)), rng.normal(size=(9, 24))
    for scale in [1, 1e-3, 1e-7]:
        x, y = a * scale, b * scale
        for indices in [np.arange(9), np.array([1, 1, 1, 5, 5, 6, 7, 7, 8]), np.zeros(9, dtype=int)]:
            assert abs(GramFrechet(x, y)(indices) - frechet_distance(x[indices], y[indices])) < 1e-7
            assert abs(GramFrechet(x, x)(indices) - frechet_distance(x[indices], x[indices])) < 1e-7


def test_reference_specific_fad_threshold_and_directed_delta():
    a = {m: np.ones(5) for m in PAIRED}
    b = {m: np.zeros(5) for m in PAIRED}
    a.update(fad_value=0.04, fad_boot=np.repeat(0.04, 20))
    b.update(fad_value=0.1, fad_boot=np.repeat(0.1, 20))
    result = compare(a, b, {m: 0.1 for m in PAIRED}, np.tile(np.arange(5), (20, 1)))
    assert result['mel_ssim']['directed_delta'] == 1
    assert result['mr_stft']['directed_delta'] == -1
    assert result['fad_clap']['practical_win']
    assert np.isclose(result['fad_clap']['practical_threshold'], 0.01)
