"""Prepare one diagnosed W2 CPU recovery; original owner stays immutable."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack

docs = reenter()
base = BASE.parent
diagnoses = sorted((base / 'v23/mount-diagnosis').glob('*/receipt.json'))
assert diagnoses
diagnosis_path = diagnoses[-1]
diagnosis = read(diagnosis_path)
assert diagnosis['dataset']['absence_confirmed'] and diagnosis['metadata_bindings_match']
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(diagnosis_path)]) == diagnosis_path.read_bytes()
original = BASE / 'f0-dataset-v2-v23'
assert read(original / 'latest-status.json')['status'] == 'ERROR'
dest = base / 'v23/prepared-dataset-recovery-r1'
name = 'f0-dataset-r1-v23'
assert not dest.exists() and not (BASE / name).exists()
assert not any(name in row['ref'] for row in read(BASE / 'kaggle-runs.json')['runs'])
progress('PRE-STEP v23/W.2 recovery preparation: authority=W.2/W.6 and diagnosed pre-metric infrastructure recovery rule; duplicate check=original ERROR with no creation receipt, complete authenticated owner dataset inventory proves target absent, unique recovery folder/ref; account=lquangnhtt prospective CPU/quota=0 GPU. Repair only notebook-mount lookup and 403-safe absence verification. Keep original sampler, every window/EC/sigma byte and scientific settings. Fourteen contracts execute on Kaggle only.')
package = dest / 'package'
package.mkdir(parents=True, exist_ok=False)
files = {}
for source, target in [('.qa/v21/scripts/prepared_dataset_worker_r1_v23.py', 'prepared_dataset_worker_v23.py'),
                       ('.qa/v21/scripts/test_prepared_dataset_r1_v23.py', 'test_prepared_dataset_v23.py'),
                       ('src/sonic_panel/kaggle_accounts.py', 'sonic_panel/kaggle_accounts.py'),
                       (str(base / 'v23/prepared-dataset-preparation-v2/package/sonic_panel/__init__.py'), 'sonic_panel/__init__.py')]:
    path = package / target
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, path)
    files[target] = str(path)
spec = read(original / 'inputs.json')
sampler = BASE / 'f0-sampler-v23'
collection = read(sampler / 'summary-collection.json')
pin, = [p for p in collection['files'] if p['path'].endswith('/f0-sampler-replay/result.json')]
assert sha(pin['path']) == pin['sha256']
spec.update(source_hashes={name: sha(path) for name, path in files.items()},
            replay_pin=pin, expected_tests=14,
            diagnosed_recovery=dict(attempt=1, classification='PRE_METRIC_INFRASTRUCTURE',
                original_identity=read(original / 'submission.json'),
                diagnosis=dict(path=str(diagnosis_path), sha256=sha(diagnosis_path)),
                remedy=diagnosis['remedy'], scientific_change=False))
entry = ('import io,unittest\n'
         'from sonic_panel.kaggle_accounts import authenticate\n'
         'suite=unittest.defaultTestLoader.loadTestsFromName("test_prepared_dataset_v23")\n'
         'log=io.StringIO()\nchecked=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)\n'
         'Path("prepared-dataset-contracts.log").write_text(log.getvalue())\n'
         'assert checked.wasSuccessful() and checked.testsRun==bundle["spec"]["expected_tests"]\n'
         'from prepared_dataset_worker_v23 import main\nmain(bundle["spec"])')
folder = pack(name, spec['account'], files, entry, spec, timeout=7200,
              datasets=[], kernels=read(original / 'spec.json')['kernels'])
record = dict(utc=utc(), status='PREPARED_DIAGNOSED_W2_RECOVERY_R1', documents=docs,
              folder=str(folder), diagnosis=spec['diagnosed_recovery'], replay_pin=pin,
              source_hashes=spec['source_hashes'], expected_remote_tests=14,
              local_tests=False, new_jobs=0, metric_calls=0, gpu_hours=0,
              dataset=spec['dataset'], dataset_absence_verified=True)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
cache = BASE / 'f0-cache-check-v23/collected/cache-consumer-bootstrap/result.json'
cache_result = read(cache)
assert cache_result['status'] == 'PASS_PREPARED_CACHE_CONTRACTS' and cache_result['tests'] == 10
assert cache_result['source_hashes'] == read(BASE / 'f0-cache-check-v23/inputs.json')['source_hashes']
doc = Path('docs/v23/RECONCILE_v23.md')
with doc.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — W.1 closed; W.2 diagnosed recovery ready\n\n'
                 '| Item | Current state | Evidence |\n|---|---|---|\n'
                 '| W.1 exact sampler and bounds | DONE: both 77-step / 308-window traces pass; zero violations; CUDA cause remains unknown | `' + pin['path'] + '`, SHA256 `' + pin['sha256'] + '` |\n'
                 '| W.2 dataset | IN PROGRESS: original lookup failure diagnosed; one distinct CPU recovery prepared, not submitted | `' + str(dest / 'receipt.json') + '` |\n'
                 '| W.2 consumer contracts | DONE: 10/10 Kaggle tests pass; real mounted dataset still required | `' + str(cache) + '`, SHA256 `' + sha(cache) + '` |\n'
                 '| W.3 literature and encoder-X contracts | DONE for preparation; pinned-weight profile and F1 integration pending | prior original 13/13 certificate |\n'
                 '| F0 paired CPU quality | IN PROGRESS: preserve both original CPU pilots; no quality result | original submitted identities |\n'
                 '| F1 / F2 | NOT STARTED, independently gated | no F0 quality pass |\n\n'
                 'No new authorization entry, repeated sampler, new encoding or repeated metric. '
                 'All tests and packaging remain on Kaggle; Mac edits and checks small metadata only.\n')
progress('RESULT v23/W.2 recovery prepared; W1 PASS and cache contracts verified; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 prepare diagnosed W2 mount recovery',
           'First-submit f0-dataset-r1-v23 once; preserve original CPU pilots. Resume serial Pareto collection with original-file adoption, then continue registered owners without rescoring. Prepare single-T4 recovery only after W2 mounted verification and fresh quota.',
           [dest, folder, doc])
print(json.dumps(dict(folder=str(folder), receipt=str(dest / 'receipt.json'))), flush=True)
