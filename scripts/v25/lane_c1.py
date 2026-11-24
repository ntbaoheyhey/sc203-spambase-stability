"""Small metadata-only C1 status and append-only lane inbox helpers."""
from datetime import datetime, timezone
import fcntl
import json
from pathlib import Path
import re
import shutil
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
    lane_lines = [next((line for line in state.splitlines() if line.startswith(lane+' ')),
                       lane+': xem docs/v26/STATE.md') for lane in ('C2', 'C3', 'C4')]
    lines = [datetime.now(timezone.utc).isoformat(), 'HEAD_PUSHED '+head,
        'C1 tích hợp; leases v'+str(lease_record()['version'])+'; disk '+format(shutil.disk_usage(ROOT).free/1e9, '.3f')+' GB',
        'P1 COMPLETE: test60 NO_DOMINANT_STAGE; tích hợp bản thảo và kiểm chứng của C3.',
        'Active C1 refs: '+(', '.join(active) or 'none'),
        'INBOX_C1_READ_LINES='+ (match.group(1) if match else '0'),
        'Method B thuộc C2; baseline/harness thuộc C4; F8 trống, official test đóng.',
        *lane_lines]
    assert len(lines) <= 10
    (LANES/'STATUS_C1.md').write_text('\n'.join(lines)+'\n')


def send(to, message_id, kind, body):
    assert to in {'C2', 'C3', 'C4'} and len(body.splitlines()) <= 15
    assert kind in {'INFO', 'ACK', 'REJECT', 'VERDICT'}
    assert re.fullmatch(r'C[1234]-[A-Za-z0-9-]+', message_id)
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
