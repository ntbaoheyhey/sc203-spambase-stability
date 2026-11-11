"""Archive the compact transport with the original certified dependency bytes."""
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
dest = root / 'v22/paired-f0-owner-transport-preparation-v1'
dest.mkdir(parents=True, exist_ok=False)
package = dest / 'package'
package.mkdir()
for name in ('paired_f0_owner_transport_v22.py', 'test_paired_f0_owner_transport_v22.py'):
    shutil.copyfile(Path('.qa/v21/scripts') / name, package / name)
    subprocess.run(['python3', '-m', 'py_compile', str(package / name)], check=True)
cache = root / 'v22/full-cache-owner-recovery-v1'
entry = root / 'v22/paired-f0-entry-preparation-v1'
paths = [package, cache / 'package', entry / 'package']
env = dict(os.environ, PYTHONPATH=os.pathsep.join(str(p.absolute()) for p in paths))
result = subprocess.run([str(Path('.qa/v14-device/bin/python').absolute()), '-m', 'unittest',
    'test_paired_f0_owner_transport_v22', 'test_paired_f0_entry_v22', 'test_full_cache_owner_metadata_v22'],
    cwd=package, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
(dest / 'tests.log').write_text(result.stdout.replace(str(Path.home()), '<HOME>'))
assert result.returncode == 0 and 'Ran 22 tests' in result.stdout, result.stdout[-3000:]
receipt = dict(utc=utc(), status='PREPARED_COMPACT_ORIGINAL_F0_METADATA_TRANSPORT',
    tests=22, source_hashes={p.name: sha(p) for p in package.glob('*.py')},
    dependencies=[dict(path=str(p / 'receipt.json'), sha256=sha(p / 'receipt.json')) for p in (cache, entry)],
    unchanged='Certified training worker, original F0 entry, cache, scientific pins and locked gates',
    transport='Restore 42 original audio/EC JSONs plus original full-cache result/cache/bootstrap from exact owner mounts; preserve conflicts and forbid missing or altered bytes.',
    pending='Original full-cache audit, fresh quota, complete measured matching budget and immutable first-launch bindings',
    new_jobs=0, model_calls=0, metric_calls=0, scientific_training_steps=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v22/compact F0 original-owner transport: 22 packaged integrity/entry tests PASS; '
         'unchanged certified worker and gates, no jobs or model calls; evidence=' + str(dest / 'receipt.json'))
checkpoint('v22 prepare compact original-owner F0 metadata transport',
    'Poll original full-cache-r1-v22 and collect result/cache/bootstrap summaries when terminal; '
    'bind paired F0 only from its passing audit, measured session time and fresh real quota. '
    'Continue the serial Pareto frontier from certified sparse predecessor.', [dest])
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), tests=22)), flush=True)
