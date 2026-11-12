"""Publish already-prepared transport evidence without repeating remote work."""
import json
from pathlib import Path
import shutil
import sys
sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter

reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/exact-launch-compact-v1'
parent = base / 'v20b/blend-plan-exact-launch-v23'
record = read(dest / 'receipt.json')
folder = Path(record['prepared_folder'])
assert not (folder / 'submission-intent.json').exists()
progress('PRE-STEP v23/exact-launch checkpoint repair: authority=5b/fix-1/W.6; duplicate check=existing complete owner-list receipt and prepared small bundle, no remote calls; account=none/GPU=0. Extend state observation to accept proved HTTP400 absence without a submission.json; retain every original receipt. This fixes local reporting only.')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/exact-launch preparation publication resumed; no inventory, packing, tests or metric repeated; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reconcile rejected exact launcher and compact payload',
           'Verify private inputs and submit the compact exact-launch certificate once; collect the original direct probe and preserve active F0 gates.',
           [dest / 'receipt.json', dest / 'compact_exact_launch_v23.py', dest / Path(__file__).name,
            *dest.glob('*.redacted'), parent / 'rejected-no-job.json', parent / 'latest-status.json',
            folder, 'docs/v21/BLOCKED.md', 'scripts/v21/state_checkpoint.py'])
print(json.dumps({k:record[k] for k in ('status','original_script_bytes','corrected_script_bytes','retained_files','prepared_folder')}))
