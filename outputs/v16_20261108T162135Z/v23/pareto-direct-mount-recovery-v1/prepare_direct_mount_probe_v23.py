"""First diagnosed recovery of the cancelled metadata-only mount probe."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack

docs = reenter()
parent = BASE / 'blend-plan-mount-check-v23'
name = 'blend-plan-mount-direct-r1-v23'
dest = BASE.parent / 'v23/pareto-direct-mount-recovery-v1'
assert not dest.exists() and not (BASE / name).exists()
pins = {}
for path in [parent/'spec.json', parent/'inputs.json', parent/'summary-collection.json',
             parent/'collected-summary/pareto-mount-probe/tests.log',
             Path('src/sonic_panel/pareto_mount_scope.py')]:
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    pins[str(path)] = sha(path)
assert read(parent/'summary-collection.json')['status'] == 'CANCEL_ACKNOWLEDGED'
assert not (parent/'collected-summary/pareto-mount-probe/result.json').exists()
log = parent/'collected-summary/pareto-mount-probe/tests.log'
assert 'Ran 5 tests' in log.read_text() and '\nOK\n' in log.read_text()
meta, original = read(parent/'spec.json'), read(parent/'inputs.json')
assert original['source_hashes']['sonic_panel/pareto_mount_scope.py'] == sha('src/sonic_panel/pareto_mount_scope.py')
progress('PRE-STEP v23/direct original mount recovery: authority=W.6/5e pre-metric recovery 1; duplicate check=original CANCEL_ACKNOWLEDGED with five completed tests and no final certificate, no replacement identity; account=lquangnhtt/CPU/GPU=0. Remove global recursive search and unrelated planner/evidence mounts; reuse original five-test log, inspect only two original render notebooks and pinned wheels. No scorer, new metric or local scientific execution.')
dest.mkdir(parents=True)
spec = copy.deepcopy(original)
wheel_dataset, = [r for r in meta['datasets'] if 'pinned-metric-wheels' in r]
spec['wheel_dataset'] = wheel_dataset
spec['prior_tests'] = dict(path=str(log), sha256=sha(log))
files = {'sonic_panel/__init__.py':'src/sonic_panel/__init__.py',
         'sonic_panel/pareto_mount_scope.py':'src/sonic_panel/pareto_mount_scope.py',
         'pareto_mount_probe_direct_v23.py':'.qa/v21/scripts/pareto_mount_probe_direct_v23.py',
         str(log):str(log)}
spec['source_hashes'] = {k:sha(v) for k,v in files.items()}
refs = list(dict.fromkeys(r['ref'] for r in spec['renders']))
assert set(refs) <= set(meta['kernels'])
folder = pack(name, meta['account'], files,
    'from pareto_mount_probe_direct_v23 import main\nmain(bundle["spec"])',
    spec, timeout=3600, datasets=[wheel_dataset], kernels=refs)
record = dict(utc=utc(), status='PREPARED_DIRECT_ORIGINAL_MOUNT_RECOVERY', documents=docs,
    parent=str(parent), parent_pins=pins, folder=str(folder), recovery_number=1,
    original_tests_reused=spec['prior_tests'], local_tests=0, new_metric_calls=0, gpu_hours=0,
    diagnosis='Original terminated after synthetic tests but before real-mount result. Global traversal is in the unfinished code path; exact platform termination cause is unproven.',
    remedy='Only exact original render mounts and wheel dataset; no global report/wheel scan, incremental progress receipts, streaming wheel hash. No change to numerical sources, request identities or pins.',
    feasibility='CPU-only single read of two existing render metadata roots and one wheel archive; no pip, models, audio decode or metrics. 3600s limit; 1800s global traversal removed.')
(dest/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
for p in [Path(__file__), Path('.qa/v21/scripts/pareto_mount_probe_direct_v23.py')]:
    shutil.copyfile(p, dest/p.name)
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## '+record['utc']+' — original Pareto mount probe terminated\n\n'
        'Original probe is CANCEL_ACKNOWLEDGED; retained output contains five passing synthetic tests but no real-mount certificate. Termination cause is not proven. Recovery 1 uses only the two original render roots and exact wheel dataset, removes global traversal/planner/evidence mounts, and writes incremental receipts. Original test evidence is reused, not rerun. No scorer recovery is authorized by this preparation alone. Evidence: `'+str(dest/'receipt.json')+'`. No user decision required under existing pre-metric recovery scope.\n')
progress('RESULT v23/direct mount recovery prepared; evidence='+str(dest/'receipt.json'))
checkpoint('v23 prepare direct original mount recovery',
    'Verify private inputs and CPU capacity, submit the distinct direct mount probe once; retain all running F0 gates/scorers and await passing mount certificate before scorer recovery.',
    [dest, folder, 'docs/v21/BLOCKED.md'])
print(json.dumps(dict(status=record['status'], folder=str(folder))), flush=True)
