"""One diagnosed pre-model recovery, preserving all scientific worker bytes."""
import copy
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
    assert subprocess.check_output(['git','show','HEAD:' + str(path)]) == path.read_bytes()
    return dict(path=str(path), sha256=sha(path))


def main():
    reenter()
    original = BASE / 'train-ec-p21-v22'
    preparation = BASE.parent / 'v22/train-ec-part21-preparation-v1'
    dest = BASE.parent / 'v22/train-ec-packaging-recovery-v1'
    assert not dest.exists() and not (BASE / 'train-ec-p21-r1-v22').exists()
    failure_path = original / 'collected/train-ec-owner/failure.json'
    failure = read(failure_path)
    assert read(original / 'latest-status.json')['status'] == 'ERROR'
    assert failure['completed_encode_calls'] == failure['metric_calls'] == failure['training_steps'] == 0
    log = original / 'collected/train-ec-owner/tests.log'
    assert "ModuleNotFoundError: No module named 'test_fgd_train_audio'" in log.read_text()
    collection = pin(original / 'metadata-collection.json')
    assert all(sha(p['path']) == p['sha256'] for p in read(collection['path'])['files'])
    progress('PRE-STEP v22/EC p21 packaging diagnosis and recovery preparation: authority=v22 section 5c pre-metric recovery and section 5e; duplicate check=original ERROR collection, zero encoder/metric/training calls, no recovery intent; account=lquangnhtt/CPU/GPU=0. Log proves the synthetic clean-cache test fixture was omitted from the immutable package. Add only its transitive fixture dependencies and verify tests in an isolated package; scientific code/data/model pins remain byte-identical.')
    dest.mkdir(parents=True, exist_ok=False)
    spec = copy.deepcopy(read(original / 'inputs.json'))
    files = {name: str(preparation / 'package' / name) for name in spec['source_hashes']}
    assert all(sha(files[name]) == digest for name, digest in spec['source_hashes'].items())
    added = {
        'tests/v21/test_fgd_train_audio.py': 'tests/v21/test_fgd_train_audio.py',
        'sonic_panel/fgd_train_audio.py': 'src/sonic_panel/fgd_train_audio.py',
        'sonic_panel/fgd_train_shards.py': 'src/sonic_panel/fgd_train_shards.py',
    }
    assert not set(added) & set(files)
    files.update(added)
    package = dest / 'package'
    for name, source in files.items():
        target = package / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    subprocess.run(['python3','-m','py_compile', *[str(package / name) for name in files if name.endswith('.py')]], check=True)
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(package.resolve()), str((package / 'tests/v21').resolve())]))
    with (dest / 'tests.log').open('x') as stream:
        test = subprocess.run([str(Path('.qa/v14-device/bin/python').absolute()), '-m','unittest','test_fgd_clean_cache','test_train_ec_owner_v22','-v'], cwd=package, env=env, stdout=stream, stderr=subprocess.STDOUT)
    text = (dest / 'tests.log').read_text()
    (dest / 'tests.redacted.log').write_text(text.replace(str(Path.home()), '<HOME>'))
    assert test.returncode == 0 and 'Ran 11 tests' in text and text.rstrip().endswith('OK'), text[-3000:]
    spec['source_hashes'] = {name: sha(path) for name,path in files.items()}
    metadata = read(original / 'spec.json')
    entry = 'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nsys.path.insert(0,"tests/v21")\nfrom train_ec_owner_v22 import main\nmain(bundle["spec"])'
    folder = pack('train-ec-p21-r1-v22', metadata['account'], files, entry, spec, timeout=metadata['timeout_s'], datasets=metadata['datasets'], kernels=metadata['kernels'])
    assert len(read(folder / 'spec.json')['title']) <= 50
    result = dict(utc=utc(), status='DIAGNOSED_PRE_MODEL_PACKAGING_RECOVERY_PREPARED', original_collection=collection, original_failure=pin(failure_path), original_tests=pin(log), original_kernel_log=pin(original / 'collected/kernel.redacted.log'), diagnosis='Synthetic test import omitted test_fgd_train_audio and its two source dependencies; failure precedes staging/audio/model calls.', original_attempts=1, recoveries_submitted=0, same_scientific_worker=True, added_files={name:pin(path) for name,path in added.items()}, preserved_hashes=read(original / 'inputs.json')['source_hashes'], isolated_synthetic_tests=11, new_jobs=0, metric_calls=0, gpu_hours=0, folder=str(folder))
    (dest / 'receipt.json').write_text(json.dumps(result,indent=2)+'\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    with Path('docs/v21/BLOCKED.md').open('a') as stream:
        stream.write('\n## ' + result['utc'] + ' — train EC partition 21 packaging diagnosis\n\n- Item: original ERROR before any encoder, training or metric call; synthetic test dependency was missing.\n- Evidence: `' + str(dest / 'receipt.json') + '`; original log, tests and six-file collection retained.\n- Attempts: one original remote attempt; zero recoveries submitted.\n- Next alternative: one separately named recovery with unchanged scientific worker and three added fixture dependencies; all eleven tests pass in the isolated packaged environment. Original private input evidence remains applicable to the identical mounts.\n- User decision: none under v22 pre-metric recovery scope; no gate, data or runtime change.\n')
    progress('RESULT v22/EC packaging diagnosis: isolated 11/11 tests PASS; original worker/model/data hashes unchanged; recovery prepared only. Evidence=' + str(dest / 'receipt.json'))
    paths = [dest / 'receipt.json', dest / Path(__file__).name, dest / 'tests.redacted.log', package, folder, 'docs/v21/BLOCKED.md']
    checkpoint('v22 diagnose EC packaging and prepare one recovery', 'Submit the sole diagnosed EC p21 recovery after original input evidence check; distribute verified unique train caches; collect original p03/p04 and profile matched F0.', paths)
    print(json.dumps(dict(status=result['status'],folder=str(folder))),flush=True)


if __name__ == '__main__':
    main()
