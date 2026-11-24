"""Guard against changing a pinned result in the same first registry commit."""
import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path


def test_v15_staged_pin_is_checked_even_on_first_commit(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(Path('tools').resolve()))
    spec = importlib.util.spec_from_file_location('v15_guard', 'tools/precommit_integrity_v15.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    def git(*args):
        return subprocess.run(['git', *args], cwd=tmp_path, check=True, capture_output=True)
    git('init', '-q')
    (tmp_path/'registry').mkdir()
    (tmp_path/'metric.csv').write_text('score\n1\n')
    row = {'run_id':'r1', 'artifacts':[{'path':'metric.csv', 'sha256':hashlib.sha256(b'score\n1\n').hexdigest()}]}
    (tmp_path/'registry/v15-runs.jsonl').write_text(json.dumps(row)+'\n')
    git('add', '.')
    assert module.check(tmp_path) == []
    (tmp_path/'metric.csv').write_text('score\n2\n')
    git('add', 'metric.csv')
    assert any(e[1]=='v15_staged_pin_mismatch' for e in module.check(tmp_path))
