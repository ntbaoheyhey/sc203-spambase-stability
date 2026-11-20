"""Small metadata-only C1 status and append-only lane inbox helpers."""
from datetime import datetime, timezone
import fcntl
import json
from pathlib import Path
import re
import subprocess
from account_pool import LANES, ROOT, lease_record


def update_status():
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    active = []
    for path in (ROOT/'outputs/v25/jobs').glob('*/manifest.json'):
        row = json.loads(path.read_text())
        if row['status'] in {'RUNNING', 'QUEUED', 'SUBMITTED', 'SUBMITTING'}:
            active.append(row['kernel_ref'])
    state = (ROOT/'docs/v26/STATE.md').read_text()
    match = re.search(r'INBOX_C1_READ_LINES=(\d+)', state)
    lines = [datetime.now(timezone.utc).isoformat(), 'HEAD_PUSHED '+head,
        'C1 integrator; leases v'+str(lease_record()['version']),
        'P1: full-cohort localisation aggregate; then evidence/manuscript integration.',
        'Active C1 refs: '+(', '.join(active) or 'none'),
        'INBOX_C1_READ_LINES='+ (match.group(1) if match else '0'),
        'Method B belongs to C2; official test closed until F8.',
        'Needs: full verified localisation before VERDICT; C3 findings via inbox.']
    (LANES/'STATUS_C1.md').write_text('\n'.join(lines)+'\n')


def send(to, message_id, kind, body):
    assert to in {'C2', 'C3'} and len(body.splitlines()) <= 15
    assert kind in {'INFO', 'ACK', 'REJECT', 'VERDICT'}
    assert re.fullmatch(r'C[123]-[A-Za-z0-9-]+', message_id)
    with (LANES/f'INBOX_{to}.md').open('a+') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.seek(0)
        if f'FROM C1 TO {to} ID {message_id} TYPE {kind}' in stream.read():
            return False
        stamp = datetime.now(timezone.utc).isoformat()
        stream.write(f'\n## {stamp} FROM C1 TO {to} ID {message_id} TYPE {kind}\n{body.rstrip()}\n')
        stream.flush()
    return True


if __name__ == '__main__':
    update_status()
