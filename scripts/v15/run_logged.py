"""Execute one local CPU command, retaining raw log locally and redacted log.

Never use for account commands: account responses must not enter raw logs.
"""
from common import *
import sys

name, *command = sys.argv[1:]
assert name and re.fullmatch(r'[a-zA-Z0-9_-]+', name)
assert command and (command[1:4] == ['-m','pip','install'] or not any('kaggle' in part.lower() for part in command))
ctx = launch(name, 'scripts/v15/run_logged.py', parameters={'command': [redact(part) for part in command]})
raw = OUT / (name + '.raw.log')
redacted = OUT / (name + '.redacted.log')
with raw.open('xb') as stream:
    process = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT)
with redacted.open('x') as stream:
    stream.write(redact(raw.read_text(errors='replace')))
receipt = OUT / (name + '-result.json')
put(receipt, {'utc': now(), 'returncode': process.returncode, 'raw_local_only': str(raw),
              'raw_sha256': sha(raw), 'redacted': artifact(redacted),
              'wall_s': time.monotonic() - ctx['start']})
record(ctx, 'v15_' + name, [redacted, receipt], status='complete' if process.returncode == 0 else 'failed')
print(json.dumps({'returncode': process.returncode, 'receipt': str(receipt), 'log': str(redacted)}))
raise SystemExit(process.returncode)
