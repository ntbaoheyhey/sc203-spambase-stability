"""Prepare a CPU profile of original cache I/O and the exact paired loader."""
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from pack_job import BASE, pack


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), str(path)
    return dict(path=str(path), sha256=sha(path))


def main():
    reenter()
    root = BASE.parent
    dest = root / 'v22/cache-io-preparation-v2'
    assert not dest.exists() and not (BASE / 'f0-cache-io-v22').exists()
    original = BASE / 'train-ec-p21-r1-v22'
    previous = read(pin(original / 'inputs.json')['path'])
    result = read(pin(original / 'collected/train-ec-owner/result.json')['path'])
    assert result['status'] == 'COMPLETE_FROZEN_TRAIN_EC_PARTITION'
    ec = original / 'collected' / result['result']['path']
    assert sha(ec) == result['result']['sha256']
    template = read(root / 'v22/paired-f0-preparation-v1/fgd-template.json')
    progress('PRE-STEP v22/cache I/O profile preparation: authority=v22 F0/V.4 and fix-1/section 5e; duplicate check=original p21 audio/EC COMPLETE, no cache-I/O owner or intent, original GPU profile retained; account=lquangnhtt CPU/GPU=0. Finish inherited shared-loader work, verify multi-variant latent ownership, and package one original-cache timing job; no encoder, training, metric or Mac audio transfer.')
    files = {
        'f0_cache_io_worker_v22.py': '.qa/v21/scripts/f0_cache_io_worker_v22.py',
        'paired_oracle_worker_v22.py': '.qa/v21/scripts/paired_oracle_worker_io_v22.py',
        'train_ec_owner_v22.py': '.qa/v21/scripts/train_ec_owner_v22.py',
        'stage_original_metadata_v22.py': '.qa/v21/scripts/stage_original_metadata_v22.py',
        'offline_bootstrap_worker.py': '.qa/v21/scripts/offline_bootstrap_worker.py',
        'kaggle_runtime.py': 'scripts/v20/kaggle_runtime.py',
        'wheels-expected.json': str(root / 'v21/offline-wheels-v1/expected.json'),
        'sonic_panel/__init__.py': 'src/sonic_panel/__init__.py',
        template['gate_table']['path']: template['gate_table']['path'],
        previous['cache']['audio_result']['path']: previous['cache']['audio_result']['path'],
        str(ec): str(ec),
    }
    modules = ('fgd', 'dft', 'fgd_contracts', 'fgd_training', 'fgd_budget', 'paired_decoder_training',
               'fgd_training_io', 'fgd_audio_channels', 'fgd_clean_cache', 'fgd_train_audio', 'fgd_train_shards')
    for module in modules:
        files['sonic_panel/' + module + '.py'] = 'src/sonic_panel/' + module + '.py'
    for module in ('fgd_training_io', 'paired_decoder_training', 'dft'):
        files['tests/v22/test_' + module + '.py'] = 'tests/v22/test_' + module + '.py'
    files['test_cache_io_resolver_v22.py'] = '.qa/v21/scripts/test_cache_io_resolver_v22.py'
    for module in ('fgd_clean_cache', 'fgd_train_audio'):
        files['tests/v21/test_' + module + '.py'] = 'tests/v21/test_' + module + '.py'
    dest.mkdir(parents=True, exist_ok=False)
    package = dest / 'package'
    for name, source in files.items():
        target = package / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    subprocess.run(['python3', '-m', 'py_compile', *[str(package / n) for n in files if n.endswith('.py')]], check=True)
    test_modules = ['test_fgd_training_io', 'test_paired_decoder_training', 'test_dft', 'test_cache_io_resolver_v22']
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(str(p.resolve()) for p in (package, package / 'tests/v21', package / 'tests/v22')))
    tested = subprocess.run([str(Path('.qa/v14-device/bin/python').absolute()), '-m', 'unittest', *test_modules], cwd=package, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    (dest / 'tests.log').write_text(tested.stdout.replace(str(Path.home()), '<HOME>'))
    assert tested.returncode == 0 and 'Ran 28 tests' in tested.stdout, tested.stdout[-2500:]
    spec = dict(account='lquangnhtt', cache=copy.deepcopy(previous['cache']), model_files=previous['model_files'],
                offline_bootstrap=previous['offline_bootstrap'], gate_archive=previous['gate_archive'],
                gate_members=previous['gate_members'], ec_result=pin(ec),
                source_hashes={name: sha(source) for name, source in files.items()},
                test_modules=test_modules, expected_tests=28, profile_steps=8,
                seed=template['training']['seed'], batch_size=template['training']['batch_size'],
                latent_window=template['training']['latent_window'], worker_deadline_seconds=1500)
    refs = [read(BASE / 'train-audio-p21-v22/submission.json')['ref'].removeprefix('/code/'),
            read(original / 'submission.json')['ref'].removeprefix('/code/')]
    datasets = read(original / 'spec.json')['datasets']
    entry = 'import time\nsession_started=time.monotonic()\nfrom offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nsys.path[:0]=["tests/v21","tests/v22"]\nfrom f0_cache_io_worker_v22 import main\nmain(bundle["spec"],session_started)'
    folder = pack('f0-cache-io-v22', 'lquangnhtt', files, entry, spec, timeout=1800, kernels=refs, datasets=datasets)
    plan = dict(jobs=[dict(account='lquangnhtt', folder=str(folder), source_refs=refs, datasets=datasets)], private_only=True)
    (dest / 'access-plan.json').write_text(json.dumps(plan, indent=2) + '\n')
    receipt = dict(utc=utc(), status='PREPARED_ORIGINAL_CACHE_CPU_IO_PROFILE', folder=str(folder),
                   audio=previous['cache']['audio_result'], ec=pin(ec), tests=28, source_hashes=spec['source_hashes'],
                   source_review='A clean latent has one source-level owner; all seven variant-specific clean receipts are verified, and the EC owner must match one of them. It need not equal every variant receipt.',
                   full_training_cache=False, jobs_submitted=0, metric_calls=0, model_calls=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v22/cache I/O profile prepared: 28 synthetic tests PASS; shared original-byte loader and source-level latent owner verified; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 prepare original cache I/O measurement',
        'Verify cache-I/O owner inputs and submit once; continue unique EC owners while preserving original audio jobs and blend collector. Full train cache and measured common budget precede both F0 arms.',
        [dest, root / 'v22/cache-io-preparation-v1', folder, 'src/sonic_panel/fgd_training_io.py', 'tests/v22/test_fgd_training_io.py'])
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), folder=str(folder))), flush=True)


if __name__ == '__main__':
    main()
