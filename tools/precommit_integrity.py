"""Check staged text and enforce immutable registry-pinned files.

Invoke via git -c core.hooksPath=.githooks commit. No global hook configuration.
"""
import hashlib
import json
import re
import subprocess
from pathlib import Path

ABSOLUTE = re.compile(r'(?<![\w./<>])/(?:Users|home|kaggle|private|tmp)/')
SECRET = re.compile(r'(?:gh[pousr]_|github_pat_|hf_|KGAT_)[A-Za-z0-9_\-]{20,}')


def text_findings(data):
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        return []
    if '\0' in text:
        return []
    # The verbatim v32 request uses this literal placeholder to prohibit real
    # host paths. It is an instructional example, never a filesystem location.
    text = text.replace('`/Users/...`', '`<host-path placeholder>`')
    return [name for name, pattern in [('absolute_path', ABSOLUTE), ('secret_pattern', SECRET)] if pattern.search(text)]


def git(root, *args):
    return subprocess.check_output(['git', *args], cwd=root, stderr=subprocess.DEVNULL)


def check_staged(root='.'):
    errors = []
    paths = git(root, 'diff', '--cached', '--name-only', '--diff-filter=ACMRD', '-z').decode().split('\0')
    present = git(root, 'diff', '--cached', '--name-only', '--diff-filter=ACMR', '-z').decode().split('\0')
    for path in filter(None, present):
        for finding in text_findings(git(root, 'show', ':' + path)):
            errors.append([path, finding])
    for registry in ('registry/runs.jsonl', 'registry/v14-runs.jsonl'):
        errors.extend(check_registry(root, registry, paths))
    return errors


def check_registry(root, registry, paths):
    errors = []
    try:
        new = git(root, 'show', ':' + registry)
    except subprocess.CalledProcessError:
        if registry in paths:
            errors.append([registry, 'registry_deleted'])
        return errors
    try:
        old = git(root, 'show', 'HEAD:' + registry)
    except subprocess.CalledProcessError:
        old = b''
    if not new.startswith(old):
        errors.append([registry, 'not_append_only'])
        return errors
    old_rows = [json.loads(line) for line in old.splitlines() if line]
    additions = [json.loads(line) for line in new[len(old):].splitlines() if line]
    seen = set()
    targets = set()
    for row in old_rows + additions:
        target = row.get('supersedes')
        if target is not None:
            if target not in seen or target in targets:
                errors.append([row['run_id'], 'unknown_forward_or_forked_supersede'])
            targets.add(target)
        if row['run_id'] in seen:
            errors.append([row['run_id'], 'duplicate_run_id'])
        seen.add(row['run_id'])
    historical_pins = {(r['supersedes'], a['path']) for r in old_rows if r.get('supersedes') for a in r.get('superseded_artifacts', [])}
    new_supersedes = {r.get('supersedes'): r for r in additions if r.get('supersedes')}
    for row in old_rows:
        for artifact in row.get('artifacts', []) + row.get('metrics', []):
            path = artifact['path']
            # Only this explicit historical artifact is superseded; other pins
            # on the predecessor remain immutable.
            if (row['run_id'], path) in historical_pins:
                continue
            try:
                current = hashlib.sha256(git(root, 'show', ':' + path)).hexdigest()
            except subprocess.CalledProcessError:
                # Large local-only artefacts are not part of the staged tree.
                if path not in paths:
                    continue
                current = None
            if current == artifact['sha256']:
                continue
            successor = new_supersedes.get(row['run_id'])
            if not successor:
                errors.append([path, 'pinned_artifact_changed_without_supersede'])
                continue
            evidence = [e for e in successor.get('superseded_artifacts', []) if e.get('path') == path]
            replacements = [e for e in successor.get('artifacts', []) + successor.get('metrics', []) if e.get('path') == path]
            if len(evidence) != 1 or len(replacements) != 1 or not successor.get('supersede_reason'):
                errors.append([path, 'invalid_supersede_evidence'])
                continue
            e = evidence[0]
            commit = e.get('historical_commit', '')
            try:
                if not re.fullmatch(r'[0-9a-f]{40}', commit):
                    raise ValueError('commit')
                historical = hashlib.sha256(git(root, 'show', commit + ':' + path)).hexdigest()
            except (ValueError, subprocess.CalledProcessError):
                historical = None
            if historical != artifact['sha256'] or e.get('sha256') != historical or replacements[0]['sha256'] != current:
                errors.append([path, 'supersede_blob_hash_mismatch'])
    return errors


if __name__ == '__main__':
    problems = check_staged()
    print(json.dumps({'status': 'FAIL' if problems else 'PASS', 'errors': problems}))
    raise SystemExit(bool(problems))
