"""Publish the interrupted local observer checkpoint without repeating remote work."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, sha, utc

base = Path('outputs/v16_20261108T162135Z')
root = base / 'v23/local-observer-checkpoint-repair' / utc().replace(':', '')
root.mkdir(parents=True, exist_ok=False)
staged = subprocess.check_output(['git', 'diff', '--cached', '--name-only'], text=True).splitlines()
assert staged and all(p.startswith(('docs/v21/', 'docs/v20/PROGRESS.md', str(base))) for p in staged)
assert not Path('STOP').exists()
changes = []
for path in [Path('.qa/v21/scripts/poll_active_pareto_v23.py'),
             base / 'v23/active-pareto-polls/2026-11-12T081103.051605+0000/poll_active_pareto_v23.py']:
    raw = path.read_bytes()
    preserved = Path('.qa/v21/scripts') / ('original-observer-' + str(len(changes)) + '-' + root.name + '.txt')
    preserved.write_bytes(raw)
    path.write_bytes(raw.rstrip() + b'\n')
    changes.append(dict(path=str(path), preserved=str(preserved), original_sha256=sha(preserved), current_sha256=sha(path), terminal_whitespace_only=True))
operations = []
plan = base / 'v23/pareto-binding-publication-repair-v1/grant-plan.json'
for p in (base / 'v21/operations').glob('plan-access-grant-*/result.json'):
    r = read(p)
    if r.get('plan', {}).get('sha256') == sha(plan) and r.get('source') == 'lquangnhtt/sc203-v20-blend-render-16-v23-20261110':
        assert r['passed']
        operations.append(p)
assert len(operations) == 1
operation = operations[0]
grant = Path(read(operation)['receipt']['path'])
assert read(grant)['status'] == 'PRIVATE_VIEWERS_VERIFIED'
record = dict(utc=utc(), status='LOCAL_OBSERVER_CHECKPOINT_REPAIRED', staged_paths=staged,
              whitespace_changes=changes, original_private_grant=dict(path=str(grant), sha256=sha(grant)),
              local_errors=['Fresh first submission lacked a status receipt before first poll; poll now exists.',
                            'Unpublished observer source had a redundant final blank line; dependent checkpoint waited for original publication.'],
              remote_retries=0, metric_calls=0, gpu_hours=0)
(root / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, root / Path(__file__).name)
progress('PRE-STEP v23/local observer publication repair: authority=fix-1/5b/W.6; duplicate check=original active identities and retained successful private grant; account=none/GPU=0. Preserve original source bytes, normalize terminal whitespace, finish pending checkpoint, and use the existing first poll for CPU capacity.')
paths = staged + [str(root), str(operation), str(operation.parent / 'command.redacted.log'),
                  str(operation.parent / 'plan_input_access.py'), str(grant.parent)]
# The helper requires an empty index. Reset only the saved task-owned staging;
# all working files and the exact pending path list remain preserved.
subprocess.run(['git', 'restore', '--staged', '--', *staged], check=True)
subprocess.run(['python3', '.qa/v20c_commit.py', 'v23 preserve original poll and private grant checkpoint', *paths, '--push'], check=True)
checkpoint('v23 reconcile observer checkpoint repair',
    'Resume remaining private grants and the frozen first-submit wave. Original first blend owner is RUNNING; supplemental PQ has no submission intent and may be first-submitted after capacity check. Preserve both F0 gates.', [root])
print(json.dumps(record), flush=True)
