"""One explicit Phase R operation with re-entry, source checks and checkpoint.

No retry, scheduler, model call or scientific decision is implemented here.
"""
import argparse
import fcntl
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()


def progress(text):
    with Path('docs/v20/PROGRESS.md').open('a') as stream:
        stream.write('\n'+utc()+' — '+text+'\n')


def checkpoint(step, next_action, paths=(), blockers=()):
    # Several independent accounts can finish collection together.
    # Serialize STATE generation and its commit, not only git publication.
    guard = Path('outputs/v16_20261108T162135Z/local-only/watch/v21-state.lock')
    with guard.open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return _checkpoint(step, next_action, paths, blockers)


def _checkpoint(step, next_action, paths=(), blockers=()):
    command = ['python3', 'scripts/v21/state_checkpoint.py', '--step', step,
               '--next', next_action, '--handoff']
    for blocker in blockers:
        command.extend(['--blocker', blocker])
    state = json.loads(subprocess.check_output(command, text=True))
    exact = list(dict.fromkeys(['docs/v21/STATE.md', 'docs/v21/HANDOFF_v21.md',
        'docs/v20/PROGRESS.md', state['evidence'], *map(str, paths)]))
    subprocess.run(['python3', '.qa/v20c_commit.py', step, *exact, '--push'], check=True)


def reenter():
    guard = Path('outputs/v16_20261108T162135Z/local-only/watch/v21-state.lock')
    with guard.open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return _reenter_locked()


def _reenter_locked():
    # Order is a user requirement. Keep a digest of the exact documents read.
    docs = {}
    for name in ('docs/v21/STATE.md', 'docs/v20/AUTHORIZATION.md',
                 'docs/v21/HANDOFF_v21.md', 'docs/v20/PROGRESS.md'):
        data = Path(name).read_bytes()
        docs[name] = hashlib.sha256(data).hexdigest()
    publication = Path('outputs/v16_20261108T162135Z/local-only/watch/git-publication.lock')
    with publication.open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        subprocess.run(['git', 'pull', '--ff-only', 'origin', 'research-v5-panel'], check=True)
        assert git('branch', '--show-current') == 'research-v5-panel'
        assert not git('diff', '--', 'docs/v21/STATE.md')
        head = git('rev-parse', 'HEAD')
        prior = git('log', '-1', '--format=%H', '--', 'docs/v21/STATE.md')
    if head != prior:
        _checkpoint('R reconcile HEAD before operation',
                   'Continue the explicitly selected Phase R operation after re-entry.')
    assert not Path('STOP').exists() and not Path('STOP_WATCHER').exists()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    return docs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('submit', 'poll', 'collect-json'))
    parser.add_argument('folder', type=Path)
    parser.add_argument('--next', required=True)
    args = parser.parse_args()
    docs = reenter()
    folder = args.folder
    spec = read(folder/'spec.json')
    base = Path(Path('docs/v16/OUTPUT').read_text().strip())
    assert folder.parent == base/'v20b'
    assert not spec['gpu']
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(folder/'spec.json')]) == (folder/'spec.json').read_bytes()
    if args.action == 'submit':
        assert not (folder/'submission-intent.json').exists(), 'Existing intent: never resubmit'
        assert not (folder/'submission.json').exists()
        assert sha(spec['script']) == spec['script_sha256']
        assert subprocess.check_output(['git', 'show', 'HEAD:'+spec['script']]) == Path(spec['script']).read_bytes()
        # Prepared dev1 jobs have independently verified per-recipient access.
        if folder.name.startswith('codec-score-dev-1-4part-'):
            plan = base/'v21/dev1-distribution.json'
            matching = [j for j in read(plan)['jobs'] if j['folder'] == str(folder)]
            assert len(matching) == 1 and matching[0]['account'] == spec['account']
            receipts = [p for p in (base/'v21/recipient-verification').glob('*/result.json')
                        if read(p)['account'] == spec['account']]
            valid = [p for p in receipts if read(p)['status'] == 'RECIPIENT_METADATA_LISTINGS_AND_LOCAL_PINS_VERIFIED'
                     and read(p)['plan']['sha256'] == sha(plan)]
            assert valid, 'Required verified recipient receipt missing'
            verification = read(sorted(valid)[-1])
            assert set(spec['kernels']) == {r['ref'] for r in verification['inputs']}
            for item in verification['inputs']:
                pin = item['receipt']
                assert sha(pin['path']) == pin['sha256']
        registry = read(base/'v20b/kaggle-runs.json')['runs']
        assert not any(r['ref'] == spec['ref'] for r in registry)
    else:
        assert (folder/'submission.json').exists()
    progress(f'PRE-STEP R/{args.action} {folder.name}: authority=AUTHORIZATION.md:36,57–67,82,99; '
        f'duplicate check=committed spec/source, original submission identity or absent intent, '
        f'kaggle-runs registry and recipient receipts; account={spec["account"]}, CPU only/GPU=0; '
        f'quota=GPU not required. Source={folder}/spec.json; re-entry document digests recorded in operation receipt.')
    dest = base/'v21/operations'/utc().replace(':', '')
    dest.mkdir(parents=True, exist_ok=False)
    env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home()/'.config/sc203'))
    command = ['.qa/v15-remote/bin/python', 'scripts/v20/kaggle_job.py', args.action, str(folder)]
    with (dest/'command.log').open('w') as stream:
        result = subprocess.run(command, env=env, stdout=stream, stderr=subprocess.STDOUT)
    evidence = dict(utc=utc(), action=args.action, folder=str(folder), account=spec['account'],
        reentry_documents=docs, returncode=result.returncode, gpu_hours=0, retry_attempted=False)
    if args.action == 'submit' and (folder/'submission-result.json').exists():
        evidence['submission_result'] = read(folder/'submission-result.json')
    (dest/'result.json').write_text(json.dumps(evidence, indent=2)+'\n')
    command_log = dest/'command.log'
    raw_log = command_log.read_text()
    if str(Path.home()) in raw_log:
        # Preserve original failure evidence locally; commit a separate redacted copy.
        command_log = dest/'command.redacted.log'
        command_log.write_text(raw_log.replace(str(Path.home()), '<HOME>'))
    paths = [dest/'result.json', command_log]
    if args.action == 'submit':
        paths += [folder, 'registry/v20-runs.jsonl', base/'v20b/kaggle-runs.json']
    else:
        paths += [folder/'polls']
        for name in ('latest-status.json', 'metadata-collection.json'):
            if (folder/name).exists():
                paths.append(folder/name)
        if args.action == 'collect-json' and (folder/'metadata-collection.json').exists():
            # Exact task-owned collection directory avoids macOS ARG_MAX when
            # thousands of sealed JSON receipts are passed to the commit helper.
            paths += [folder/'collected']
    progress(f'RESULT R/{args.action} {folder.name}: returncode={result.returncode}; evidence={dest}/result.json; no retry.')
    blocked = result.returncode != 0 or (args.action == 'submit' and
        evidence.get('submission_result', {}).get('status') != 'SUBMITTED_VERIFIED_PRIVATE_CPU')
    checkpoint(f'v21 R {args.action} {folder.name}', args.next, paths,
               ['Operation requires diagnosis; never resubmit'] if blocked else [])
    print(json.dumps(evidence), flush=True)
    if blocked:
        raise SystemExit(2)


if __name__ == '__main__':
    main()
