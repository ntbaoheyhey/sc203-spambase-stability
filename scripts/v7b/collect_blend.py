"""Collect the existing validation blend job and charge its session once."""

import argparse
import fcntl
from pathlib import Path
import subprocess
import sys
import time

from sonic_panel.kaggle_accounts import authenticate
from sonic_refine.common import now, read_json, sha, write_json


def main(folder):
    lock = (folder / 'collector.lock').open('a')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    kernel = read_json(folder / 'identity-verified.json')['kernel']
    api = authenticate('aajayagh')
    last = None
    while True:
        status = api.kernels_status(kernel).status.name
        record = {'utc': now(), 'kernel': kernel, 'status': status}
        write_json(folder / 'status.json', record)
        if status != last:
            print(record, flush=True)
        last = status
        if status in {'COMPLETE', 'ERROR', 'CANCELLED'}:
            break
        time.sleep(45)
    if status != 'CANCELLED' and not (folder / 'download/transfer.json').exists():
        subprocess.run([sys.executable, 'scripts/v5/fetch_output.py', '--kernel', kernel,
                        '--out', str(folder / 'download'), '--prefix', str(folder / 'result') + '/'], check=True)
    evidence = folder / 'download' / folder / 'result'
    session_path = evidence / 'session.json'
    session = read_json(session_path) if session_path.exists() else None
    ledger_path = Path('outputs/v5_panel_20261106T025157Z/b2/budget-ledger.json')
    ledger = read_json(ledger_path)
    attempt = 'v7b-blend-a1'
    if attempt not in ledger['attempts']:
        quota = api.quota_view()
        gpu = quota.gpu_quota
        snapshot = {'utc': now(), 'account': 'aajayagh', 'refresh_utc': str(quota.quota_refresh_time),
                    'used_hours': gpu.time_used.total_seconds() / 3600,
                    'available_hours': (gpu.total_time_allowed - gpu.time_used - gpu.time_reserved).total_seconds() / 3600}
        write_json(folder / 'quota-after.json', snapshot)
        before = read_json(folder / 'quota-before.json')
        delta = max(0, snapshot['used_hours'] - before['used_hours']) if snapshot['refresh_utc'] == before['refresh_utc'] else None
        entry = {'kernel': kernel, 'account': 'aajayagh', 'status': status,
                 'charged_t4_hours': max(session['conservative_t4_hours'] if session else 2, delta or 0),
                 'api_quota_delta_hours': delta, 'session_sha256': sha(session_path) if session else None,
                 'evidence': str(evidence), 'hard_seconds': 3600, 'ceiling_used_without_session': session is None,
                 'purpose': 'F1 validation blend metric scoring only'}
        ledger['attempts'][attempt] = entry
        ledger['charged_t4_hours'] += entry['charged_t4_hours']
        ledger['remaining_phase_t4_hours'] = ledger['phase_cap_t4_hours'] - ledger['charged_t4_hours']
        ledger['utc'] = now()
        write_json(ledger_path, ledger)
        write_json(folder / 'accounting.json', {'utc': now(), 'attempt': attempt, 'budget_charged': True,
                   'entry': entry, 'ledger_sha256': sha(ledger_path)})
    else:
        assert read_json(folder / 'accounting.json')['entry'] == ledger['attempts'][attempt]
    print({'status': status, 'charged_t4_hours': ledger['attempts'][attempt]['charged_t4_hours'],
           'remaining_phase_t4_hours': ledger['remaining_phase_t4_hours']}, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder', type=Path, required=True)
    main(parser.parse_args().folder)
