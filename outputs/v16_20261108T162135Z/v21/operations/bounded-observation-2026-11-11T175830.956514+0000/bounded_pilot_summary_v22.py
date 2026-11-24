"""Original read-only collection with bounded local-lock waiting, no remote retry."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

BASE = Path('outputs/v16_20261108T162135Z/v20b')


def remote_once(action, folder):
    import kaggle_job
    import remote
    import common
    spec = read(folder/'spec.json')
    original_mutex = remote.mutex
    import requests
    original_send = requests.adapters.HTTPAdapter.send

    def bounded_send(adapter, request, **kwargs):
        # remote.Session sets a 1800-second storage timeout in Session.send.
        # Cap the underlying adapter after that assignment, keeping every
        # allowlist, identity, audit, lock and zero-retry check unchanged.
        kwargs['timeout'] = (20, 45)
        return original_send(adapter, request, **kwargs)

    def wait_for_local_account(kind='cpu-worker'):
        if kind != 'remote-read-'+spec['account']:
            return original_mutex(kind)
        stream = (common.OUT/('.'+kind+'.lock')).open('a')
        start = time.monotonic()
        while True:
            common.stop()
            try:
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return stream
            except BlockingIOError:
                if time.monotonic()-start >= 45:
                    stream.close()
                    raise
                time.sleep(0.5)

    remote.mutex = wait_for_local_account
    requests.adapters.HTTPAdapter.send = bounded_send
    try:
        kaggle_job.poll(folder, spec, action.startswith("collect"), metadata_only=("summary" if action == "collect-summary" else True))
    finally:
        remote.mutex = original_mutex
        requests.adapters.HTTPAdapter.send = original_send


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=["poll", "collect-summary"])
    parser.add_argument('folder', type=Path)
    parser.add_argument('--remote', action='store_true')
    args = parser.parse_args()
    folder = args.folder
    assert folder.parent == BASE and folder.name != 'ablation-score-2-2'
    if args.remote:
        remote_once(args.action, folder)
        return
    docs = reenter()
    assert (folder/'submission.json').is_file()
    for path in [folder/'spec.json', folder/'submission.json']:
        assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == path.read_bytes()
    if args.action.startswith("collect"):
        assert not (folder/'summary-collection.json').exists(), 'Preserve existing original receipt'
        for line in subprocess.check_output(['ps', '-axo', 'pid,command'], text=True).splitlines()[1:]:
            pid, command = line.strip().split(None, 1)
            if int(pid) in (os.getpid(), os.getppid()) or ' -lc ' in command:
                continue
            assert not ('collect-json' in command and str(folder) in command), 'Preserve active original collector'
    spec = read(folder/'spec.json')
    before = set((folder/'polls').iterdir()) if (folder/'polls').exists() else set()
    dest = BASE.parent/'v21/operations'/('bounded-observation-'+utc().replace(':', ''))
    dest.mkdir(parents=True, exist_ok=False)
    progress('PRE-STEP R/bounded '+args.action+' '+folder.name+
        ': authority=AUTHORIZATION.md fix-1/fix-3 and original Phase R collection; duplicate check=committed original identity, absent summary receipt/live collector; preserve original scientific metadata, collect only shallow pilot reports; account='+spec['account']+
        ', GPU=0. Resume missing metadata only after diagnosed storage disconnect; cap underlying HTTPAdapter timeout at 20/45 seconds, preserving complete files and interrupted partials. Wait up to 45 seconds on the existing local account mutex; no remote retry, submission, metric or model call.')
    env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home()/'.config/sc203'))
    with (dest/'command.log').open('x') as stream:
        result = subprocess.run(['.qa/v15-remote/bin/python', __file__, args.action,
            str(folder), '--remote'], env=env, stdout=stream, stderr=subprocess.STDOUT)
    raw = (dest/'command.log').read_text()
    (dest/'command.redacted.log').write_text(raw.replace(str(Path.home()), '<HOME>'))
    record = dict(utc=utc(), action=args.action, folder=str(folder), account=spec['account'],
        documents=docs, returncode=result.returncode, remote_retries=0, metric_calls=0,
        new_jobs=0, gpu_hours=0, local_lock_wait_limit_seconds=45,
        observer_status='OBSERVATION_COMPLETE' if result.returncode == 0 else 'PARKED_OBSERVER_DIAGNOSE',
        transport_timeout_seconds=[20, 45])
    import shutil
    shutil.copyfile(__file__, dest/'bounded_pilot_summary_v22.py')
    paths = [dest/'result.json', dest/'command.redacted.log', dest/'bounded_pilot_summary_v22.py']
    paths += sorted(set((folder/'polls').iterdir())-before)
    if (folder/'latest-status.json').exists():
        record['saved_status'] = read(folder/'latest-status.json')
        paths.append(folder/'latest-status.json')
    receipt = folder/'summary-collection.json'
    if args.action.startswith("collect") and receipt.exists():
        pins = read(receipt)['files']
        assert all(sha(pin['path']) == pin['sha256'] for pin in pins)
        record['collection'] = dict(path=str(receipt), sha256=sha(receipt), files=len(pins))
        paths += [receipt, folder/'collected']
    (dest/'result.json').write_text(json.dumps(record, indent=2)+'\n')
    progress('RESULT R/bounded '+args.action+' '+folder.name+': '+record['observer_status']+
        '; evidence='+str(dest/'result.json')+'; original remote job retained.')
    checkpoint('v21 bounded '+args.action+' '+folder.name,
        'Reconcile original metadata collections and complete-support reports; monitor original Phase R/baseline jobs and keep FGD scientific gates closed until verified.', paths,
        [] if result.returncode == 0 else ['Observer evidence requires diagnosis; never resubmit remote owner'])
    print(json.dumps(record), flush=True)


if __name__ == '__main__':
    main()
