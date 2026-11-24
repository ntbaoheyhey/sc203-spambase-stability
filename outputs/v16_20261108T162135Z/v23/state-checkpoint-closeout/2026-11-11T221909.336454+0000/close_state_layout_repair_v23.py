"""Checkpoint completed operations after the local 60-line display failure."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, sha, utc

base = Path('outputs/v16_20261108T162135Z')
assert not Path('STOP').exists()
progress('PRE-STEP v23/local state checkpoint closeout: authority=D-0/5b/fix-1; duplicate check=successful original submission identities, operation receipts and global registry; account=none/quota=0 GPU. Commit completed operations whose local STATE display overflowed; no repeat submission or collection.')
dest = base / 'v23/state-checkpoint-closeout' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
paths = [Path('scripts/v21/state_checkpoint.py'), Path('docs/v23/RECONCILE_v23.md'),
         base / 'v23/state-layout-repair/2026-11-11T221811.591500+0000',
         base / 'v23/final-f0-reentry/2026-11-11T221704.732742+0000',
         Path('registry/v20-runs.jsonl'), base / 'v20b/kaggle-runs.json']
rows = []
registry = read(base / 'v20b/kaggle-runs.json')['runs']
for result_path in sorted((base / 'v21/operations').glob('2026-11-11T22*/result.json')):
    result = read(result_path)
    if not '2026-11-11T22:15:00' <= result['utc'] <= '2026-11-11T22:18:15':
        continue
    assert result['action'] == 'submit' and result['returncode'] == 0
    folder = Path(result['folder'])
    assert folder.parent == base / 'v20b' and '-f0-render-' in folder.name
    spec, identity = read(folder / 'spec.json'), read(folder / 'submission.json')
    assert identity['ref'].removeprefix('/code/') == spec['ref'] and identity['version'] == 1
    assert len([r for r in registry if r['ref'] == spec['ref']]) == 1
    paths.extend([result_path.parent, folder])
    rows.append(dict(folder=str(folder), result_sha256=sha(result_path), kernel_id=identity['kernel_id']))
assert len(rows) == 5, rows
for path in sorted((base / 'v21/state-checkpoints').glob('2026-11-11T22*/evidence.json')):
    if '2026-11-11T22:15:00' <= read(path)['utc'] <= '2026-11-11T22:18:15':
        paths.append(path)
record = dict(utc=utc(), status='ORIGINAL_SUCCESSFUL_OPERATIONS_RECONCILED', jobs=rows,
              remedy='Account-grouped STATE rows retain all fields and keep the 60-line bound.',
              remote_calls=0, resubmissions=0, metrics=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
with Path('docs/v23/RECONCILE_v23.md').open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — local STATE layout repair\n\n'
                 'The growing active-job table exceeded the 60-line display guard after successful original submissions. '
                 'The display now groups rows by account, preserving every kernel identity, submission/status time and session bound. '
                 'Original receipts and pre-repair code are retained; no remote job or scientific step was repeated. '
                 'F0 rendering/scoring remains IN PROGRESS; F1/F2 are NOT STARTED and gated.\n\nEvidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/local state checkpoint closeout: five original successful submissions preserved; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 repair compact state and retain original F0 dispatches',
           'Collect complete original FGD render 01, bind its unchanged scorer, and continue unique distributed rendering. Poll active owners within nine minutes; retain Cv seals and all F0 gates.',
           [dest, *paths])
print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'))), flush=True)
