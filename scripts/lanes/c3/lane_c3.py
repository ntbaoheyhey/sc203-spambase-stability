"""C3 status/inbox metadata only; no remote messages."""
from datetime import datetime, timezone
import fcntl
import json
import os
import re
from pathlib import Path
import subprocess
from guard_c3 import ROOT, LANES, lease_record

HEADER = re.compile(r'^## (\S+) FROM C3 TO (C[124]) ID ([A-Za-z0-9._-]+) TYPE ([A-Z_]+)$', re.M)


def append_item(path, header, body, *, validate_body=False):
    match = HEADER.fullmatch(header)
    if not match:
        raise ValueError('Invalid C3 mailbox header')
    with path.open('a+') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.seek(0)
        contents = stream.read()
        for found in HEADER.finditer(contents):
            if found[3] != match[3]:
                continue
            if found.group(2, 4) != match.group(2, 4):
                raise ValueError('Mailbox ID already belongs to another item')
            saved = contents[found.end():].split('\n## ', 1)[0].strip()
            if validate_body and saved != body.strip():
                raise ValueError('Mailbox ID already has a different body')
            return False
        stream.write(f'\n{header}\n\n{body.strip()}\n')
        stream.flush()
        os.fsync(stream.fileno())
    return True


def point_to_outbox(header):
    _, to, message_id, _ = HEADER.fullmatch(header).groups()
    body = f'Full item {message_id} is in [OUTBOX_C3.md](OUTBOX_C3.md).'
    return append_item(LANES / f'INBOX_{to}.md', header, body)


def recover_pointers():
    with (LANES / 'OUTBOX_C3.md').open() as stream:
        fcntl.flock(stream, fcntl.LOCK_SH)
        headers = [m[0] for m in HEADER.finditer(stream.read())]
    return sum(point_to_outbox(header) for header in headers)


def send(to, message_id, kind, body):
    if not body.strip() or '\n## ' in body:
        raise ValueError('Expected one nonempty mailbox item')
    header = f'## {datetime.now(timezone.utc).isoformat()} FROM C3 TO {to} ID {message_id} TYPE {kind}'
    created = append_item(LANES / 'OUTBOX_C3.md', header, body, validate_body=True)
    delivered = point_to_outbox(header)
    return created or delivered


def update_status(pushed_head,work,need="none"):
    active=[]
    for p in (ROOT/"outputs/lanes/c3/jobs").glob("*/manifest.json"):
        r=json.loads(p.read_text())
        if r["status"] in {"RUNNING","QUEUED","SUBMITTED","SUBMITTING"}:active.append(r["kernel_ref"])
    lines=[datetime.now(timezone.utc).isoformat(),"HEAD_PUSHED "+pushed_head,
           "BRANCH lane/c3-verify; lease version "+str(lease_record()["version"]),
           work,"KAGGLE "+(",".join(active) or "none"),"NEEDS "+need,
           "AUTOMATION sc203-c3-t-th-c / 15min","Test60 released by C1-006 for verification only; official test closed."]
    (LANES/"STATUS_C3.md").write_text("\n".join(lines)+"\n")
