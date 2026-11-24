"""Protect the independent check against accepting wrong means or gates."""
import importlib.util
import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path('scripts/v15').resolve()))
spec = importlib.util.spec_from_file_location('full_aggregate_verifier',
                                             'scripts/v15/verify_full_aggregates.py')
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


def test_compensated_mean_retains_small_residual():
    assert audit.mean([1e16, 1., -1e16]) == 1 / 3


def test_independent_percentile_interpolates_and_bootstrap_keeps_constant():
    assert audit.percentile([20., 0., 10.], 25) == 5.
    assert audit.independent_bootstrap([3., 3., 3.], 9203, repetitions=20) == [3., 3.]
    assert len(audit.bootstrap_subset([str(i) for i in range(101)])) == 6


def test_headroom_distinguishes_best_system_mean_from_per_source_best():
    candidate, copy, model = [2., 2.], [3., 0.], [0., 3.]
    assert audit.headroom_value(candidate, copy, model, 'best_system_mean') == .5
    assert audit.headroom_value(candidate, copy, model, 'per_source_best') == -1.


def test_headroom_uses_the_paired_baseline_on_each_source():
    assert audit.headroom_value([5., 2.], [1., 3.], [2., 2.], 'Copy') == 1.5
    assert audit.headroom_value([5., 2.], [1., 3.], [2., 2.], 'SonicMaster') == 1.5
    assert audit.headroom_bootstrap([5., 2.], [1., 3.], [2., 2.], 'Copy', 15007) == [-1., 4.]
    assert audit.headroom_bootstrap([5., 2.], [1., 3.], [2., 2.], 'SonicMaster', 15007) == [0., 3.]


@pytest.mark.parametrize('actual,expected', [(1., 1.000001), (None, 0.), (float('nan'), 0.)])
def test_wrong_or_missing_aggregate_is_rejected(actual, expected):
    with pytest.raises(AssertionError):
        audit.close(actual, expected, 'synthetic error', [])


def test_gate_requires_same_reference_against_both_baselines():
    copy = dict(mel_ssim=.8, mr_stft=1., lsd=2., si_sdr=0., pq=7., fad_clap_v2=1.)
    model = dict(copy, mel_ssim=.5, mr_stft=.5)
    candidate = dict(copy, mel_ssim=.7, mr_stft=.7)
    means = {'alpha_0': copy, 'SonicMaster': model, 'candidate': candidate}
    assert audit.gate(means, 'candidate')['pass'] is False
    candidate['mel_ssim'] = .85
    assert audit.gate(means, 'candidate')['pass'] is True
    candidate['pq'] = 6.89
    assert audit.gate(means, 'candidate')['pass'] is False
