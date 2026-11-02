"""Synthetic software fixtures only: never research or confirmatory evidence."""
import copy
import json
from pathlib import Path

import numpy as np
import pytest

from msr_lab.degradation import conditions, degrade, stable_seed, waveform_hash
from msr_lab.gate import features, predict, select_gate, song_folds
from msr_lab.statistics_v3 import complete_song_deltas, family_summary, power_curve, wilson_lower

CONFIG = json.loads((Path(__file__).resolve().parents[1] / 'configs/research_v3.json').read_text())


def test_degradation_reproducible_snr_and_unmodified_targets():
    x = np.random.default_rng(4).normal(size=(2, 4096))
    saved = x.copy()
    grid = conditions(CONFIG)
    assert len(grid) == 19 and len({c['id'] for c in grid}) == 19
    clean, meta = degrade(x, 44100, grid[0], 203, 'fixture', 'clip')
    np.testing.assert_array_equal(clean, x)
    assert meta['achieved_snr_db'] is None
    for condition in grid[1:]:
        y, meta = degrade(x, 44100, condition, 203, 'fixture', 'clip')
        y2, meta2 = degrade(x, 44100, condition, 203, 'fixture', 'clip')
        np.testing.assert_array_equal(y, y2)
        assert meta == meta2 and meta['achieved_snr_db'] == pytest.approx(condition['snr_db'], abs=1e-10)
        assert waveform_hash(y) == meta['output_sha256']
    np.testing.assert_array_equal(x, saved)
    assert stable_seed(203, 'a', 'b') != stable_seed(203, 'b', 'a')
    assert not np.array_equal(degrade(x, 44100, grid[-1], 203, 'fixture', 'clip')[0], degrade(x, 44100, grid[-1], 1203, 'fixture', 'clip')[0])


def test_degradation_rejects_invalid_audio_and_conditions():
    grid = conditions(CONFIG)
    x = np.ones((2, 2048))
    for bad in [np.ones(4), np.ones((1, 2048)), np.full_like(x, np.nan)]:
        with pytest.raises(ValueError):
            degrade(bad, 44100, grid[0], 203, 'song', 'clip')
    for condition in [grid[1] | {'noise': 'unknown'}, grid[1] | {'rt60_seconds': -1}, grid[1] | {'snr_db': None}, grid[1] | {'snr_db': np.inf}]:
        with pytest.raises(ValueError):
            degrade(x, 44100, condition, 203, 'song', 'clip')
    with pytest.raises(ValueError):
        degrade(x, 0, grid[0], 203, 'song', 'clip')
    with pytest.raises(ValueError, match='silent'):
        degrade(x*0, 44100, grid[1], 203, 'song', 'clip')
    assert len(conditions(CONFIG | {'clean_control': False})) == 18


def test_complete_cells_do_not_reweight_or_hide_missingness():
    clips = {'a': ['a1', 'a2'], 'b': ['b1']}
    rows = [dict(song_id=s, clip_id=c, condition=d, seed=k, delta_db=1 if s == 'a' else 3)
            for s, cs in clips.items() for c in cs for d in ['clean', 'noise'] for k in [203, 1203]]
    means, excluded = complete_song_deltas(rows, clips, ['clean', 'noise'], [203, 1203])
    assert means == {'a': 1., 'b': 3.} and not excluded
    assert np.mean(list(means.values())) == 2  # not row-weighted 5/3
    missing, excluded = complete_song_deltas(rows[:-1], clips, ['clean', 'noise'], [203, 1203])
    assert missing == {'a': 1.} and excluded[0]['missing_cells'] == 1
    rows[-1]['delta_db'] = None
    assert complete_song_deltas(rows, clips, ['clean', 'noise'], [203, 1203])[1][0]['inactive_or_invalid_cells'] == 1
    for bad_rows, bad_clips in [(rows+rows[:1], clips), ([rows[0] | {'condition': 'unplanned'}], clips), ([], {}), ([], {'a': []})]:
        with pytest.raises(ValueError):
            complete_song_deltas(bad_rows, bad_clips, ['clean', 'noise'], [203, 1203])


