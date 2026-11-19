"""Explicit, pre-outcome routing for new localisation score packages only."""
import json
from pathlib import Path

PLAN = Path('outputs/v29/provenance/scoring_account_plan.json')


def owner_for(kind, part):
    plan = json.loads(PLAN.read_text())
    assert kind in ['core', 'supplement']
    count = 30 if kind == 'core' else 60
    assert 0 <= part < count
    return plan['bundle_owners'][kind][part // 15]


def aggregate_owner():
    return json.loads(PLAN.read_text())['aggregate_owner']
