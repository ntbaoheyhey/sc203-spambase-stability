"""Certify new CPU execution guards in the original pinned remote runtime."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))


def main():
    docs = reenter()
    source = BASE.parent / 'v22/cpu-f0-contracts-v1'
    preparation = pin(source / 'receipt.json')
    prepared = read(preparation['path'])
    assert prepared['tests'] == 16 and not prepared['numerical_modules_changed']
    profile_folder = BASE / 'f0-train-cpu-v22'
    profile_inputs = read(pin(profile_folder / 'inputs.json')['path'])
    original = read(pin(profile_folder / 'spec.json')['path'])
    name = 'f0-cpu-check-v22'
    dest = BASE.parent / 'v22/cpu-f0-runtime-preparation-v1'
    assert not dest.exists() and not (BASE / name).exists()
    assert not any(name in row['ref'] for row in read(BASE / 'kaggle-runs.json')['runs'])
    progress('PRE-STEP v22/CPU recovery runtime certification preparation: authority=v22 2/5b/5e; '
             'duplicate check=CPU timing original running, no CPU contract owner or registry identity; '
             'account=lquangnhtt/CPU/GPU=0. Certify only 16 new device/session/immutable-overlay tests; '
             'no data, model, training, scoring or original-test replay.')
    dest.mkdir(parents=True)
    package = dest / 'package'
    package.mkdir()
    files = {}
    for relative, digest in prepared['source_hashes'].items():
        old = source / 'package' / relative
        assert pin(old)['sha256'] == digest
        target = package / relative
        shutil.copyfile(old, target)
        files[relative] = str(target)
    profile_package = BASE.parent / 'v22/f0-cuda-diagnosis-cpu-profile-v1/package'
    for relative in ('offline_bootstrap_worker.py', 'kaggle_runtime.py', 'wheels-expected.json'):
        old = profile_package / relative
        assert pin(old)['sha256'] == profile_inputs['source_hashes'][relative]
        target = package / relative
        shutil.copyfile(old, target)
        files[relative] = str(target)
    hashes = {name: sha(path) for name, path in files.items()}
    spec = dict(account=original['account'], source_hashes=hashes,
                cpu_source_hashes=prepared['source_hashes'], preparation=preparation,
                test_modules=['test_cpu_f0_budget_v22', 'test_paired_cpu_f0_entry_v22'],
                expected_tests=16, offline_bootstrap=profile_inputs['offline_bootstrap'])
    entry = ('import hashlib,importlib,io,time,unittest\n'
             'started=time.monotonic()\n'
             'assert not Path("STOP").exists()\n'
             'for name,digest in bundle["spec"]["source_hashes"].items():\n'
             ' assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest\n'
             'from offline_bootstrap_worker import main as bootstrap\n'
             'bootstrap(bundle["spec"]["offline_bootstrap"])\n'
             'for name in bundle["spec"]["test_modules"]:\n'
             ' module=importlib.import_module(name)\n'
             ' assert Path(module.__file__).resolve()==(Path.cwd()/(name+".py")).resolve()\n'
             'suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in bundle["spec"]["test_modules"])\n'
             'log=io.StringIO()\n'
             'tested=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)\n'
             'out=Path("cpu-f0-contracts");out.mkdir(exist_ok=False)\n'
             '(out/"tests.log").write_text(log.getvalue())\n'
             'assert tested.wasSuccessful() and tested.testsRun==bundle["spec"]["expected_tests"]\n'
             'runtime=json.loads(Path("offline-bootstrap/result.json").read_text())\n'
             'record=dict(status="PASS_PINNED_CPU_F0_EXECUTION_CONTRACTS",account=bundle["spec"]["account"],'
             'tests=tested.testsRun,source_hashes=bundle["spec"]["source_hashes"],'
             'cpu_source_hashes=bundle["spec"]["cpu_source_hashes"],runtime=runtime["runtime"],'
             'preparation=bundle["spec"]["preparation"],wall_seconds=time.monotonic()-started,'
             'model_calls=0,metric_calls=0,training_steps=0,gpu_hours=0,real_audio=False)\n'
             '(out/"result.json").write_text(json.dumps(record,indent=2)+"\\n")\n'
             'print(json.dumps(record),flush=True)')
    datasets = [item for item in original['datasets'] if '/sc203-v21-pinned-metric-wheels-' in item]
    assert len(datasets) == 1
    folder = pack(name, original['account'], files, entry, spec, timeout=1800, datasets=datasets)
    record = dict(utc=utc(), status='PREPARED_CPU_F0_CONTRACT_CERTIFICATION', documents=docs,
                  preparation=preparation, folder=str(folder), source_hashes=hashes,
                  cpu_source_hashes=prepared['source_hashes'], expected_tests=16,
                  private_input_reuse='Exact original profile offline wheels; prior access receipt retained',
                  new_jobs=0, metric_calls=0, model_calls=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v22/CPU recovery runtime certification prepared; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 prepare pinned CPU recovery runtime certification',
               'Submit unique f0-cpu-check-v22 once; monitor CPU training timing and original Pareto owner; '
               'scientific CPU recovery remains gated by complete timing and exact runtime contracts.', [dest, folder])
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), folder=str(folder))), flush=True)


if __name__ == '__main__':
    main()
