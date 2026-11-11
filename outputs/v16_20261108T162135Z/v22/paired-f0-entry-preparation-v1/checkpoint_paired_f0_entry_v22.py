"""Archive tested launch binding without creating either scientific job."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

reenter()
root = Path('outputs/v16_20261108T162135Z')
prep = root / 'v22/full-train-cache-execution-preparation-v1'
dest = root / 'v22/paired-f0-entry-preparation-v1'
dest.mkdir(parents=True, exist_ok=False)
package = dest / 'package'
package.mkdir()
for name in ('paired_f0_entry_v22.py', 'test_paired_f0_entry_v22.py'):
    shutil.copyfile(Path('.qa/v21/scripts') / name, package / name)
    subprocess.run(['python3', '-m', 'py_compile', str(package / name)], check=True)
env = dict(os.environ, PYTHONPATH=os.pathsep.join(str(p.absolute()) for p in (package, prep / 'package')))
run = subprocess.run([str(Path('.qa/v14-device/bin/python').absolute()), '-m', 'unittest', 'test_paired_f0_entry_v22'],
    cwd=package, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
(dest / 'tests.log').write_text(run.stdout.replace(str(Path.home()), '<HOME>'))
assert run.returncode == 0 and 'Ran 8 tests' in run.stdout, run.stdout[-2000:]
receipt = dict(utc=utc(), status='PREPARED_ORIGINAL_FULL_CACHE_PAIRED_F0_ENTRY', tests=8,
    source_hashes={p.name: sha(p) for p in package.glob('*.py')},
    certified_dependencies=dict(path=str(prep / 'receipt.json'), sha256=sha(prep / 'receipt.json')),
    training_worker_unchanged=read(prep / 'receipt.json')['source_hashes']['paired_oracle_worker_v22.py'],
    checks='Original full-cache owner and exact result/cache/bootstrap bytes; 570 sources, 3990 variants, 21 partitions; current runtime/account; frozen models; original matched worker and all its scientific guards.',
    pending='Complete cache audit and actual timings, paired budget with fresh real quota, immutable plans and first submission.',
    local_deviation='One unmatched parenthesis caught by py_compile before execution; repaired under fix-1.',
    training_jobs=0, model_calls=0, metric_calls=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
with Path('docs/v22/RECONCILE_v22.md').open('a') as stream:
    stream.write('\n## ' + utc() + ' — original-cache F0 entry prepared\n\n| Item | State | Evidence / remaining |\n|---|---|---|\n'
        '| Paired F0 original-cache entry | DONE locally | `' + str(dest / 'receipt.json') + '`; 8 synthetic ownership/integrity tests; same certified training worker |\n'
        '| F0 FGD/DFT quality | NOT STARTED | Wait for full-cache audit, measured paired session bounds and fresh quota; entry tests repeat before any training |\n')
progress('RESULT v22/F0 entry: 8 isolated synthetic tests PASS; exact original cache/model binding, no training-worker change; evidence=' + str(dest / 'receipt.json'))
checkpoint('v22 prepare original-cache paired F0 launch entry',
    'Finish original EC collections and full-cache private access; launch the sole CPU full-cache audit once all inputs verify, then bind matched F0 from its timing.',
    [dest, 'docs/v22/RECONCILE_v22.md'])
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), tests=8)), flush=True)
