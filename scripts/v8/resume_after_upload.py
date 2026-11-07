"""Finish the interrupted input-preparation handoff, then run the sealed R2 driver."""
import fcntl
import os
import re
import subprocess
import time
from pathlib import Path

from sonic_panel.kaggle_accounts import authenticate
from sonic_refine.common import now, read_json, sha, write_json
from private_inputs_shard import main as verify_dataset

OUT = Path('outputs/v8_20261107T051659Z')
CONTROL = '../sonicmaster-kaggle/.qa/kaggle-control/bin/python'


def guard():
    if Path('STOP').exists():
        raise InterruptedError('STOP requested; no new stage')


def check_locks_and_budget():
    guard()
    for name in ('r1-lock.json', 'audio-adapter-lock.json', 'r2-analysis-code-lock.json'):
        for path, expected in read_json(OUT / name)['files'].items():
            assert sha(path) == expected, 'Sealed source changed: ' + path
    ledger = read_json(OUT / 'budget-ledger.json')
    assert ledger['phase_cap_t4_hours'] == 60
    assert ledger['gpu_submission_limit_t4_hours'] == 58
    assert ledger['verification_reserve_t4_hours'] == 2
    assert ledger['charged_t4_hours'] < 58


def upload_writer_active(folder):
    with (folder / '.recovery.lock').open('a') as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
        return False


def finish_input_preparation():
    folder = OUT / 'dataset-s1'
    deadline = time.monotonic() + 8 * 3600
    # Wait until the existing writer releases its lock, including its metadata
    # verification. Never race it to create/replace the same immutable receipt.
    while upload_writer_active(folder):
        guard()
        if time.monotonic() >= deadline:
            raise TimeoutError('Upload wait expired; inspect current writer')
        time.sleep(30)
    guard()
    assert (folder / 'upload.json').exists(), 'Upload response missing; reconcile existing intent manually'
    if not (folder / 'verified.json').exists():
        api = authenticate('aajayagh')
        deadline = time.monotonic() + 1800
        while True:
            guard()
            state = api.dataset_status('aajayagh/sc203-v8-inputs-20261107-s1')
            if state == 'ready':
                break
            if state not in ('pending', 'processing'):
                raise RuntimeError('Unexpected dataset state; inspect without resubmission')
            if time.monotonic() >= deadline:
                raise TimeoutError('Dataset processing wait expired; reconcile metadata')
            time.sleep(30)
        # upload.json exists: this path only reads/reconciles remote metadata.
        verify_dataset(1)
    dataset = read_json(folder / 'verified.json')
    assert dataset['status'] == 'verified_private'
    assert dataset['dataset'] == 'aajayagh/sc203-v8-inputs-20261107-s1'
    assert dataset['build_sha256'] == sha(folder / 'build.json')
    receipt = OUT / 'input-preparation-s1.json'
    if not receipt.exists():
        write_json(receipt, {'utc': now(), 'status': 'packaged_upload_attempt_completed',
                             'verified_dataset_sha256': sha(folder / 'verified.json'),
                             'note': 'Closed after existing uploader exited; no upload or GPU submission by this closer.'})


def redact(text):
    token = os.environ.get('KAGGLE_API_TOKEN')
    if token:
        text = text.replace(token, '[redacted]')
    text = text.replace(str(Path.cwd()), '.').replace(str(Path.home()), 'runtime-home')
    return re.sub(r'(https?://[^\s?]+)\?[^\s]+', r'\1?[redacted]', text)


def main():
    with (OUT / '.resume-launcher.lock').open('a') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        check_locks_and_budget()
        print({'utc': now(), 'status': 'waiting_existing_upload_writer'}, flush=True)
        finish_input_preparation()
        check_locks_and_budget()
        write_json(OUT / f'launcher-ready-{time.time_ns()}.json',
                   {'utc': now(), 'dataset_verification_sha256': sha(OUT / 'dataset-s1/verified.json'),
                    'driver_sha256': sha('scripts/v8/continue_r2.py'),
                    'ledger_sha256': sha(OUT / 'budget-ledger.json'),
                    'action': 'invoke sealed singleton driver once; its gates remain mandatory'})
        print({'utc': now(), 'status': 'starting_sealed_r2_driver'}, flush=True)
        process = subprocess.Popen([CONTROL, 'scripts/v8/continue_r2.py'], env=os.environ,
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in process.stdout:
            print(redact(line), end='', flush=True)
        result = process.wait()
        if result:
            raise RuntimeError('R2 driver stopped; inspect receipts, no automatic restart')
        print({'utc': now(), 'status': 'driver_finished',
               'next': 'agent must inspect verification, aggregate, apply F and continue R3/R4'}, flush=True)


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        receipt = {'utc': now(), 'error_type': type(error).__name__,
                   'reason': redact(str(error)), 'action': 'inspect receipts; no automatic restart'}
        write_json(OUT / f'launcher-stop-{time.time_ns()}.json', receipt)
        print(receipt, flush=True)
        raise SystemExit(1)
