"""Explicit, pre-outcome routing for new localisation score packages only."""
import json
from pathlib import Path

PLAN = Path('outputs/v29/provenance/scoring_account_plan.json')
ATTEMPTS = Path('outputs/v29/provenance/core_scoring_attempts.json')


def score_job(kind, part):
    if kind == 'core':
        return json.loads(ATTEMPTS.read_text())['jobs'][part]
    assert kind == 'supplement' and 0 <= part < 60
    return f'v29-test-supplement-p{part:02d}-r1'


def owner_for(kind, part):
    plan = json.loads(PLAN.read_text())
    assert kind in ['core', 'supplement']
    count = 30 if kind == 'core' else 60
    assert 0 <= part < count
    return plan['bundle_owners'][kind][part // 15]


def aggregate_owner():
    return json.loads(PLAN.read_text())['aggregate_owner']
