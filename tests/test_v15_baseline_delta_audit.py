"""Paired uncertainty and missing-cell verdicts are essential audit behavior."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path('scripts/v15').resolve()))
from verify_baseline_deltas import independent_verdict, paired_interval


def test_paired_shift_has_no_sampling_uncertainty():
    # Arbitrary source variability cancels in a genuinely paired contrast.
    right = [1., 11., -8., 27., 2.]
    left = [x + 3. for x in right]
    assert paired_interval(left, right, repetitions=100) == [3., 3.]


def test_numerical_match_is_downgraded_for_device_deviation():
    rows = [{'input': 1., 'baseline': .5, 'paper_input': 1., 'paper_baseline': .5,
             'last_digit': .001, 'missing': False}]
    result = independent_verdict(rows)
    assert result['raw_level'] == 'khớp'
    assert result['level'] == 'khớp định tính'
    assert result['cells_within_tolerance'] == 2


def test_missing_value_cannot_be_declared_mismatch():
    result = independent_verdict([{'missing': True}])
    assert result['recognized'] is False
    assert result['level'] == 'chưa đủ dữ liệu để phán bảng'


def test_reversed_direction_blocks_qualitative_match():
    rows = [{'input': 1., 'baseline': 2., 'paper_input': 1., 'paper_baseline': .5,
             'last_digit': .001, 'missing': False}]
    result = independent_verdict(rows)
    assert result['level'] == 'không khớp'
    assert result['directions_match'] == 0
