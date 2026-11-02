"""Provenance failures must preserve evidence and forbid silent reruns."""
import json
from pathlib import Path

import pytest

from msr_lab import provenance


def test_success_failure_and_exclusive_output(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(provenance, 'git', lambda *args: 'a' * 40 if args[0] == 'rev-parse' else '')
    with provenance.run_directory('success', 'fixture only', seed=203, packages=['numpy', 'not-a-real-package-sc203']) as record:
        assert record['status'] == 'running'
    record = json.loads(Path('success/run.json').read_text())
    assert record['status'] == 'completed' and record['elapsed_seconds'] >= 0
    assert record['versions']['not-a-real-package-sc203'] is None
    previous = provenance.sha256('success/run.json')
    with pytest.raises(FileExistsError):
        with provenance.run_directory('success', 'second attempt'):
            pytest.fail('Existing run must never execute')
    assert provenance.sha256('success/run.json') == previous
    with pytest.raises(RuntimeError):
        with provenance.run_directory('failed', 'fixture failure'):
            raise RuntimeError('simulated failure')
    failed = json.loads(Path('failed/run.json').read_text())
    assert failed['status'] == 'failed' and 'simulated failure' in failed['error']
    for path in ['../escape', tmp_path / 'absolute']:
        with pytest.raises(ValueError):
            with provenance.run_directory(path, 'invalid'):
                pytest.fail('Invalid output path')
