import numpy as np
import pytest

from sonic_panel.final_analysis import (
    adjust_and_decide,
    fad_comparison,
    sample_frechet,
    source_comparison,
)
from sonic_panel.metrics import frechet_distance


def test_svd_fad_matches_locked_recipe_with_repeated_bootstrap_sources():
    rng = np.random.default_rng(9203)
    target = rng.normal(size=(12, 32))
    candidate = target + rng.normal(size=target.shape) * .1
    for scale in (1, 1e-3, 1e-7):
        for sampled in [np.arange(12), rng.integers(12, size=12), np.zeros(12, dtype=int)]:
            assert sample_frechet(scale * candidate[sampled], scale * target[sampled]) == pytest.approx(
                frechet_distance(scale * candidate[sampled], scale * target[sampled]), abs=1e-10)
    assert sample_frechet(target, target) < 1e-10
    with pytest.raises(ValueError, match="finite"):
        sample_frechet([[np.nan], [1]], [[0], [1]])


def test_source_bootstrap_keeps_seeds_together_and_handles_undefined_pairs():
    baseline = np.zeros((8, 3))
    candidate = baseline + np.array([-.3, .1, .5])
    source_ids = [str(i) for i in range(8)]
    result = source_comparison(candidate, baseline, source_ids, "mel_ssim", resamples=100)
    assert result["n_sources"] == 8
    assert result["mean_delta"] == pytest.approx(.1)
    assert result["ci95"] == pytest.approx([.1, .1])
    assert result["p_unadjusted"] == pytest.approx(2 / 256)
    same = source_comparison(baseline, baseline, source_ids, "mel_ssim", resamples=100)
    assert same["p_unadjusted"] == 1
    candidate[0, 0] = np.nan
    missing = source_comparison(candidate, baseline, source_ids, "si_sdr", resamples=100)
    assert missing["excluded_sources"] == ["0"]
    assert missing["n_sources"] == 7


def test_fad_bootstrap_uses_all_seed_embeddings_and_holm_family():
    rng = np.random.default_rng(7)
    target = rng.normal(size=(8, 4))
    candidate = np.repeat(target[:, None], 3, axis=1)
    baseline = candidate + 1
    result = fad_comparison(candidate, baseline, target, resamples=100)
    assert result["mean_delta"] == pytest.approx(4)
    assert result["ci95"] == pytest.approx([4, 4])
    same = fad_comparison(candidate, candidate, target, resamples=100)
    assert same["mean_delta"] == 0
    assert same["p_unadjusted"] == 1
    source_result = {"metric": "mel_ssim", "status": "complete", "p_unadjusted": .03,
                     "mean_delta": .04, "ci95": [.01, .05]}
    final = adjust_and_decide([result, source_result], {"fad_clap": 0, "mel_ssim": 0},
                              {"fad_clap": .04, "mel_ssim": .02})
    assert all(record["holm_family_size"] == 2 for record in final)
    assert final[0]["practical_threshold"] == pytest.approx(.4)
    assert final[0]["p_holm"] == pytest.approx(2 / 101)
    assert final[1]["p_holm"] == .03
    assert all(record["supported_under_preregistered_rule"] for record in final)
