"""Check source-paired resampling and table unit conversion before real results."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest


def module():
    spec = importlib.util.spec_from_file_location('aggregate_v8', Path('scripts/v8/aggregate_r2.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_scalar_ci_keeps_pairing_scale_and_resumes(tmp_path):
    m = module()
    m.OUT = tmp_path
    rows = [{'id': str(i)} for i in range(8)]
    metrics = {role: [{'kl': i / 1000 + offset} for i in range(8)]
               for role, offset in [('baseline', .001), ('input', .003), ('target', 0)]}
    mask = np.array([True, False] * 4)
    result = m.scalar_cell('unit', rows, metrics, mask, 'kl', 1000)
    assert result['n_sources'] == 4
    assert result['baseline']['mean'] == 4
    np.testing.assert_allclose(result['delta_baseline_minus_input_ci95'], [-2, -2])
    assert m.scalar_cell('unit', rows, metrics, mask, 'kl', 1000) == result
    metrics['input'][0]['kl'] = .5
    with pytest.raises(AssertionError):
        m.scalar_cell('unit', rows, metrics, mask, 'kl', 1000)


def test_compare_uses_paper_last_digit_and_never_fills_missing():
    m = module()
    paper = {'baseline': 1.506, 'input': 5.122, 'last_digit': .001}
    data = {'n_sources': 8, 'baseline': {'mean': 1.506, 'ci95': [1, 2]},
            'input': {'mean': 5.122, 'ci95': [4, 6]}}
    result = m.compare('clip_x1000', data, paper)
    assert result['decimals'] == 3
    assert result['baseline_matches'] and result['input_matches']
    assert result['direction_matches']
    data['input']['mean'] = None
    assert m.compare('clip_x1000', data, paper)['missing']
