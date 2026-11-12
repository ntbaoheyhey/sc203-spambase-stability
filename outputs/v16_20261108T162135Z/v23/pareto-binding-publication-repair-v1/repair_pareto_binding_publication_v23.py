"""Preserve and repair unsubmitted source whitespace; publish exact task paths."""
import fcntl
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, sha, utc

base = Path('outputs/v16_20261108T162135Z')
binding = base / 'v23/frozen-pareto-score-binding-v1'
record = read(binding / 'receipt.json')
assert record['status'] == 'BOUND_UNIQUE_FROZEN_PARETO_SCORERS_PENDING_PRIVATE_ACCESS'
jobs = record['jobs']
assert len(jobs) == 55 and not Path('STOP').exists()
dest = base / 'v23/pareto-binding-publication-repair-v1'
assert not dest.exists()
for row in jobs:
    folder = Path(row['folder'])
    assert not (folder / 'submission.json').exists() and not (folder / 'submission-intent.json').exists()
allowed = [str(binding), str(base / 'v21/state-checkpoints'),
           'docs/v21/STATE.md', 'docs/v21/HANDOFF_v21.md', 'docs/v20/PROGRESS.md']
allowed += [row['folder'] for row in jobs]
guard_root = base / 'local-only/watch'
with (guard_root / 'v21-state.lock').open('a') as state_lock:
    fcntl.flock(state_lock, fcntl.LOCK_EX)
    with (guard_root / 'git-publication.lock').open('a') as pub_lock:
        fcntl.flock(pub_lock, fcntl.LOCK_EX)
        staged = subprocess.check_output(['git', 'diff', '--cached', '--name-only', '-z']).decode().split('\0')
        staged = [p for p in staged if p]
        assert staged and all(any(p == a or p.startswith(a + '/') for a in allowed) for p in staged)
        subprocess.run(['git', 'restore', '--staged', '--', *staged], check=True)
        dest.mkdir(parents=True)
        progress('PRE-STEP v23/local publication repair: authority=fix-1/5b/W.6; duplicate check=55 unsubmitted original owners and task-only staged paths; account=none/GPU=0. Preserve original unsubmitted source/spec bytes and failed logs, trim redundant final blank line only, and republish exact paths. No scientific code, plan, metric or remote job changes.')
        changes = []
        for row in jobs:
            folder = Path(row['folder'])
            script = folder / 'run.py'
            meta_path = folder / 'spec.json'
            meta = read(meta_path)
            before = sha(script)
            assert before == meta['script_sha256']
            archive = dest / 'original-unsubmitted' / folder.name
            archive.mkdir(parents=True)
            shutil.copyfile(script, archive / 'run.py.original.txt')
            shutil.copyfile(meta_path, archive / 'spec.json')
            script.write_text(script.read_text().rstrip() + '\n')
            compile(script.read_text(), str(script), 'exec')
            meta['script_sha256'] = sha(script)
            meta_path.write_text(json.dumps(meta, indent=2) + '\n')
            changes.append(dict(folder=str(folder), before_sha256=before, after_sha256=sha(script)))
        for name in ['bind-frozen-pareto-current-v23.log', 'bind-frozen-pareto-current-r1-v23.log']:
            text = (Path('.qa/v21/scripts') / name).read_text().replace(str(Path.home()), '<HOME>')
            (dest / name).write_text(text)
        grants = []
        for row in jobs:
            refs = [ref for ref in row['source_refs'] if ref.split('/')[0] != row['account']]
            if refs:
                grants.append(dict(account=row['account'], folder=row['folder'], source_refs=refs, datasets=row['datasets']))
        grant_plan = dest / 'grant-plan.json'
        grant_plan.write_text(json.dumps(dict(jobs=grants, private_only=True, metric_calls=0), indent=2) + '\n')
        result = dict(utc=utc(), status='LOCAL_UNSUBMITTED_WHITESPACE_REPAIRED', changes=changes,
                      original_binding=dict(path=str(binding / 'receipt.json'), sha256=sha(binding / 'receipt.json')),
                      staged_paths_preserved=staged, scientific_changes=0, remote_attempts=0,
                      grant_plan=dict(path=str(grant_plan), sha256=sha(grant_plan)))
        (dest / 'receipt.json').write_text(json.dumps(result, indent=2) + '\n')
        shutil.copyfile(__file__, dest / Path(__file__).name)
        progress('RESULT v23/local publication repair: 55 source payloads unchanged except terminal whitespace; all original bytes preserved. Manual gate polls have an observed gap from 07:39:54Z to 08:00:15Z during continuation; no uninterrupted manual-monitoring claim. Existing status-only watcher was preserved. Evidence=' + str(dest / 'receipt.json'))
paths = [binding / 'receipt.json', binding / 'access-plan.json', binding / 'execution-feasibility.json',
         binding / 'launch-entry.py', binding / 'bind_frozen_pareto_scorers_v23.py',
         *[Path(row['folder']) for row in jobs], dest]
# Archived original source intentionally retains its exact trailing bytes.
# A binary archive is unnecessary: commit its base64 text losslessly.
import base64
for path in (dest / 'original-unsubmitted').glob('*/run.py.original.txt'):
    encoded = path.with_suffix(path.suffix + '.base64')
    encoded.write_text(base64.b64encode(path.read_bytes()).decode() + '\n')
    # Keep original evidence locally; exact commit paths below omit only the
    # whitespace-rejected duplicate in favour of its lossless base64 receipt.
paths = paths[:-1] + [dest / 'receipt.json', dest / 'grant-plan.json', dest / Path(__file__).name,
                     dest / 'bind-frozen-pareto-current-v23.log', dest / 'bind-frozen-pareto-current-r1-v23.log']
paths += sorted((dest / 'original-unsubmitted').glob('*/spec.json'))
paths += sorted((dest / 'original-unsubmitted').glob('*/run.py.original.txt.base64'))
checkpoint('v23 publish unique frozen Pareto scorers after local repair',
    'Grant only missing approved private viewers for original planner and rendered inputs, verify each recipient, and submit unique blend/PQ owners within available CPU slots. Collect original F0 gates without resubmission; F1/F2 remain gated.', paths)
print(json.dumps(dict(status=result['status'], jobs=len(jobs), grant_plan=str(grant_plan))), flush=True)
