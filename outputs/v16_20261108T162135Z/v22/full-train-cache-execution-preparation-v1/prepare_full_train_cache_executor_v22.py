"""Prepare the complete-cache CPU executor from the successful original loader."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0, 'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, read, sha, utc


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), str(path)
    return dict(path=str(path), sha256=sha(path))


def main():
    reenter()
    root = Path('outputs/v16_20261108T162135Z')
    owner = root/'v20b/f0-cache-io-r1-v22'
    result = owner/'collected/f0-cache-io/result.json'
    collection = pin(owner/'metadata-collection.json')
    assert read(collection['path'])['status'] == 'COMPLETE'
    assert all(sha(p['path']) == p['sha256'] for p in read(collection['path'])['files'])
    actual = read(pin(result)['path'])
    inputs = read(pin(owner/'inputs.json')['path'])
    assert actual['status'] == 'PASS_ORIGINAL_TRAIN_CACHE_CPU_IO_PROFILE'
    assert actual['source_hashes'] == inputs['source_hashes']
    dest = root/'v22/full-train-cache-execution-preparation-v1'
    assert not dest.exists()
    progress('PRE-STEP v22/full-cache executor: authority=v22 sections 2/5b/5e; duplicate check=original owner-path I/O PASS, original full-support guard and unchanged original owners; account=none/GPU=0. Package the full 21-partition CPU audit and measured shared loader. Local worker drafting occurred while the pre-step helper awaited the publication mutex; no remote/model/metric call occurred during drafting.')
    package = dest/'package'
    package.mkdir(parents=True)
    prior = root/'v22/cache-io-owner-recovery-v2/package'
    files = {}
    for name, digest in inputs['source_hashes'].items():
        source = prior/name
        assert sha(source) == digest
        if name.startswith('outputs/'):
            continue
        target = package/name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        files[name] = str(target)
    for name in ('full_train_cache_worker_v22.py', 'fgd_train_cache_v22.py', 'test_fgd_train_cache_v22.py'):
        source = Path('.qa/v21/scripts')/name
        shutil.copyfile(source, package/name)
        files[name] = str(package/name)
    subprocess.run(['python3', '-m', 'py_compile', *[p for p in files.values() if p.endswith('.py')]], check=True)
    modules = [*inputs['test_modules'], 'test_fgd_train_cache_v22']
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(str(p.absolute()) for p in
        (package, package/'tests/v21', package/'tests/v22')))
    tested = subprocess.run([str(Path('.qa/v14-device/bin/python').absolute()), '-m', 'unittest', *modules],
        cwd=package, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    (dest/'tests.log').write_text(tested.stdout.replace(str(Path.home()), '<HOME>'))
    assert tested.returncode == 0 and 'Ran 39 tests' in tested.stdout, tested.stdout[-3000:]
    receipt = dict(utc=utc(), status='PREPARED_COMPLETE_TRAIN_CACHE_CPU_EXECUTOR',
        original_io_profile=pin(result), original_collection=collection,
        full_support_guard=pin(root/'v22/full-train-cache-preparation-v1/receipt.json'),
        tests=39, test_modules=modules, source_hashes={name:sha(p) for name,p in files.items()},
        sources=570, samples=3990, partitions=21, new_jobs=0, model_calls=0, metric_calls=0,
        gpu_hours=0, real_cache_verified=False, remote_runtime_certified=False,
        launch_gate='All original audio and EC owners collected and hash-verified, explicit owner mounts, private recipient access, committed full-support input bundle and conservative CPU timeout.')
    (dest/'receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
    shutil.copyfile(__file__, dest/Path(__file__).name)
    with Path('docs/v22/DFT_DESIGN.md').open('a') as stream:
        stream.write('\n## '+utc()+' — owner-bound I/O resolved; complete-cache execution prepared\n\nThe sole I/O recovery passed on the pinned runtime with 31 contracts and eight measured original-data batch loads. The native audio and latent owner paths remove the identical metadata-echo ambiguity while retaining all hash checks. Complete-support CPU execution extends the existing assembly guard; 39 packaged synthetic tests pass. Evidence: `'+str(dest/'receipt.json')+'`. All 21 original EC owners must finish before its sole launch; no F0 quality result is implied.\n')
    progress('RESULT v22/full-cache executor preparation: 39 tests PASS; original I/O result and collection verified; evidence='+str(dest/'receipt.json'))
    checkpoint('v22 prepare full-support CPU cache verification',
        'Finish and collect original EC owners including native-mono partitions; bind full 570-source CPU cache audit, then measured matched F0 plans and fresh quota.',
        [dest, 'docs/v22/DFT_DESIGN.md'])
    print(json.dumps(dict(receipt=str(dest/'receipt.json'), tests=39)), flush=True)


if __name__ == '__main__':
    main()
