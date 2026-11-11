"""Prepare the first full-length CPU evaluation timing owner, without real audio."""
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
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), str(path)
    return dict(path=str(path), sha256=sha(path))


def main():
    reenter()
    root = BASE.parent
    dest = root / 'v22/f0-eval-cpu-profile-preparation-v2'
    name = 'f0-eval-cpu-v22'
    assert not dest.exists() and not (BASE / name).exists()
    assert not any(name in row['ref'] for row in read(BASE / 'kaggle-runs.json')['runs'])
    original = read(pin(BASE / 'f0-profile-v22/inputs.json')['path'])
    original_spec = read(pin(BASE / 'f0-profile-v22/spec.json')['path'])
    boot_path = BASE / 'bootstrap-dft-execution-v22/collected/dft-execution-bootstrap/result.json'
    boot = read(pin(boot_path)['path'])
    assert boot['status'] == 'PASS_SYNTHETIC_DFT_RENDER_SCORE_CONTRACTS' and boot['tests'] == 64
    source_package = root / 'v22/dft-execution-preparation-v2/package'
    files = {}
    for relative, digest in boot['source_hashes'].items():
        source = source_package / relative
        assert pin(source)['sha256'] == digest
        files[relative] = str(source)
    for relative in ('train_ec_owner_v22.py', 'stage_original_metadata_v22.py'):
        source = root / 'v22/matched-device-profile-v1/package' / relative
        assert pin(source)['sha256'] == original['source_hashes'][relative]
        files[relative] = str(source)
    files['f0_eval_cpu_profile_v22.py'] = '.qa/v21/scripts/f0_eval_cpu_profile_v22.py'
    files[original['gate_table']['path']] = original['gate_table']['path']
    assert pin(original['gate_table']['path']) == original['gate_table']
    assert read(original['phase_r_analysis']['path'])['decision_branch'] == 'CODEC_G2_ALLOWED'
    progress('PRE-STEP v22/bind first full-length CPU evaluation profile: authority=v22 F0/5e; '
        'duplicate check=absent immutable owner and registry identity, original 64-test certification reused; '
        'account=lquangnhtt, CPU only/GPU=0. Pin original model and exact rendering code; synthetic '
        'arrays only, no scientific data, optimizer step, metric or checkpoint selection.')
    dest.mkdir(parents=True, exist_ok=False)
    package = dest / 'package'
    for relative, source in files.items():
        target = package / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    subprocess.run(['python3', '-m', 'py_compile',
        *[str(package / relative) for relative in files if relative.endswith('.py')]], check=True)
    env = dict(os.environ, PYTHONPATH=str(package.resolve()))
    check = subprocess.run([str(Path('.qa/v14-device/bin/python').absolute()), '-c',
        'import f0_eval_cpu_profile_v22, train_ec_owner_v22, stage_original_metadata_v22; '
        'from sonic_panel.fgd_f0_evaluation import render_fixed_arms; '
        'from sonic_panel.dft_f0 import render_latent_only'], cwd=package, env=env,
        text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (dest / 'imports.redacted.log').write_text(check.stdout.replace(str(Path.home()), '<HOME>'))
    assert check.returncode == 0, check.stdout[-1000:]
    spec = copy.deepcopy(original)
    spec['source_hashes'] = {relative: sha(source) for relative, source in files.items()}
    spec['worker_deadline_seconds'] = 6600
    spec['scientific_training'] = False
    spec['real_audio'] = False
    spec['metric_calls'] = 0
    spec['original_runtime_certification'] = pin(boot_path)
    entry = ('import time\nsession_started=time.monotonic()\n'
        'from offline_bootstrap_worker import main as bootstrap\n'
        'bootstrap(bundle["spec"]["offline_bootstrap"])\n'
        'from f0_eval_cpu_profile_v22 import main\nmain(bundle["spec"],session_started)')
    folder = pack(name, spec['account'], files, entry, spec, gpu=False, timeout=7200,
        datasets=original_spec['datasets'])
    assert len(read(folder / 'spec.json')['title']) <= 50
    record = dict(utc=utc(), status='PREPARED_FIRST_SYNTHETIC_CPU_F0_EVALUATION_PROFILE',
        folder=str(folder), original_runtime=pin(boot_path),
        original_model_profile=pin(BASE / 'f0-profile-v22/collected/f0-profile/result.json'),
        source_hashes=spec['source_hashes'], numerical_modules_changed=False,
        latent_shape=[1, 64, 645], waveform_shape=[1, 2, 645 * 2048],
        isolated_imports='PASS', hard_timeout_seconds=7200,
        training_steps=0, metric_calls=0, gpu_hours=0, real_audio=False,
        scope='Measure both unchanged full-length renderers on synthetic arrays; '
              'no scientific training, real-data generation or quality gate result.',
        next='First-submit the unique private CPU profile after original GPU first submissions; '
             'collect its timing before binding complete-source F0 evaluation owners.')
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v22/full-length CPU evaluation profile prepared; isolated imports and exact '
        'original source pins PASS; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 prepare full-length CPU F0 evaluation timing', record['next'],
        [dest, folder, root / 'v22/f0-eval-cpu-profile-preparation-v1/imports.redacted.log'])
    print(json.dumps(dict(status=record['status'], folder=str(folder))), flush=True)


if __name__ == '__main__':
    main()
