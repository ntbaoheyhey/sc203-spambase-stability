"""Preserve original CUDA failures and prepare a synthetic CPU alternative."""
import contextlib
import copy
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack
import reconcile_gpu


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))


def main():
    documents = reenter()
    root = BASE.parent
    dest = root / 'v22/f0-cuda-diagnosis-cpu-profile-v1'
    name = 'f0-train-cpu-v22'
    assert not dest.exists() and not (BASE / name).exists()
    assert not any(name in row['ref'] for row in read(BASE / 'kaggle-runs.json')['runs'])
    progress('PRE-STEP v22/F0 original CUDA diagnosis and CPU alternative: authority=v22 sections 2/5b/5e; '
             'duplicate check=both original terminal identities and first collections, no final checkpoint or '
             'F0 metric owner, no CPU-training profile identity; account=lquangnhtt/CPU/GPU=0. Preserve '
             'both failed pilots and full GPU reservations; prepare synthetic CPU timing only with identical '
             'numerical modules and fixed recipe. No scientific recovery or rescore yet.')
    dest.mkdir(parents=True, exist_ok=False)
    paths = [dest]
    diagnosis = []
    registry = Path('registry/v22-runs.jsonl')
    previous = [json.loads(line) for line in registry.read_text().splitlines()] if registry.exists() else []
    for arm, receipt_name in [('FGD', 'metadata-collection.json'), ('DFT', 'summary-collection.json')]:
        folder = BASE / (arm.lower() + '-f0-oracle-v22')
        receipt_pin = pin(folder / receipt_name)
        receipt = read(receipt_pin['path'])
        assert receipt['status'] == 'ERROR'
        for item in receipt['files']:
            assert sha(item['path']) == item['sha256']
        log = pin(folder / 'collected/kernel.redacted.log')
        assert 'CUDA error: an illegal memory access was encountered' in Path(log['path']).read_text()
        trace_pin = pin(folder / ('collected/' + arm.lower() + '-f0/runs.jsonl'))
        trace = [json.loads(line) for line in Path(trace_pin['path']).read_text().splitlines()]
        steps = [row for row in trace if row['event'] == 'step']
        config_pin = pin(folder / ('collected/' + arm.lower() + '-f0/config.json'))
        config = read(config_pin['path'])
        assert [row['step'] for row in steps] == list(range(1, len(steps) + 1))
        assert len(steps) < config['training']['max_steps']
        assert not (folder / ('collected/' + arm.lower() + '-f0/result.json')).exists()
        accounting = folder / 'gpu-accounting.json'
        assert not accounting.exists(), 'Do not repeat terminal accounting'
        with contextlib.redirect_stdout(io.StringIO()):
            reconcile_gpu.main(folder.name)
        paths.append(accounting)
        row = dict(arm=arm, original_submission=pin(folder / 'submission.json'),
                   collection=receipt_pin, log=log, trace=trace_pin, config=config_pin,
                   completed_steps=len(steps), required_steps=config['training']['max_steps'],
                   final_checkpoint_observed=False, f0_quality_result=None,
                   observed_failure='CUDA illegal memory access; asynchronous stack location is not a root-cause diagnosis',
                   numerical_or_hardware_root_cause='UNKNOWN', scientific_metrics=0,
                   accounting=dict(path=str(accounting), sha256=sha(accounting)))
        diagnosis.append(row)
        event_id = folder.name + '-original-trace-import'
        assert not any(item.get('event_id') == event_id for item in previous)
        with registry.open('a') as stream:
            stream.write(json.dumps(dict(event_id=event_id, utc=utc(), phase='F0-oracle',
                arm=arm, owner=folder.name, status='ERROR_NO_FINAL_CHECKPOINT',
                original_trace=trace_pin, original_config=config_pin, events=trace,
                metric_calls=0, imported_without_reexecution=True)) + '\n')
    original = read(pin(BASE / 'f0-profile-v22/inputs.json')['path'])
    old_spec = read(pin(BASE / 'f0-profile-v22/spec.json')['path'])
    package = dest / 'package'
    original_package = root / 'v22/matched-device-profile-v1/package'
    files = {}
    for relative, digest in original['source_hashes'].items():
        source = original_package / relative
        assert pin(source)['sha256'] == digest
        target = package / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        files[relative] = str(target)
    original_worker = Path(files['f0_profile_worker_v22.py']).read_text()
    worker = original_worker.replace("out = Path('f0-profile')", "out = Path('f0-train-cpu-profile')")
    worker = worker.replace("assert torch.cuda.is_available(), 'No CUDA allocation'\n    devices = [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]\n    assert len(devices) in (1, 2) and all('T4' in name for name in devices)",
                            "assert not torch.cuda.is_available(), 'CPU-only profile required'\n    devices = ['cpu']")
    worker = worker.replace("            torch.cuda.manual_seed_all(config['seed'])\n", '')
    worker = worker.replace(".to('cuda')", ".to('cpu')")
    worker = worker.replace('torch.cuda.synchronize()', 'pass  # CPU operations are synchronous')
    worker = worker.replace('torch.cuda.reset_peak_memory_stats()', 'pass  # CPU process RSS is recorded below')
    worker = worker.replace('max_memory_allocated=torch.cuda.max_memory_allocated(),', 'allocated_t4_count=0, cpu_threads=torch.get_num_threads(),')
    worker = worker.replace('max_memory_reserved=torch.cuda.max_memory_reserved(),', "peak_process_rss=__import__('resource').getrusage(__import__('resource').RUSAGE_SELF).ru_maxrss,")
    worker = worker.replace('device_total_memory=torch.cuda.get_device_properties(0).total_memory,', "device='cpu',")
    worker = worker.replace('torch.cuda.empty_cache()', 'pass  # No CUDA allocator in CPU profile')
    worker = worker.replace('PASS_SYNTHETIC_MATCHED_DEVICE_PROFILE', 'PASS_SYNTHETIC_MATCHED_CPU_TRAIN_PROFILE')
    worker = worker.replace('Charge this entire allocated session conservatively to each F0 arm; reconcile terminal ledger before training',
                            'CPU only, zero T4 allocation. Synthetic optimizer states are diagnostic and must never initialize real training')
    assert worker != original_worker and worker.count('torch.cuda.') == 1
    candidate = Path('.qa/v21/scripts/f0_cpu_train_profile_v22.py')
    candidate.write_text(worker)
    subprocess.run(['python3', '-m', 'py_compile', str(candidate)], check=True)
    files['f0_cpu_train_profile_v22.py'] = str(candidate)
    shutil.copyfile(candidate, package / candidate.name)
    files['f0_cpu_train_profile_v22.py'] = str(package / candidate.name)
    spec = copy.deepcopy(original)
    spec['source_hashes'] = {relative: sha(path) for relative, path in files.items()}
    spec['worker_deadline_seconds'] = 10200
    spec['device'] = 'cpu'
    spec['t4_count'] = 0
    spec['original_diagnosis'] = diagnosis
    spec['scientific_recovery_submitted'] = False
    # All original scientific modules, fixed data/model/loss/sigma pins are unchanged.
    assert all(spec['source_hashes'][key] == value for key, value in original['source_hashes'].items())
    env = dict(os.environ, PYTHONPATH=str(package.resolve()))
    result = subprocess.run([str(Path('.qa/v14-device/bin/python').absolute()), '-c',
        'import f0_cpu_train_profile_v22; from sonic_panel import fgd, dft, fgd_training, paired_decoder_training'],
        cwd=package, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (dest / 'imports.redacted.log').write_text(result.stdout.replace(str(Path.home()), '<HOME>'))
    assert result.returncode == 0, result.stdout[-2000:]
    entry = ('import time\nsession_started=time.monotonic()\n'
        'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
        'from f0_cpu_train_profile_v22 import main\nmain(bundle["spec"],session_started)')
    folder = pack(name, spec['account'], files, entry, spec, gpu=False, timeout=10800, datasets=old_spec['datasets'])
    access = dict(jobs=[dict(account=spec['account'], folder=str(folder), source_refs=[],
                            datasets=old_spec['datasets'])], private_only=True)
    (dest / 'access-plan.json').write_text(json.dumps(access, indent=2) + '\n')
    record = dict(utc=utc(), status='CUDA_ORIGINALS_PARKED_CPU_PROFILE_PREPARED', documents=documents,
        original_pilots=diagnosis, profile_folder=str(folder), source_hashes=spec['source_hashes'],
        scientific_modules_unchanged=True, scientific_recipe_unchanged=True,
        scientific_recoveries_submitted=0, gpu_hours=0, metric_calls=0,
        recurrence='Same observed CUDA failure in both original arms; no unchanged CUDA retry.',
        cpu_alternative_authority='User v22 section 5e: CPU instead of GPU kernel; both arms remain matched.',
        required_before_scientific_recovery=['CPU timing of both arms fits complete locked 77-step jobs',
            'explicit CPU device/session guards and pinned remote contracts',
            'complete original data provenance and immutable matched CPU plans',
            'no use of partial or synthetic checkpoints; preserve both original failed attempts'])
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    blocked = Path('docs/v21/BLOCKED.md')
    with blocked.open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — both original CUDA F0 pilots parked\n\n'
            '- Item: CUDA illegal memory access in both original arms; root cause unknown. FGD completed '
            + str(diagnosis[0]['completed_steps']) + ' steps, DFT ' + str(diagnosis[1]['completed_steps']) +
            '; each required ' + str(diagnosis[0]['required_steps']) + '. No final checkpoint or F0 quality result.\n'
            '- Evidence: `' + str(dest / 'receipt.json') + '`.\n'
            '- Attempts: one original scientific pilot per arm, zero recoveries; all logs, losses and full reservations retained.\n'
            '- Next alternative: matched CPU profile under section 5e, then only a feasible, certified immutable CPU recovery. '
            'No unchanged CUDA retry or evaluation of incomplete weights.\n'
            '- User decision: none for the explicitly permitted CPU alternative; no gate or integrity waiver.\n')
    design = Path('docs/v22/DFT_DESIGN.md')
    with design.open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — original CUDA attempts preserved\n\n'
            'Both original pilots ended in CUDA illegal memory access before their fixed final step. '
            'They have no F0 quality result. Evidence `' + str(dest / 'receipt.json') + '`. '
            'A synthetic CPU training profile is prepared for both unchanged models and loss functions. '
            'Only device execution and diagnostic accounting differ; CPU feasibility, guards and actual recovery remain pending.\n')
    progress('RESULT v22/F0 original CUDA diagnosis: original steps retained; terminal GPU receipts appended once; '
             'CPU profile prepared without scientific retry; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 preserve failed F0 pilots and prepare CPU alternative',
        'Verify private CPU-profile inputs and launch the unique synthetic CPU timing owner; '
        'prepare matched CPU execution guards while original third Pareto owner runs. F0/F1 quality gates remain closed.',
        [*paths, folder, registry, 'registry/v20-gpu-ledger.jsonl', blocked, design])
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), folder=str(folder), status=record['status'])), flush=True)


if __name__ == '__main__':
    main()
