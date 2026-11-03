"""Protect analysis units, leakage rejection and signed leave-one-out effects."""
import copy
import json
import runpy

import numpy as np
import pytest

module = runpy.run_path('scripts/v3/explore_validation.py')


def test_leave_out_keeps_sign_and_denominator():
    result = module['leave_out']([-10, 1, 3], ['bad', 'a', 'b'])
    assert result[0]['mean_delta_db'] == 2
    assert result[0]['shift_from_all_db'] == 4
    assert result[1]['mean_delta_db'] == -3.5
    assert all(r['n_remaining'] == 2 for r in result)


def test_bootstrap_equal_proxy_weights_and_repeatable_seeds():
    values, groups = [0, 0, 12], ['a', 'a', 'b']
    first = module['resample'](values, groups, 203)
    assert first == module['resample'](values, groups, 203)
    assert first['mean_delta_db'] == 6 and first['n_units'] == 2
    clip = module['resample'](values, ['x', 'y', 'z'], 203)
    assert clip['mean_delta_db'] == 4
    assert np.isfinite(first['ci_low_db']) and first['ci_low_db'] <= first['ci_high_db']


def test_validation_rejects_test_rows_missing_cells_and_nonfinite():
    rows = module['read_csv'](module['SCORES'])
    manifest = [json.loads(line) for line in module['MANIFEST'].read_text().splitlines()]
    assert len(module['validate'](rows, manifest)) == 60
    with pytest.raises(ValueError, match='Incomplete'):
        module['validate'](rows[:-1], manifest)
    bad = copy.deepcopy(rows)
    bad[0]['split'] = 'test'
    with pytest.raises(ValueError, match='Only validation'):
        module['validate'](bad, manifest)
    bad[0]['split'] = 'validation'
    bad[0]['si_sdr_db'] = 'nan'
    with pytest.raises(ValueError, match='nonfinite'):
        module['validate'](bad, manifest)
    bad[0]['si_sdr_db'] = rows[0]['si_sdr_db']
    bad[0]['group_id'] = 'invented'
    with pytest.raises(ValueError, match='Manifest mismatch'):
        module['validate'](bad, manifest)
