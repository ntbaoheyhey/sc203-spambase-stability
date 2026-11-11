"""Preserve the locally verified F0 envelope derivation before binding results."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, reenter, sha, utc

reenter()
root = Path('outputs/v16_20261108T162135Z')
dest = root / 'v22/matched-budget-preparation-v1'
assert not dest.exists()
progress('PRE-STEP v22/matched F0 budget preparation: authority=v22 V.4/F0 and sections 5b/5e; duplicate check=both scientific F0 arms unsubmitted, existing device profile retained, full-support CPU cache not yet certified; account=none/GPU=0. Verify a local arithmetic-only planner against synthetic complete-session, cumulative-cap, shared-account quota and stale-runtime failures. No real quota or training claim.')
dest.mkdir(parents=True, exist_ok=False)
for name in ('matched_f0_budget_v22.py', 'test_matched_f0_budget_v22.py'):
    shutil.copyfile(Path('.qa/v21/scripts') / name, dest / name)
subprocess.run(['python3', '-m', 'py_compile', *map(str, dest.glob('*.py'))], check=True)
test = subprocess.run(['python3', str(dest / 'test_matched_f0_budget_v22.py')],
    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
(dest / 'tests.log').write_text(test.stdout)
assert test.returncode == 0 and 'Ran 9 tests' in test.stdout, test.stdout
record = dict(utc=utc(), status='PREPARED_MATCHED_F0_BUDGET_DERIVATION', tests=9,
    source_hashes={p.name: sha(p) for p in dest.glob('*.py')},
    policy='Same fixed steps and allocated timeout; twice the slower observed GPU+real-I/O+checkpoint step, twice the complete cache session plus model load and 60 seconds setup slack, at least 600 seconds finalization. Entire original charged profile and launcher timeout margin count toward each eight-T4-hour cap. Same-account quota must cover both reservations.',
    pending='Full 570-source original cache audit, fresh explicit-account quota, complete prior-arm ledger, immutable matching provenance and first-submission guards. No unverified budget or training job is created.',
    local_deviation='Initial eight planner tests ran before the preparation pre-step was appended; no remote/metric/model call occurred. This final nine-test packaged pass includes the added authorized-account boundary.',
    new_jobs=0, model_calls=0, metric_calls=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
with Path('docs/v22/DFT_DESIGN.md').open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — matched execution envelope prepared\n\nThe arithmetic-only planner passes nine synthetic tests, including cumulative per-arm usage with the launcher margin, combined same-account quota, stale quota, incomplete cache and mismatched runtime. Both arms receive identical fixed steps and timeout derived from the slower measured arm. Original profiles and model/data pins remain unchanged. Evidence: `' + str(dest / 'receipt.json') + '`; SHA256 `' + sha(dest / 'receipt.json') + '`. Full-cache certification and fresh quota still precede any concrete F0 binding or GPU launch.\n')
progress('RESULT v22/matched budget planner: 9 packaged tests PASS; no GPU reservation, training or quality result; evidence=' + str(dest / 'receipt.json'))
checkpoint('v22 prepare measured matched F0 budget derivation',
    'Preserve EC p11/p17 and the existing access plan; collect originals, verify full-cache inputs, and launch the sole CPU audit before deriving actual paired F0 budgets.',
    [dest, 'docs/v22/DFT_DESIGN.md'])
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), tests=9)), flush=True)
