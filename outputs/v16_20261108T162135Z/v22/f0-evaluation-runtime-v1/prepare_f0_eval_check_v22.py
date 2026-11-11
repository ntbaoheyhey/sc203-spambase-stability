"""Certify the inherited final-only transport in the pinned CPU runtime."""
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
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    return dict(path=str(path), sha256=sha(path))


def main():
    documents = reenter()
    root = BASE.parent
    source = root / 'v22/f0-evaluation-transport-preparation-v1'
    prior_pin = pin(source / 'receipt.json')
    prior = read(prior_pin['path'])
    name = 'f0-eval-check-v22'
    dest = root / 'v22/f0-evaluation-runtime-v1'
    assert not dest.exists() and not (BASE / name).exists()
    assert not any(name in r['ref'] for r in read(BASE / 'kaggle-runs.json')['runs'])
    parent = read(pin(BASE / 'f0-eval-cpu-v22/spec.json')['path'])
    original = read(pin(BASE / 'f0-eval-cpu-v22/inputs.json')['path'])
    assert prior['local_tests'] == 'PASS' and not prior['numerical_modules_changed']
    files = {}
    for relative, digest in prior['source_hashes'].items():
        path = source / 'package' / relative
        assert pin(path)['sha256'] == digest
        files[relative] = str(path)
    progress('PRE-STEP v22/F0 final-transport runtime certification preparation: authority=v22 sections 2/5b/5e; '
             'duplicate check=original CPU profile collected, inherited 98-test package committed, no runtime-certification '
             'owner or registry identity; account=lquangnhtt/CPU/GPU=0. Reuse the exact prepared code and original private '
             'offline dataset. Synthetic contracts only; no model loading, real audio, training, or metric request.')
    dest.mkdir(parents=True, exist_ok=False)
    spec = dict(account=parent['account'], offline_bootstrap=original['offline_bootstrap'],
                source_hashes=prior['source_hashes'], test_modules=prior['test_modules'],
                expected_tests=98, preparation=prior_pin, real_audio=False, gpu_hours=0)
    entry = ('import hashlib,io,time,unittest\n'
             'started=time.monotonic()\n'
             'assert not Path("STOP").exists()\n'
             'for name,digest in bundle["spec"]["source_hashes"].items():\n'
             ' assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest\n'
             'from offline_bootstrap_worker import main as bootstrap\n'
             'bootstrap(bundle["spec"]["offline_bootstrap"])\n'
             'suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in bundle["spec"]["test_modules"])\n'
             'log=io.StringIO()\n'
             'checked=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)\n'
             'out=Path("f0-eval-transport-bootstrap");out.mkdir(exist_ok=False)\n'
             '(out/"tests.log").write_text(log.getvalue())\n'
             'assert checked.wasSuccessful() and checked.testsRun==bundle["spec"]["expected_tests"]\n'
             'record=dict(status="PASS_PINNED_F0_FINAL_TRANSPORT",account=bundle["spec"]["account"],'
             'tests=checked.testsRun,source_hashes=bundle["spec"]["source_hashes"],'
             'preparation=bundle["spec"]["preparation"],wall_seconds=time.monotonic()-started,'
             'model_calls=0,metric_calls=0,training_steps=0,gpu_hours=0,real_audio=False)\n'
             '(out/"result.json").write_text(json.dumps(record,indent=2)+"\\n")\n'
             'print(json.dumps(record),flush=True)')
    folder = pack(name, parent['account'], files, entry, spec, timeout=1800,
                  datasets=parent['datasets'])
    record = dict(utc=utc(), status='PREPARED_PINNED_F0_FINAL_TRANSPORT_CERTIFICATION',
                  documents=documents, preparation=prior_pin, folder=str(folder),
                  original_private_runtime=pin(BASE / 'f0-eval-cpu-v22/metadata-collection.json'),
                  source_hashes=prior['source_hashes'], synthetic_tests=98,
                  new_jobs=0, model_calls=0, metric_calls=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v22/F0 runtime certification prepared: exact inherited 98-test package, '
             'original owner/private datasets; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 prepare final F0 transport runtime certification',
               'Submit the unique CPU f0-eval-check-v22 once; continue next serial Pareto owner and '
               'monitor both original pilots. Final checkpoint and mounted setup remain required.', [dest, folder])
    print(json.dumps(dict(folder=str(folder), receipt=str(dest / 'receipt.json'))), flush=True)


if __name__ == '__main__':
    main()
