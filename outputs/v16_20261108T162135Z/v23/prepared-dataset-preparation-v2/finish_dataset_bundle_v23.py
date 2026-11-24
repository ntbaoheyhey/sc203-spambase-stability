"""Correct an unsubmitted W.2 package; preserve the original preparation."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack

docs = reenter()
prior = BASE / 'f0-dataset-v23'
name = 'f0-dataset-v2-v23'
dest = BASE.parent / 'v23/prepared-dataset-preparation-v2'
assert not dest.exists() and not (BASE / name).exists()
assert not (prior / 'submission-intent.json').exists()
assert not (prior / 'submission.json').exists()
registry = read(BASE / 'kaggle-runs.json')['runs']
assert not any(r['ref'] in {read(prior / 'spec.json')['ref'], 'lquangnhtt/sc203-v20-' + name + '-20261110'} for r in registry)
for filename in ('spec.json', 'inputs.json', 'run.py'):
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(prior / filename)]) == (prior / filename).read_bytes()
progress('PRE-STEP v23/W.2 packaging repair before first submit: authority=v23 W.2/W.6 and local-tooling fix-1; duplicate check=original preparation has no intent, remote identity or registry row; account=lquangnhtt CPU/quota=0 GPU. Preserve v1 unchanged and ship the missing authentication module in a new immutable bundle. No training, scoring, audio processing or local tests.')
dest.mkdir(parents=True, exist_ok=False)
package = dest / 'package'
package.mkdir()
files = {}
old_package = BASE.parent / 'v23/prepared-dataset-preparation-v1/package'
for filename in ('prepared_dataset_worker_v23.py', 'test_prepared_dataset_v23.py'):
    path = package / filename
    shutil.copyfile(old_package / filename, path)
    files[filename] = str(path)
account_source = Path('src/sonic_panel/kaggle_accounts.py')
assert 'Native scoped Kaggle credential required; no fallback' in account_source.read_text()
for filename, text in [('sonic_panel/__init__.py', ''),
                       ('sonic_panel/kaggle_accounts.py', account_source.read_text())]:
    path = package / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    files[filename] = str(path)
spec = read(prior / 'inputs.json')
spec['source_hashes'] = {n: sha(p) for n, p in files.items()}
spec['pre_submit_package_fix'] = dict(original_spec=dict(path=str(prior / 'spec.json'), sha256=sha(prior / 'spec.json')),
    cause='Missing sonic_panel.kaggle_accounts dependency; caught before any remote submission',
    scientific_change=False, remote_recovery_count=0)
entry = ('import io,unittest\n'
         'from sonic_panel.kaggle_accounts import authenticate\n'
         'suite=unittest.defaultTestLoader.loadTestsFromName("test_prepared_dataset_v23")\n'
         'log=io.StringIO()\nchecked=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)\n'
         'Path("prepared-dataset-contracts.log").write_text(log.getvalue())\n'
         'assert checked.wasSuccessful() and checked.testsRun==bundle["spec"]["expected_tests"]\n'
         'from prepared_dataset_worker_v23 import main\nmain(bundle["spec"])')
folder = pack(name, spec['account'], files, entry, spec, timeout=7200,
              datasets=[], kernels=read(prior / 'spec.json')['kernels'])
receipt = dict(utc=utc(), status='PREPARED_COMPLETE_DEPENDENCY_PACKAGE', documents=docs,
    folder=str(folder), original_preserved=str(prior), original_spec_sha256=sha(prior / 'spec.json'),
    source_hashes=spec['source_hashes'], local_tests=False, expected_remote_tests=7,
    remote_recovery_count=0, new_jobs=0, metrics=0, gpu_hours=0, local_mac_audio_bytes=0)
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
doc = Path('docs/v23/RECONCILE_v23.md')
with doc.open('a') as f:
    f.write('\n## ' + receipt['utc'] + ' — W.2 unsubmitted dependency omission repaired\n\n'
            'W.2 remains IN PROGRESS. The original unsubmitted bundle omitted its authentication import. '
            'Its bytes are preserved; the new bundle includes the exact adapter and an import preflight. '
            'This local packaging correction consumes no remote recovery. W.1 PASS and every mounted '
            'hash still gate creation of the same private dataset. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/W.2 complete package prepared; evidence=' + str(dest / 'receipt.json') + '; original v1 never submitted, no remote failure or scientific change')
checkpoint('v23 repair W2 package before first submission',
    'First-submit f0-dataset-v2-v23 once; collect original W.1 summaries under the account lock. '
    'Preserve CPU pilots and Pareto collector. Finish native-dev access and I/O profile; no GPU before verified W.1.',
    [dest, folder, doc, account_source, 'scripts/v21/state_checkpoint.py'])
print(json.dumps(dict(folder=str(folder), receipt=str(dest / 'receipt.json'))), flush=True)
