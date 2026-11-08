"""Extend the existing staged-file checks to the append-only v15 registry."""
import hashlib
import json
import subprocess
from precommit_integrity import check_staged, check_registry, git


def check(root='.'):
    errors = check_staged(root)
    changed = git(root, 'diff', '--cached', '--name-only', '-z').decode().split('\0')
    registry = 'registry/v15-runs.jsonl'
    errors.extend(check_registry(root, registry, changed))
    try:
        rows = [json.loads(line) for line in git(root, 'show', ':' + registry).splitlines() if line]
    except subprocess.CalledProcessError:
        return errors
    historical = {(row['supersedes'], a['path']) for row in rows if row.get('supersedes')
                  for a in row.get('superseded_artifacts', [])}
    tracked = set(git(root, 'ls-files', '-z').decode().split('\0'))
    for row in rows:
        for artifact in row.get('artifacts', []) + row.get('metrics', []):
            path = artifact['path']
            if path not in tracked or (row['run_id'], path) in historical:
                continue
            try:
                actual = hashlib.sha256(git(root, 'show', ':' + path)).hexdigest()
            except subprocess.CalledProcessError:
                actual = None
            if actual != artifact['sha256']:
                errors.append([path, 'v15_staged_pin_mismatch', row['run_id']])
    return errors


if __name__ == '__main__':
    errors = check()
    print(json.dumps({'status': 'FAIL' if errors else 'PASS', 'errors': errors}))
    raise SystemExit(bool(errors))
