"""Certify a bounded original-result collector, without another remote read."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, reenter, sha, utc

reenter()
dest = Path('outputs/v16_20261108T162135Z/v22/serial-blend-collection-preparation-v1')
assert not dest.exists()
dest.mkdir(parents=True)
progress('PRE-STEP v22/serial Pareto collector validation: authority=v22 V change 2 and 5b/5e; '
         'duplicate check=original first owner complete/collected and second owner running; account=none/GPU=0. '
         'Six local checks include original immutable first-owner evidence, disjoint new ownership, incomplete '
         'inheritance, pending-intent and path rejection. No new metric or remote read.')
env = dict(os.environ, PYTHONPATH='.qa/v21/scripts:src:scripts/v20')
tested = subprocess.run(['.qa/v14-device/bin/python', '-m', 'unittest', '-v', 'test_collect_serial_blend_v22'],
                        env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
(dest / 'tests.log').write_text(tested.stdout.replace(str(Path.home()), '<HOME>'))
assert tested.returncode == 0 and 'Ran 6 tests' in tested.stdout, tested.stdout[-3000:]
names = ['collect_serial_blend_v22.py', 'test_collect_serial_blend_v22.py']
for name in names:
    shutil.copyfile(Path('.qa/v21/scripts') / name, dest / name)
record = dict(utc=utc(), status='PASS_LOCAL_ORIGINAL_SERIAL_COLLECTION_CONTRACTS', tests=6,
    source_hashes={name: sha(dest / name) for name in names},
    original_evidence='outputs/v16_20261108T162135Z/v20b/blend-dev-source-01-v22/metadata-collection.json',
    scientific_scorer_changed=False, remote_reads=0, new_jobs=0, metric_calls=0, gpu_hours=0,
    scope='Original private CPU version identity, bounded summary/new-seal collection, inherited seals referenced unchanged')
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v22/serial Pareto collector: 6 tests PASS including original sealed evidence; evidence=' + str(dest / 'receipt.json'))
checkpoint('v22 prepare serial Pareto original-seal collection',
    'Monitor original full-cache-r1-v22 and blend-dev-source-02-v22; use the bounded original collector only '
    'once COMPLETE. Bind paired F0 after complete-cache audit and fresh quota.', [dest])
print(json.dumps(record), flush=True)
