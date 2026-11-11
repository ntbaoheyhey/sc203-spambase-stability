"""Recover only the diagnosed test-package import failure; retain numerical bytes."""
import json
import os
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
    documents = reenter()
    source = BASE.parent / 'v22/f0-evaluation-transport-preparation-v1'
    original = BASE / 'f0-eval-check-v22'
    preparation = pin(source / 'receipt.json')
    prepared = read(preparation['path'])
    collection = pin(original / 'metadata-collection.json')
    assert read(collection['path'])['status'] == 'ERROR'
    for member in read(collection['path'])['files']:
        assert pin(member['path'])['sha256'] == member['sha256']
    failure = pin(original / 'collected/f0-eval-transport-bootstrap/tests.log')
    failed_text = Path(failure['path']).read_text()
    assert "No module named 'tests.v21'" in failed_text and "No module named 'tests.v22'" in failed_text
    assert 'FAILED (errors=7)' in failed_text
    parent = read(pin(original / 'spec.json')['path'])
    inputs = read(pin(original / 'inputs.json')['path'])
    name = 'f0-eval-check-r1-v22'
    dest = BASE.parent / 'v22/f0-evaluation-runtime-recovery-v1'
    assert not dest.exists() and not (BASE / name).exists()
    assert not any(name in row['ref'] for row in read(BASE / 'kaggle-runs.json')['runs'])
    assert inputs['expected_tests'] == 98 and inputs['source_hashes'] == prepared['source_hashes']
    progress('PRE-STEP v22/F0 CPU test-package recovery preparation: authority=v22 sections 2/5b/5e '
             'and pre-metric recovery; duplicate check=original ERROR collection and traceback, no recovery '
             'identity or folder; account=lquangnhtt/CPU/GPU=0. Add explicit local tests package markers '
             'and verify imported test origins. Original scientific sources, test cases, runtime and gates stay unchanged.')
    dest.mkdir(parents=True, exist_ok=False)
    package = dest / 'package'
    files = {}
    for relative, digest in prepared['source_hashes'].items():
        prior = source / 'package' / relative
        assert pin(prior)['sha256'] == digest
        path = package / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(prior, path)
        files[relative] = str(path)
    marker_names = ('tests/__init__.py', 'tests/v21/__init__.py', 'tests/v22/__init__.py')
    for name_in_package in marker_names:
        assert name_in_package not in files
        target = package / name_in_package
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text('')
        files[name_in_package] = str(target)
    hashes = {name_in_package: sha(path) for name_in_package, path in files.items()}
    assert all(hashes[name_in_package] == digest for name_in_package, digest in prepared['source_hashes'].items())
    entry = ('import hashlib,importlib,io,time,unittest\n'
             'started=time.monotonic()\n'
             'assert not Path("STOP").exists()\n'
             'for name,digest in bundle["spec"]["source_hashes"].items():\n'
             ' assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest\n'
             'from offline_bootstrap_worker import main as bootstrap\n'
             'bootstrap(bundle["spec"]["offline_bootstrap"])\n'
             'origins={}\n'
             'for name in bundle["spec"]["test_modules"]:\n'
             ' module=importlib.import_module(name)\n'
             ' expected=Path(name.replace(".","/")+".py").resolve()\n'
             ' assert Path(module.__file__).resolve()==expected\n'
             ' origins[name]=str(expected.relative_to(Path.cwd()))\n'
             'suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in bundle["spec"]["test_modules"])\n'
             'log=io.StringIO()\n'
             'checked=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)\n'
             'out=Path("f0-eval-transport-bootstrap");out.mkdir(exist_ok=False)\n'
             '(out/"tests.log").write_text(log.getvalue())\n'
             'assert checked.wasSuccessful() and checked.testsRun==bundle["spec"]["expected_tests"]\n'
             'record=dict(status="PASS_PINNED_F0_FINAL_TRANSPORT",account=bundle["spec"]["account"],'
             'tests=checked.testsRun,source_hashes=bundle["spec"]["source_hashes"],'
             'original_source_hashes=bundle["spec"]["original_source_hashes"],'
             'test_module_origins=origins,preparation=bundle["spec"]["preparation"],'
             'wall_seconds=time.monotonic()-started,model_calls=0,metric_calls=0,training_steps=0,gpu_hours=0,real_audio=False)\n'
             '(out/"result.json").write_text(json.dumps(record,indent=2)+"\\n")\n'
             'print(json.dumps(record),flush=True)')
    # A separate installed-looking package must not override the explicit local test package.
    shadow = dest / 'shadow/tests'
    shadow.mkdir(parents=True)
    (shadow / '__init__.py').write_text('raise RuntimeError("Foreign test package imported")\n')
    runner = package / 'verify_packaged_tests.py'
    runner.write_text('import importlib,sys,unittest\nfrom pathlib import Path\n'
                      'sys.path[:0]=[str(Path.cwd()),sys.argv[1]]\n'
                      'names='+repr(inputs['test_modules'])+'\n'
                      'for name in names:\n'
                      ' module=importlib.import_module(name)\n'
                      ' assert Path(module.__file__).resolve()==(Path.cwd()/(name.replace(".","/")+".py")).resolve()\n'
                      'suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in names)\n'
                      'result=unittest.TextTestRunner(verbosity=2).run(suite)\n'
                      'assert result.wasSuccessful() and result.testsRun==98\n')
    subprocess.run(['python3', '-m', 'py_compile', str(runner)], check=True)
    checked = subprocess.run([str(Path('.qa/v14-device/bin/python').absolute()), '-I',
                              str(runner.absolute()), str(shadow.parent.absolute())], cwd=package,
                             text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (dest / 'tests.redacted.log').write_text(checked.stdout.replace(str(Path.home()), '<HOME>'))
    assert checked.returncode == 0 and 'Ran 98 tests' in checked.stdout, checked.stdout[-4000:]
    spec = dict(inputs, source_hashes=hashes, original_source_hashes=prepared['source_hashes'],
                original_failed_collection=collection, original_failure=failure,
                recovery=1, recovery_change='Explicit test package markers and imported-module provenance only')
    folder = pack(name, parent['account'], files, entry, spec,
                  timeout=parent['timeout_s'], datasets=parent['datasets'])
    record = dict(utc=utc(), status='PREPARED_TEST_PACKAGE_ONLY_F0_RUNTIME_RECOVERY', documents=documents,
                  original_collection=collection, original_failure=failure, preparation=preparation,
                  folder=str(folder), source_hashes=hashes, original_source_hashes=prepared['source_hashes'],
                  added_files=list(marker_names), local_tests=98, shadow_package_isolation='PASS',
                  numerical_modules_changed=False, metric_calls=0, model_calls=0, new_jobs=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v22/F0 test-package recovery: 98 isolated packaged tests PASS, original numerical hashes '
             'unchanged; recovery not yet submitted; evidence='+str(dest / 'receipt.json'))
    checkpoint('v22 prepare diagnosed F0 runtime test package recovery',
               'Submit the unique CPU f0-eval-check-r1-v22 once, then verify its original certification. '
               'Continue original pilots and prepared third Pareto owner; do not open F1/F2.', [dest, folder])
    print(json.dumps(dict(folder=str(folder), receipt=str(dest / 'receipt.json'))), flush=True)


if __name__ == '__main__':
    main()
