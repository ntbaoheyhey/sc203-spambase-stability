"""Completion receipts cannot authorize reporting with incomplete or test data."""
import importlib.util
import json
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / 'scripts' / 'v15'
sys.path.insert(0, str(SCRIPTS))
spec = importlib.util.spec_from_file_location('p1_followup', SCRIPTS / 'review_p1_followup.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def valid():
    return {'status': 'complete', 'sources': 329, 'test_scored': False,
            'FROZEN_SELECTION_created': False, 'gate_P1_full': 'FAIL',
            'passed_candidates': []}


@pytest.mark.parametrize('field,value', [('status', 'blocked'), ('sources', 328),
    ('test_scored', True), ('FROZEN_SELECTION_created', True),
    ('gate_P1_full', 'PASS'), ('passed_candidates', ['K4'])])
def test_invalid_completion_rejected(tmp_path, field, value):
    receipt = valid()
    receipt[field] = value
    path = tmp_path / 'result.json'
    path.write_text(json.dumps(receipt))
    with pytest.raises(AssertionError):
        module.validate_completion(path)


@pytest.mark.parametrize('gate,candidates', [('FAIL', []), ('PASS', ['K4'])])
def test_consistent_complete_receipt(tmp_path, gate, candidates):
    receipt = valid()
    receipt.update(gate_P1_full=gate, passed_candidates=candidates)
    path = tmp_path / 'result.json'
    path.write_text(json.dumps(receipt))
    assert module.validate_completion(path) == receipt
