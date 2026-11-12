"""Preserve completed metadata work after a local Git index collision."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, sha, utc

base = Path('outputs/v16_20261108T162135Z')
assert not Path('STOP').exists()
assert shutil.disk_usage('.').free >= 50_000_000_000
assert not subprocess.check_output(['git', 'diff', '--cached', '--name-only']).strip()
dest = base / 'v23/local-checkpoint-closeout' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/inherited checkpoint closeout: authority=D-0/5b/fix-1/W.6; duplicate check=completed dft render04 summary receipt, original local index-collision log and no active task controller; account=none/GPU=0. Preserve existing reports and status-only optimization; no remote operation or scientific call is replayed.')
owner = base / 'v20b/dft-f0-render-04-dist-v23'
receipt = json.loads((owner / 'summary-collection.json').read_text())
assert receipt['status'] == 'COMPLETE'
for item in receipt['files']:
    assert sha(item['path']) == item['sha256']
paths = [owner / 'latest-status.json', owner / 'collected-summary',
         owner / 'selected-downloads.jsonl', owner / 'summary-collection.json',
         base / 'v23/selected-collections/2026-11-12T001330.883261+0000',
         base / 'v21/state-checkpoints/2026-11-12T001829.821517+0000/evidence.json',
         base / 'v23/status-checkpoint-metadata-scope-v1',
         Path('scripts/v21/state_checkpoint.py')]
for path in paths:
    assert path.exists(), path
for path in [Path('docs/v21/STATE.md'), Path('docs/v21/HANDOFF_v21.md')]:
    shutil.copyfile(path, dest / ('inherited-' + path.name))
for name in ['ready-collection-dft-f0-render-04-dist-v23.log',
             'ready-collection-dft-f0-render-11-dist-v23.log',
             'ready-collection-fgd-f0-score-01-temp-v23.log']:
    data = (Path('.qa/v21/scripts') / name).read_text()
    (dest / name).write_text(data.replace(str(Path.home()), '<HOME>'))
record = dict(utc=utc(), status='PRESERVED_COMPLETED_METADATA_AFTER_LOCAL_INDEX_COLLISION',
              original_collection=str(owner / 'summary-collection.json'),
              files_verified=len(receipt['files']), new_jobs=0, metric_calls=0,
              scientific_changes=0, paths=list(map(str, paths)))
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/inherited checkpoint closeout: existing completed reports verified and retained; evidence=' + str(dest / 'receipt.json'))
# First preserve the inherited STATE and its evidence verbatim. The updated
# snapshot implementation requires its predecessor evidence to be committed.
subprocess.run(['python3', '.qa/v20c_commit.py', 'v23 preserve inherited completed F0 metadata',
                'docs/v21/STATE.md', 'docs/v21/HANDOFF_v21.md', 'docs/v20/PROGRESS.md',
                *map(str, paths), str(dest), '--push'], check=True)
checkpoint('v23 reconcile completed F0 metadata and resume scoring',
           'Poll original F0 owners; collect missing terminal summaries; verify private inputs and submit only unique remaining score owners. Complete 19 partitions and 64 train-dev sources per arm before Kaggle seal audit and unchanged F0 gates.', [])
print(json.dumps(record), flush=True)
