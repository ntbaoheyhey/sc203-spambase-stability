"""Prepare a unique Kaggle-only W.2 worker from the original sampler identity."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, reenter, read, sha, utc
from pack_job import BASE, pack

docs = reenter()
name = 'f0-dataset-v23'
dest = BASE.parent / 'v23/prepared-dataset-preparation-v1'
assert not dest.exists() and not (BASE / name).exists()
assert not any(name in r['ref'] for r in read(BASE / 'kaggle-runs.json')['runs'])
source = BASE / 'f0-sampler-v23'
pins = {}
for filename in ('spec.json', 'inputs.json', 'submission.json'):
    path = source / filename
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    pins[filename] = dict(path=str(path), sha256=sha(path))
identity, original, meta = (read(source / n) for n in ('submission.json', 'inputs.json', 'spec.json'))
assert read(source / 'latest-status.json')['status'] == 'COMPLETE'
assert identity['version'] == 1 and not identity['error'] and not meta['gpu']
ref = identity['ref'].removeprefix('/code/')
assert ref.startswith('lquangnhtt/') and original['account'] == 'lquangnhtt'
progress('PRE-STEP v23/W.2 private prepared dataset: authority=W.2/W.6 and 5b; duplicate check=original sampler COMPLETE, no dataset worker identity and unique canonical dataset; account=lquangnhtt CPU/quota=0 GPU. All original-byte hashing, packaging, tests and upload execute in Kaggle. Native scoped session credential must introspect as the same SC203 owner; never use fallback credentials, print tokens or put credentials in Git. Worker requires exact W.1 PASS before any dataset write.')
dest.mkdir(parents=True, exist_ok=False)
package = dest / 'package'
package.mkdir()
files = {}
for filename in ('prepared_dataset_worker_v23.py', 'test_prepared_dataset_v23.py'):
    target = package / filename
    shutil.copyfile(Path('.qa/v21/scripts') / filename, target)
    files[filename] = str(target)
oracle = original['originals']['FGD']['oracle']
spec = dict(account=original['account'], original_kernel=dict(ref=ref, kernel_id=identity['kernel_id'], version=1,
            original_receipts=pins, script_sha256=meta['script_sha256']),
            original_source_hashes=original['source_hashes'], original_submission_pins=original['original_submission_pins'],
            train_manifest=oracle['train_manifest'], train_cache=oracle['train_cache'], sigma=oracle['sigma_receipt'],
            dataset='lquangnhtt/sc203-v23-prepared-f0-20261111', title='SC203 v23 prepared F0 20261111',
            source_hashes={n: sha(p) for n, p in files.items()}, deadline_seconds=7000,
            model_calls=0, metric_calls=0, training_steps=0, gpu_hours=0, expected_tests=7)
entry = ('import io,unittest\n'
         'suite=unittest.defaultTestLoader.loadTestsFromName("test_prepared_dataset_v23")\n'
         'log=io.StringIO()\nchecked=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)\n'
         'Path("prepared-dataset-contracts.log").write_text(log.getvalue())\n'
         'assert checked.wasSuccessful() and checked.testsRun==bundle["spec"]["expected_tests"]\n'
         'from prepared_dataset_worker_v23 import main\nmain(bundle["spec"])')
folder = pack(name, spec['account'], files, entry, spec, timeout=7200, datasets=[], kernels=[ref])
receipt = dict(utc=utc(), status='PREPARED_KAGGLE_ONLY_PRIVATE_DATASET', documents=docs, folder=str(folder),
               original_sampler=pins, original_kernel=spec['original_kernel'], dataset=spec['dataset'],
               source_hashes=spec['source_hashes'], expected_remote_tests=7, local_tests=False,
               native_session_auth='No profile token copied; require native credential and introspected lquangnhtt identity; no fallback',
               input_access='Original private completed output under the same account; hashes verified before reuse in worker',
               source_result_collection_pending=True, w1_pass_claimed=False, new_jobs=0, metric_calls=0, gpu_hours=0,
               new_audio_downloads=0, local_mac_audio_bytes=0)
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
doc = Path('docs/v23/RECONCILE_v23.md')
with doc.open('a') as stream:
    stream.write('\n## ' + receipt['utc'] + ' — W.2 private dataset worker prepared\n\n'
                 'Original W.1 owner is COMPLETE; its PASS report is not yet locally collected. '
                 'A unique CPU worker requires that PASS and every original member hash before packaging/upload. '
                 'The Mac transfers no audio/latent. Native Kaggle session identity must match the allowed owner, '
                 'with no default credentials or credential export. Seven contracts execute only on Kaggle. '
                 'Dataset creation and mounted verification remain pending. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/W.2 worker prepared; evidence=' + str(dest / 'receipt.json') + '; no remote action yet')
checkpoint('v23 prepare Kaggle-only private window dataset',
           'First-submit f0-dataset-v23 once; worker requires original W.1 pass. Preserve running CPU pilots and original Pareto collector. Resolve two missing native-dev access observations, then submit I/O diagnostic. No GPU retry before collected W.1 evidence.',
           [dest, folder, doc])
print(json.dumps(dict(folder=str(folder), receipt=str(dest / 'receipt.json'))))
