"""Prepare one deduplicated private-source verification plan per cache account."""
import json
from pathlib import Path
import shutil
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, read, sha, utc

reenter()
root = Path('outputs/v16_20261108T162135Z')
source = root / 'v22/train-audio-reuse-preparation-v1/receipt.json'
dest = root / 'v22/train-cache-access-union-v1'
assert not dest.exists()
progress('PRE-STEP v22/deduplicate original-source access checks: authority=AUTHORIZATION.md private SC203 input verification and v22 section 5e; duplicate check=committed eighteen unique owners, same original source identities retained, existing binary grant only; accounts=five prepared cache accounts/CPU/GPU=0. Prepare one union per account so shared original kernels are read once, then bind each job to its verified subset.')
dest.mkdir(parents=True, exist_ok=False)
jobs = read(source)['jobs']
plans = []
for account in sorted({j['account'] for j in jobs}):
    selected = [j for j in jobs if j['account'] == account]
    union = dict(account=account, folder='VERIFICATION_ONLY_NO_JOB',
                 source_refs=sorted({ref for j in selected for ref in j['source_refs']}),
                 datasets=sorted({ref for j in selected for ref in j['datasets']}))
    plan = dest / (account + '.json')
    plan.write_text(json.dumps(dict(jobs=[union], prospective_jobs=[j['folder'] for j in selected],
                                    original_plan=dict(path=str(source), sha256=sha(source)), private_only=True), indent=2) + '\n')
    plans.append(dict(account=account, path=str(plan), sha256=sha(plan), sources=len(union['source_refs'])))
receipt = dict(utc=utc(), status='PREPARED_DEDUPLICATED_RECIPIENT_CHECKS', plans=plans, new_jobs=0, metric_calls=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v22/five account union plans prepared; no permission or network operation; evidence=' + str(dest / 'receipt.json'))
checkpoint('v22 prepare deduplicated train-cache access plans',
           'Verify each account union once, then submit each unique whole-source cache owner; monitor original EC/blend; prepare matched profiling.', [dest])
print(json.dumps(receipt), flush=True)
