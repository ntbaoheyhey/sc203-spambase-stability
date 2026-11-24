"""v16 receipts are exclusive-create; registry and ledger remain append-only."""
import datetime as dt
import fcntl
import hashlib
import json
import os
import re
import subprocess
import time
from pathlib import Path

OUT = Path(Path('docs/v16/OUTPUT').read_text().strip())
DOCS = Path('docs/v16')
V8 = Path('outputs/v8_20261107T051659Z')
V12 = Path('outputs/v12_20261107T142957Z')
REGISTRY = Path('registry/v16-runs.jsonl')


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def put(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write('\n')


def artifact(path):
    # Python may resolve __file__ to an absolute path even for a relative launch.
    # Keep portable receipts without changing the bytes being hashed.
    return {'path': portable_path(path), 'sha256': sha(path)}


def portable_path(path):
    value = Path(path)
    if value.is_absolute():
        return value.resolve().relative_to(Path.cwd().resolve()).as_posix()
    return value.as_posix()


def stop():
    if Path('STOP').exists():
        raise InterruptedError('STOP requested; retain all partial files')


def mutex(kind='cpu-worker'):
    stream = (OUT / ('.' + kind + '.lock')).open('a')
    fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
    return stream


def launch(name, script, device='cpu', parameters=None):
    stop()
    script = portable_path(script)
    receipt = {'utc': now(), 'pid': os.getpid(), 'phase': name,
               'script': script, 'script_sha256_at_launch': sha(script),
               'common_sha256': sha('scripts/v16/common.py'),
               'commit_sha': subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
               'device': device, 'parameters': parameters or {}}
    path = OUT / (name + '-launch.json')
    put(path, receipt)
    return dict(receipt, receipt=str(path), start=time.monotonic(), cpu_start=time.process_time())


def record(ctx, run_id, artifacts=(), metrics=(), parameters=None, parent=None, status='complete', **extra):
    row = {key: ctx[key] for key in ['commit_sha', 'script_sha256_at_launch', 'phase', 'device', 'pid']}
    row.update(run_id=run_id, parent_run_id=parent, kind='stat', utc=now(),
               wall_s=time.monotonic() - ctx['start'], cpu_s=time.process_time() - ctx['cpu_start'],
               t4_hours=0, rtf=None, seed=None, parameters=parameters or ctx['parameters'],
               split='not_applicable', metrics=[artifact(p) for p in metrics],
               artifacts=[artifact(p) for p in [ctx['receipt'], *artifacts]], status=status)
    row.update(extra)
    with REGISTRY.open('a+') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.seek(0)
        assert run_id not in {json.loads(line)['run_id'] for line in stream if line.strip()}
        stream.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + '\n')
        stream.flush()
        os.fsync(stream.fileno())
    return row


def redact(text):
    text = text.replace(str(Path.cwd()), '<WORKTREE>').replace(str(Path.home()), '<HOME>')
    text = re.sub(r'(?<![\w:/])/(?:[\w.\-]+/)+[\w./\-]*', '<RUNTIME_PATH>', text)
    text = re.sub(r'(?i)(token|authorization|api[_-]?key|password|secret)\s*[=:]\s*[^\s,;]+', r'\1=<REDACTED>', text)
    return re.sub(r'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_\-]+', '<REDACTED>', text)
