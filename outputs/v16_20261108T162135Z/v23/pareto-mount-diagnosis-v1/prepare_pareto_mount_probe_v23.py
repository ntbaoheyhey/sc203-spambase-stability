"""Package one metadata-only mount diagnostic and preserve original failures."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack

docs = reenter()
dest = BASE.parent / 'v23/pareto-mount-diagnosis-v1'
assert not dest.exists()
assert not (BASE / 'blend-plan-mount-check-v23').exists()
failures, renders, kernels = [], [], []
datasets = []
for name in ['blend-score-owner-01-v23', 'blend-score-pq-owner-09-v23']:
    folder = BASE / name
    meta, spec = read(folder / 'spec.json'), read(folder / 'inputs.json')
    failure_path = folder / 'collected-summary/pareto-launch-failure.json'
    for p in [folder / 'spec.json', folder / 'inputs.json', folder / 'summary-collection.json', failure_path]:
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(p)]) == p.read_bytes()
    assert read(folder / 'summary-collection.json')['status'] == 'ERROR'
    failure = read(failure_path)
    assert failure['stage'] in ('offline-bootstrap', 'certified-scoring')
    failures.append(dict(folder=str(folder), failure=dict(path=str(failure_path), sha256=sha(failure_path)), detail=failure))
    rendered = Path(spec['render_result']['path']).parents[2]
    identity = read(rendered / 'submission.json')
    ref = identity['ref'].removeprefix('/code/')
    assert ref in meta['kernels']
    renders.append(dict(job=name, ref=ref, report_directory=Path(spec['render_result']['path']).parent.name, sha256=spec['render_result']['sha256']))
    kernels += [k for k in meta['kernels'] if 'visqol' not in k]
    datasets += meta['datasets']
    wheels = spec['offline_bootstrap']
progress('PRE-STEP v23/original Pareto mount probe binding: authority=W.6/5e; duplicate check=two terminal original failures before metric entry and no probe identity; account=lquangnhtt/CPU/GPU=0. Bind one standard-library-only remote probe of original metadata and wheel bytes; no local test, scoring or recovery.')
dest.mkdir(parents=True)
files = {'sonic_panel/__init__.py': 'src/sonic_panel/__init__.py',
         'sonic_panel/pareto_mount_scope.py': 'src/sonic_panel/pareto_mount_scope.py',
         'test_pareto_mount_scope.py': 'tests/v23/test_pareto_mount_scope.py',
         'pareto_mount_probe_worker_v23.py': '.qa/v21/scripts/pareto_mount_probe_worker_v23.py'}
spec = dict(account='lquangnhtt', source_hashes={k:sha(v) for k,v in files.items()}, renders=renders, wheels=wheels)
folder = pack('blend-plan-mount-check-v23', spec['account'], files,
              'from pareto_mount_probe_worker_v23 import main\nmain(bundle["spec"])',
              spec, timeout=1800, datasets=list(dict.fromkeys(datasets)), kernels=list(dict.fromkeys(kernels)))
receipt = dict(utc=utc(), status='PREPARED_READ_ONLY_MOUNT_DIAGNOSIS', documents=docs,
               failures=failures, folder=str(folder), source_hashes=spec['source_hashes'],
               local_tests=0, new_jobs=0, recovery_attempts=0, gpu_hours=0,
               diagnosis='Global report search may include the planner metadata echo; confirm actual candidates before owner-scoped recovery. PQ wheel PermissionError is a separate failure and requires verified readback.')
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
for script in [Path(__file__), Path('.qa/v21/scripts/pareto_mount_probe_worker_v23.py')]:
    shutil.copyfile(script, dest / script.name)
with Path('docs/v21/BLOCKED.md').open('a') as f:
    f.write('\n## '+receipt['utc']+' — Pareto pre-metric mount failures\n\n'
            '- Original blend owner 01 fails at global rendered-report discovery before model staging or any metric; original supplemental PQ owner 09 fails while reading the pinned wheel archive before bootstrap completes.\n'
            '- Each has one original attempt and zero recoveries; immutable failures/logs and original jobs are retained. These are distinct infrastructure failures, not F0 or Pareto scientific verdicts.\n'
            '- Next: one read-only Kaggle mount probe with five synthetic metadata contracts. It checks canonical owner paths, metadata echoes, and the exact wheel hash without pip/model/audio/scoring. Only a passing probe can bind a recovery. Keep all active scorers untouched; hold unused scorer templates with the global-search problem.\n'
            '- User decision: none under the existing pre-metric recovery authority; all gates, pins and unique request owners stay fixed. Evidence: `'+str(dest/'receipt.json')+'`.\n')
progress('RESULT v23/read-only Pareto mount probe prepared; original failures retained; evidence='+str(dest/'receipt.json'))
with Path('docs/v23/RECONCILE_v23.md').open('a') as f:
    f.write('\n## '+receipt['utc']+' — resumed original mount diagnosis\n\n'
            '| Item | State | Evidence / next action |\n|---|---|---|\n'
            '| Phase R, W.1 replay, W.2 cache, W.3 research/contracts/profile | DONE | Prior immutable receipts retained. |\n'
            '| Matched CPU F0 training and all 38 score collections | DONE | Original 77-step pair retained. |\n'
            '| Independent F0 gate analyses | IN PROGRESS | Original identities preserved; current poll receipts in STATE. |\n'
            '| Blend/PQ scoring | IN PROGRESS | Two original pre-metric mount failures diagnosed; active jobs preserved. |\n'
            '| Read-only mount probe | IN PROGRESS | Prepared once; no scorer recovery before verified diagnosis. |\n'
            '| Full Pareto, G-F1, two-seed robustness, F2 | NOT STARTED | Full-support evidence and unchanged gates required. |\n\n'
            'Evidence: `'+str(dest/'receipt.json')+'`. Existing v23 authorization retained once. The inherited helper had a literal newline escape in a Python statement; repaired before py_compile/execution, with no remote effect.\n')
checkpoint('v23 diagnose original Pareto mount failures',
           'Verify private inputs and submit the unique metadata-only mount probe on lquangnhtt. Preserve active original gates/scorers. Report contract v2 awaits a free mnhcutephoomaique CPU slot; no scorer recovery before the mount diagnosis passes.',
           [dest, folder, 'src/sonic_panel/pareto_mount_scope.py', 'tests/v23/test_pareto_mount_scope.py', 'docs/v21/BLOCKED.md', 'docs/v23/RECONCILE_v23.md'])
print(json.dumps(dict(status=receipt['status'], folder=str(folder))))
