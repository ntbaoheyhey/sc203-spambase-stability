"""Finish the inherited rejected-name checkpoint without repeating remote work."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
prior = base / 'v23/exact-owner-short-identity-v1'
record = read(prior / 'receipt.json')
parent = Path(record['original_folder'])
target = Path(record['prepared_folder'])
assert record['status'] == 'REJECTED_NO_JOB_VERIFIED_COMPLETE_OWNER_LIST'
assert not (target / 'submission-intent.json').exists()
assert not (target / 'submission.json').exists()
assert sha(target / 'run.py') == record['script_sha256'] == sha(parent / 'run.py')
assert (target / 'inputs.json').read_bytes() == (parent / 'inputs.json').read_bytes()
progress('PRE-STEP v23/inherited short-owner checkpoint: authority=D-0/5b/fix-1/W.6; duplicate check=existing complete owner inventory and preserved short bundle, no new remote calls; account=none/GPU=0. Repair only local rejected-receipt schema compatibility and finish the interrupted checkpoint; no inventory, metric or job replay.')
dest = base / 'v23/short-owner-checkpoint-repair' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
state = Path('scripts/v21/state_checkpoint.py')
shutil.copyfile(state, dest / 'state_checkpoint.before.py')
source = state.read_text()
old = "if rejected['status'] == 'REJECTED_REQUEST_NO_CREATED_KERNEL_IN_COMPLETE_OWNER_LIST':"
new = "if rejected['status'] in {'REJECTED_REQUEST_NO_CREATED_KERNEL_IN_COMPLETE_OWNER_LIST', 'REJECTED_NO_JOB_VERIFIED_COMPLETE_OWNER_LIST'}:"
assert source.count(old) == 1
source = source.replace(old, new)
old = "assert rejected['pages'] > 0 and rejected['owner_count'] > 0"
new = "assert rejected.get('pages', rejected.get('listing_pages', 0)) > 0 and rejected['owner_count'] > 0"
assert source.count(old) == 1
state.write_text(source.replace(old, new))
subprocess.run(['python3', '-m', 'py_compile', str(state)], check=True)
(dest / 'receipt.json').write_text(json.dumps(dict(utc=utc(), documents=docs,
    original_receipt=dict(path=str(prior / 'receipt.json'), sha256=sha(prior / 'receipt.json')),
    state_source=dict(path=str(state), sha256=sha(state)), remote_calls=0,
    metrics=0, new_jobs=0, gpu_hours=0), indent=2) + '\n')
reconcile = Path('docs/v23/RECONCILE_v23.md')
with reconcile.open('a') as stream:
    stream.write('\n## ' + utc() + ' — short Pareto identity continuation\n\n'
        'Phase R, W.1 replay, W.2 cache, W.3 review/contracts, matched CPU F0 training and all 38 scorer collections remain DONE. Independent F0 gates and full Pareto scoring are IN PROGRESS; G-F1 and F2 remain NOT STARTED. Original HTTP400 absence is verified by the complete authenticated owner inventory in `' + str(prior / 'receipt.json') + '` (SHA256 `' + sha(prior / 'receipt.json') + '`). The short recovery keeps identical script/input bytes and is prepared, not submitted. Local state schema compatibility was repaired without repeating remote work. No authorization entry or sealed result was repeated.\n')
progress('RESULT v23/inherited short-owner checkpoint repaired; preserved original absence evidence and short identity; evidence=' + str(dest / 'receipt.json'))
shutil.copyfile(__file__, dest / Path(__file__).name)
checkpoint('v23 finish rejected-name checkpoint without remote replay',
    'Poll original F0 gates, verify private inputs and submit blend-score-o01-r2-v23 once; preserve all original jobs and sealed metrics. F1/F2 remain gated.',
    [dest, state, prior, target, parent / 'rejected-no-job.json', parent / 'latest-status.json',
     'docs/v21/BLOCKED.md', reconcile])
print(json.dumps(dict(status='INHERITED_CHECKPOINT_FINISHED', folder=str(target))), flush=True)
