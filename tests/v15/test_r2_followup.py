"""Reporting must stop on failed audits, expired authority, or sent intents."""
import json
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path('scripts/v15').resolve()))
import review_r2_followup as followup


def test_audit_failure_prevents_reports_and_preserves_blocker(tmp_path, monkeypatch):
    monkeypatch.setattr(followup.c, 'OUT', tmp_path)
    monkeypatch.setattr(followup.c, 'launch', lambda *a, **k: {'start': time.monotonic()})
    monkeypatch.setattr(followup.c, 'mutex', lambda *a: SimpleNamespace(close=lambda: None))
    monkeypatch.setattr(followup.c, 'record', lambda *a, **k: None)
    prerequisite = tmp_path / 'r2-alt-analysis-wrapper-result.json'
    prerequisite.write_text(json.dumps({'returncode': 0}))
    called = []

    def fail(name, *args):
        called.append(name)
        raise AssertionError('Synthetic aggregate mismatch')

    monkeypatch.setattr(followup, 'run_once', fail)
    followup.main()
    result = json.loads((tmp_path / 'r2-review-followup-result.json').read_text())
    assert called == ['baseline-aggregate-slot-wrapper']
    assert result['status'] == 'blocked'
    assert 'Synthetic aggregate mismatch' in result['reason']
    assert result['final_z'] is False


def test_deadline_prevents_dispatch_intent(tmp_path, monkeypatch):
    monkeypatch.setattr(followup.c, 'OUT', tmp_path)
    monkeypatch.setattr(followup.c, 'stop', lambda: None)
    monkeypatch.setattr(followup.c, 'now', lambda: '2026-11-09T00:00:01+00:00')
    with pytest.raises(AssertionError, match='deadline'):
        followup.run_once('never', 'never.py')
    assert not list(tmp_path.iterdir())


def test_existing_intent_is_never_replayed(tmp_path, monkeypatch):
    monkeypatch.setattr(followup.c, 'OUT', tmp_path)
    monkeypatch.setattr(followup.c, 'stop', lambda: None)
    monkeypatch.setattr(followup.c, 'now', lambda: '2026-11-08T08:00:00+00:00')
    intent = tmp_path / 'sent-dispatch-intent.json'
    intent.write_text('retained original intent')
    with pytest.raises(AssertionError, match='no retry'):
        followup.run_once('sent', 'never.py')
    assert intent.read_text() == 'retained original intent'
