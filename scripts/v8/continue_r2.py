"""Single-owner bounded continuation; unexpected failures stop for inspection."""
import fcntl
import os
import subprocess
import time
from pathlib import Path

from sonic_refine.common import read_json, write_json, now

OUT = Path('outputs/v8_20261107T051659Z')
CONTROL = '../sonicmaster-kaggle/.qa/kaggle-control/bin/python'
SCIENCE = '../../.venv/bin/python'


def stop_guard():
    if Path('STOP').exists():
        raise InterruptedError('STOP requested; no further stage or submission')


def run(script, index, python=CONTROL, extra=()):
    stop_guard()
    command = [python, 'scripts/v8/' + script, '--index', str(index), *extra]
    result = subprocess.run(command, env=os.environ)
    if result.returncode:
        raise RuntimeError(script + ' failed; preserve all evidence and inspect manually')


def status(label, next_step):
    ledger = read_json(OUT / 'budget-ledger.json')
    write_json(OUT / 'status.json', {'utc': now(), 'stage': 'R2', 'status': label,
                                   'gpu_charged_t4_hours': ledger['charged_t4_hours'],
                                   'phase_cap_t4_hours': 60, 'submission_limit': 58,
                                   'next': next_step, 'driver_pid': os.getpid()})
    print({'utc': now(), 'status': label, 'next': next_step}, flush=True)


def wait_for(path):
    while not path.exists():
        stop_guard()
        time.sleep(30)


def main():
    stream = (OUT / '.r2-driver.lock').open('a')
    fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
    for index in [1, 2]:
        parent = OUT / f'r2-s{index}'
        if (parent / 'verification.json').exists():
            assert read_json(parent / 'verification.json')['status'] == 'verified'
            continue
        if not (parent / 'submission-intent.json').exists():
            status('waiting_private_inputs_' + str(index), 'verify dataset before GPU')
            dataset = OUT / f'dataset-s{index}'
            wait_for(dataset / 'upload.json')
            wait_for(OUT / f'input-preparation-s{index}.json')
            # Metadata reconciliation only; uploader has already finished mutation.
            if not (dataset / 'verified.json').exists():
                from sonic_panel.kaggle_accounts import authenticate
                api = authenticate('aajayagh')
                while True:
                    stop_guard()
                    state = api.dataset_status(f'aajayagh/sc203-v8-inputs-20261107-s{index}')
                    if state == 'ready':
                        break
                    if state not in ['pending', 'processing']:
                        raise RuntimeError('Dataset not ready: ' + str(state))
                    time.sleep(30)
                run('private_inputs_shard.py', index)
            run('submit_r2.py', index, extra=('--push',))
        assert (parent / 'identity-verified.json').exists(), 'Reconcile interrupted submission; never submit twice'
        status('shard_' + str(index) + '_submitted', 'collect terminal GPU output and ledger')
        while not (parent / 'collection.json').exists():
            run('collect_r2.py', index)
            if not (parent / 'collection.json').exists():
                time.sleep(30)
        if not (parent / 'cpu-replay/submission-intent.json').exists():
            run('submit_cpu_replay.py', index, extra=('--push',))
        assert (parent / 'cpu-replay/identity-verified.json').exists(), 'Reconcile CPU submission before continuing'
        status('cpu_replay_' + str(index), 'independent scalar, learned metric and waveform checks')
        while not (parent / 'cpu-replay/collection.json').exists():
            run('collect_cpu_replay.py', index)
            if not (parent / 'cpu-replay/collection.json').exists():
                time.sleep(30)
        run('verify_r2.py', index, python=SCIENCE)
        status('shard_' + str(index) + '_verified', 'next bounded shard' if index == 1 else 'aggregate and judge')
    print('Both R2 shards verified; aggregate/report still required', flush=True)


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        write_json(OUT / ('driver-stop-' + str(time.time_ns()) + '.json'),
                   {'utc': now(), 'error_type': type(error).__name__, 'reason': str(error),
                    'action': 'inspect receipts; no automatic resubmission'})
        print({'stopped': type(error).__name__, 'reason': str(error)}, flush=True)
        raise SystemExit(1)
