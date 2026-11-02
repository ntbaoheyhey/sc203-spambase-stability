import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import pytest
from msr_lab.research import audit_stems, claim_test_run, holm, paired_summary, validate_song_split

ROOT = Path(__file__).resolve().parents[1]


def test_holm_known_example_and_invalid_input():
    np.testing.assert_allclose(holm([.01, .04, .03]), [.03, .06, .06])
    assert holm([]) == []
    for values in [[np.nan], [-.1], [1.1], [[.1]]]:
        with pytest.raises(ValueError):
            holm(values)


def test_cluster_weighting_seed_zero_effect_and_leave_one_out():
    result = paired_summary([1, 1, 3], ['a', 'a', 'b'])
    assert result['mean_delta_db'] == 2
    assert result['clip_mean_delta_db'] == pytest.approx(5 / 3)
    assert result['leave_one_group_out_min_db'] == 1
    assert result['leave_one_group_out_max_db'] == 3
    assert result == paired_summary([1, 3], ['a', 'b']) | {
        'n_clips': 3, 'clip_mean_delta_db': 5 / 3, 'positive_clips': 3}
    zero = paired_summary([0, 0], ['a', 'b'])
    assert zero['wilcoxon_p'] == 1 and zero['rank_biserial'] == 0
    assert zero['paired_dz'] is None and zero['ci_contains_zero']
    assert paired_summary([1], ['a'])['leave_one_group_out_min_db'] is None
    for args in [([], []), ([1], []), ([np.inf], ['a']), ([1], ['']), ([1], [1])]:
        with pytest.raises(ValueError):
            paired_summary(*args)
    with pytest.raises(ValueError):
        paired_summary([1], ['a'], repeats=0)


def row(split, song):
    return {'split': split, 'song_id': song, 'song_id_verified': True,
        'song_id_source': 'https://example.org/fixture', 'clip_id': song + '-0',
        'stem': 'vocals', 'condition': 'DT0', 'mixture': 'data/mix.flac',
        'target': 'data/target.flac',
        'mixture_sha256': hashlib.sha256((song + 'mix').encode()).hexdigest(),
        'target_sha256': hashlib.sha256((song + 'target').encode()).hexdigest()}


def test_song_split_rejects_unknown_overlap_hashes_size_and_bad_paths():
    a, b = row('validation', 'a'), row('test', 'b')
    assert validate_song_split([a], [b], 1, 1)['verified']
    bad = [[], [a | {'split': 'test'}], [a | {'song_id_verified': False}],
        [a, a], [a | {'target': '../elsewhere'}], [a | {'mixture_sha256': 'bad'}]]
    for rows in bad:
        with pytest.raises(ValueError):
            validate_song_split(rows, [b], 1, 1)
    with pytest.raises(ValueError, match='Insufficient'):
        validate_song_split([a], [b])
    with pytest.raises(ValueError, match='Song overlap'):
        validate_song_split([a], [b | {'song_id': 'a'}], 1, 1)
    with pytest.raises(ValueError, match='Audio overlap'):
        validate_song_split([a], [b | {'target_sha256': a['target_sha256']}], 1, 1)


def test_actual_pilot_is_rejected_as_song_verified():
    rows = [[json.loads(s) for s in (ROOT / f'results/pilot_{split}/manifest.jsonl').read_text().splitlines()]
            for split in ['validation', 'test']]
    with pytest.raises(ValueError, match='Verified song identity'):
        validate_song_split(*rows)


def test_single_use_receipt_cannot_overwrite_or_retry(tmp_path):
    receipt = tmp_path / 'test.json'
    first = claim_test_run(receipt, {'threshold': .5}, 'a' * 40, 'b' * 64)
    assert json.loads(receipt.read_text()) == first
    with pytest.raises(FileExistsError):
        claim_test_run(receipt, {'threshold': 1}, 'a' * 40, 'b' * 64)
    assert json.loads(receipt.read_text()) == first
    with pytest.raises(ValueError):
        claim_test_run(receipt, {}, 'short', 'short')


def test_demo_qa_detects_silence_copy_length_and_rate():
    rng = np.random.default_rng(10)
    stems = {str(i): rng.normal(size=(2, 100)) for i in range(8)}
    rates = dict.fromkeys(stems, 44100)
    assert audit_stems(stems, rates, 100)['pass']
    stems['1'] = -stems['0']
    stems['2'] = np.zeros((2, 100))
    stems['3'] = np.full((2, 100), np.nan)
    stems['4'] = np.ones((2, 99))
    rates['5'] = 48000
    result = audit_stems(stems, rates, 100)
    assert not result['pass']
    assert any(p['duplicate_flag'] for p in result['pairs'])
    assert not next(r for r in result['stems'] if r['stem'] == '2')['non_silent']


def test_pilot_numbers_and_all_preserved_hashes():
    for name, record in json.loads((ROOT / 'results/review/preserved_pilot_files.json').read_text()).items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == record['sha256']
    for split, expected, positive in [('validation', -1.3005343567839485, 4), ('test', .13599483531113454, 7)]:
        with (ROOT / f'results/pilot_{split}/scores.csv').open() as stream:
            rows = list(csv.DictReader(stream))
        lookup = {(r['clip_id'], r['method']): float(r['si_sdr_db']) for r in rows}
        diffs = {r['clip_id']: float(r['si_sdr_db']) - lookup[r['clip_id'], 'base'] for r in rows if r['method'] == 'full'}
        assert np.mean(list(diffs.values())) == pytest.approx(expected, abs=1e-12)
        assert sum(d > 0 for d in diffs.values()) == positive
        if split == 'validation':
            assert min(diffs, key=diffs.get) == '215_DT0'
            assert diffs['215_DT0'] == pytest.approx(-11.445084453421416, abs=1e-12)
