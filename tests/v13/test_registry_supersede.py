import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, 'tools')
from registry_check import REQUIRED, check
from precommit_integrity import check_staged, text_findings


def run(root, *args):
    return subprocess.check_output(['git', *args], cwd=root, stderr=subprocess.DEVNULL).decode().strip()


def fixture(tmp_path):
    run(tmp_path, 'init')
    run(tmp_path, 'config', 'user.email', 'fixture@example.invalid')
    run(tmp_path, 'config', 'user.name', 'Fixture')
    (tmp_path / 'registry').mkdir()
    (tmp_path / 'claims.md').write_text('original\n')
    row = {key: None for key in REQUIRED}
    digest = hashlib.sha256(b'original\n').hexdigest()
    row.update(run_id='old', kind='stat', parameters={}, metrics=[], artifacts=[{'path': 'claims.md', 'sha256': digest}])
    path = tmp_path / 'registry/runs.jsonl'
    path.write_text(json.dumps(row) + '\n')
    run(tmp_path, 'add', '.')
    run(tmp_path, 'commit', '-m', 'fixture')
    commit = run(tmp_path, 'rev-parse', 'HEAD')
    (tmp_path / 'claims.md').write_text('original\nappendix\n')
    new = dict(row, run_id='new', parent_run_id='old', supersedes='old', supersede_reason='Append audit; keep original blob')
    new['artifacts'] = [{'path': 'claims.md', 'sha256': hashlib.sha256((tmp_path / 'claims.md').read_bytes()).hexdigest()}]
    new['superseded_artifacts'] = [{'path': 'claims.md', 'sha256': digest, 'historical_commit': commit}]
    return path, new


def test_missing_supersede_rejects_changed_file(tmp_path):
    path, _ = fixture(tmp_path)
    assert check(path, root=tmp_path)['status'] == 'FAIL'
    run(tmp_path, 'add', '.')
    assert check_staged(tmp_path)


def test_valid_history_and_live_successor(tmp_path):
    path, new = fixture(tmp_path)
    with path.open('a') as stream:
        stream.write(json.dumps(new) + '\n')
    assert check(path, root=tmp_path)['status'] == 'clean'
    run(tmp_path, 'add', '.')
    assert not check_staged(tmp_path)
    (tmp_path / 'claims.md').write_text('tampered\n')
    assert check(path, root=tmp_path)['status'] == 'FAIL'


def test_reject_wrong_historical_commit(tmp_path):
    path, new = fixture(tmp_path)
    new['superseded_artifacts'][0]['historical_commit'] = '0' * 40
    with path.open('a') as stream:
        stream.write(json.dumps(new) + '\n')
    assert check(path, root=tmp_path)['status'] == 'FAIL'
    run(tmp_path, 'add', '.')
    assert check_staged(tmp_path)


def test_unknown_or_forward_supersede_rejected(tmp_path):
    path, new = fixture(tmp_path)
    new['supersedes'] = 'future'
    with path.open('a') as stream:
        stream.write(json.dumps(new) + '\n')
    assert check(path, root=tmp_path)['status'] == 'FAIL'


def test_staged_scan_rejects_raw_paths_and_secrets():
    assert text_findings(('/' + '/'.join(['Users', 'fixture', 'file.py'])).encode()) == ['absolute_path']
    assert text_findings(('gh' + 'p_' + 'x' * 30).encode()) == ['secret_pattern']
    assert not text_findings(b'<WORKTREE>/file.py <HOME>/.config/sc203')
    assert not text_findings(b'tests/kaggle/test_analysis.py')


def test_pinned_deletion_rejected(tmp_path):
    path, _ = fixture(tmp_path)
    (tmp_path / 'claims.md').unlink()
    run(tmp_path, 'add', '-A')
    assert check_staged(tmp_path)


def test_supersede_chain_checks_each_historical_version(tmp_path):
    path, new = fixture(tmp_path)
    with path.open('a') as stream:
        stream.write(json.dumps(new) + '\n')
    run(tmp_path, 'add', '.')
    run(tmp_path, 'commit', '-m', 'supersede once')
    middle = run(tmp_path, 'rev-parse', 'HEAD')
    (tmp_path / 'claims.md').write_text('version three\n')
    third = dict(new, run_id='third', parent_run_id='new', supersedes='new')
    third['superseded_artifacts'] = [{'path': 'claims.md', 'historical_commit': middle, 'sha256': new['artifacts'][0]['sha256']}]
    third['artifacts'] = [{'path': 'claims.md', 'sha256': hashlib.sha256(b'version three\n').hexdigest()}]
    with path.open('a') as stream:
        stream.write(json.dumps(third) + '\n')
    assert check(path, root=tmp_path)['status'] == 'clean'
    run(tmp_path, 'add', '.')
    assert not check_staged(tmp_path)


def test_staged_registry_rewrite_rejected(tmp_path):
    path, _ = fixture(tmp_path)
    path.write_text('')
    run(tmp_path, 'add', '.')
    assert check_staged(tmp_path)
