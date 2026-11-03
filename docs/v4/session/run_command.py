"""Log a session command, including failures; no shell interpretation."""
import datetime
import json
from pathlib import Path
import subprocess
import sys
import time

root = Path(__file__).resolve().parents[3]
directory = root / 'docs/v4/session'
argv = sys.argv[1:]
started = datetime.datetime.now(datetime.timezone.utc).isoformat()
t0 = time.monotonic()
try:
    result = subprocess.run(argv, cwd=root, capture_output=True, text=True)
    row = dict(argv=argv, cwd=str(root), started_utc=started,
               wall_seconds=time.monotonic()-t0, exit_code=result.returncode,
               stdout=result.stdout, stderr=result.stderr)
except Exception as exc:
    row = dict(argv=argv, cwd=str(root), started_utc=started,
               wall_seconds=time.monotonic()-t0, exit_code=127,
               stdout='', stderr=repr(exc))
for name in ['commands.jsonl'] + (['command_errors.jsonl'] if row['exit_code'] else []):
    with (directory/name).open('a') as handle:
        handle.write(json.dumps(row, ensure_ascii=False)+'\n')
print(row['stdout'], end='')
print(row['stderr'], end='', file=sys.stderr)
print(json.dumps({k: row[k] for k in ['exit_code','wall_seconds']}), file=sys.stderr)
sys.exit(row['exit_code'])