def test_family_holm_includes_zero_and_negative_endpoints():
    keys = [f'fixture-{i}' for i in range(16)]
    endpoints = {key: {'song_deltas': {f's{j}': 1. for j in range(20)}, 'null_db': 0} for key in keys}
    endpoints[keys[0]]['song_deltas'] = {f's{j}': 0. for j in range(20)}
    endpoints[keys[1]]['null_db'] = .5
    endpoints[keys[2]]['song_deltas'] = {f's{j}': -4. for j in range(20)}
    result = family_summary(endpoints, keys, repeats=100)
    assert result[0]['primary_p'] == result[0]['p_holm'] == 1
    assert result[1]['positive_claim_supported'] and result[2]['negative_claim_supported']
    assert result[2]['severe_harm_song_fraction'] == 1
    assert len(result) == 16
    with pytest.raises(ValueError):
        family_summary({}, keys)
    for field, value in [('song_deltas', {'only': 1}), ('null_db', 7)]:
        bad = copy.deepcopy(endpoints)
        bad[keys[0]][field] = value
        with pytest.raises(ValueError):
            family_summary(bad, keys)


def test_power_simulation_is_seeded_not_a_claimed_sample_size():
    values = [-2, -1, 0, 1, 2]
    a = power_curve(values, [20, 50], repeats=100)
    assert a == power_curve(values, [20, 50], repeats=100, batch=10)
    b = power_curve(values, [20, 50], repeats=100, null_db=.5)
    assert [r['successes'] for r in a] == [r['successes'] for r in b]
    assert 0 <= wilson_lower(80, 100) < .8
    for args in [([], [50]), ([1]*4, [50]), ([np.nan]*5, [50]), (values, []), (values, [1])]:
        with pytest.raises(ValueError):
            power_curve(*args, repeats=10)
    with pytest.raises(ValueError):
        wilson_lower(3, 2)


def test_features_target_free_and_silent_input_finite():
    x = np.random.default_rng(44).normal(size=(2, 4096))
    f = features(x, x, x)
    assert f.shape == (5,) and f[0] == 0 and f[-1] == pytest.approx(1)
    assert 0 <= f[2] <= 1 and 0 <= f[3] <= .5
    assert np.isfinite(features(x*0, x*0, x*0)).all()
    with pytest.raises(ValueError):
        features(x, x[:, :-1], x)


def test_gate_song_isolation_test_rejection_and_fallback():
    songs = [f'fixture{i}' for i in range(25) for _ in range(2)]
    folds = song_folds(songs)
    assert all(len(set(folds[np.array(songs) == s])) == 1 for s in songs)
    perm = np.arange(len(songs))[::-1]
    np.testing.assert_array_equal(song_folds(np.array(songs)[perm]), folds[perm])
    with pytest.raises(ValueError):
        song_folds(['few'])
    with pytest.raises(ValueError):
        song_folds(['']*25)
    x = np.zeros((50, 5))
    splits = ['train']*30 + ['validation']*20
    result = select_gate(x, -np.ones(50), songs, splits, CONFIG)
    assert result['winner']['kind'] == 'base' and result['selection_score_db'] == 0
    positive = select_gate(x, np.ones(50), songs, splits, CONFIG)
    assert positive['winner'] == {'kind': 'rule', 'value': 0}  # deterministic tie
    assert predict(positive['winner'], x).all()
    for data, ds, ss, cfg in [(x, np.ones(50), ['test']*50, CONFIG), (x, np.ones(49), splits, CONFIG), (x, np.ones(50), splits, CONFIG | {'gate_features': []})]:
        with pytest.raises(ValueError):
            select_gate(data, ds, songs, ss, cfg)


def test_learned_gate_uses_fold_fit_scaler_and_real_out_of_fold_predictions():
    # LSD cannot separate cases; another input-only feature can. All folds
    # contain both labels, with a development-only fixture sign pattern.
    songs = [f'fixture{i}' for i in range(30) for _ in range(2)]
    x = np.zeros((60, 5))
    x[:, 1] = np.tile([-10., 10.], 30)
    delta = np.tile([-4., 2.], 30)
    cfg = CONFIG | {'logistic_C': [.1], 'tree_max_depth': [1]}
    result = select_gate(x, delta, songs, ['validation']*60, cfg)
    assert result['winner']['kind'] == 'logistic' and result['selection_score_db'] == 1
    assert len(result['winner']['models']) == 3
    np.testing.assert_array_equal(predict(result['winner'], x), delta > 0)
    for candidate in result['candidates']:
        if candidate['kind'] == 'tree':
            assert candidate['held_out_song_mean_delta_db'] == 1
