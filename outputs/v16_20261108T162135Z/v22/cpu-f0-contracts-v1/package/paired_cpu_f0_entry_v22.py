"""CPU-only F0 recovery, retaining the original cache and scientific sources."""
import copy
import io
import json
from pathlib import Path
import time
import unittest

from cpu_f0_budget_v22 import require, validate_cpu_matched_plans

CPU_OVERLAY_FIELDS = {'training', 'execution', 'execution_feasibility', 'matched_plans',
                      'runtime_bootstrap', 'source_hashes', 'status'}


def checked_cpu_overlay(original, candidate, original_plans, cpu_plans):
    require(set(original) == set(candidate), 'CPU worker spec fields differ from the original')
    for key in original:
        if key not in CPU_OVERLAY_FIELDS:
            require(candidate[key] == original[key], 'Original worker binding changed: ' + key)
    require(all(candidate['source_hashes'].get(path) == digest
                for path, digest in original['source_hashes'].items()),
            'CPU recovery must retain every original scientific source byte')
    require(set(original_plans) == set(cpu_plans) == {'FGD', 'DFT'}, 'Original paired plans absent')
    for arm in ('FGD', 'DFT'):
        require(cpu_plans[arm]['original_plan'] == original_plans[arm], 'Original matched plan changed')
    validate_cpu_matched_plans(cpu_plans)
    arm = candidate['arm']
    require(candidate['training'] == cpu_plans[arm]['training']
            and candidate['execution'] == cpu_plans[arm]['execution'],
            'CPU overlay differs from its matched plan')
    return copy.deepcopy(candidate)


def main(spec, session_started):
    from sonic_panel.fgd_contracts import pinned_json, sha256_file
    from train_ec_owner_v22 import check_runtime, unique_pin
    from stage_original_metadata_v22 import restore
    from paired_f0_entry_v22 import prepare_oracle_spec
    require(not Path('STOP').exists(), 'Root STOP')
    for path, digest in spec['entry_source_hashes'].items():
        require(sha256_file(path) == digest, 'CPU entry source changed')
    runtime = json.loads(Path('offline-bootstrap/result.json').read_text())
    check_runtime(runtime, spec['account'])
    import torch
    require(not torch.cuda.is_available(), 'CPU-only recovery required')
    torch.set_num_threads(2)
    out = Path('paired-cpu-f0-launch')
    out.mkdir(exist_ok=False)

    def write(name, value):
        path = out / name
        with path.open('x') as stream:
            json.dump(value, stream, indent=2, allow_nan=False)
            stream.write('\n')
        return dict(path=str(path), sha256=sha256_file(path))

    try:
        suite = unittest.defaultTestLoader.loadTestsFromNames(
            ['test_cpu_f0_budget_v22', 'test_paired_cpu_f0_entry_v22'])
        log = io.StringIO()
        tested = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
        (out / 'tests.log').write_text(log.getvalue())
        require(tested.wasSuccessful() and tested.testsRun == spec['cpu_contract_tests'],
                'CPU recovery runtime contracts failed')
        ap, lp = spec['gate_archive'], spec['gate_members']
        staging = restore(unique_pin('/kaggle/input', ap['name'], ap), ap,
                          unique_pin('/kaggle/input', lp['name'], lp), lp, Path.cwd())
        original = prepare_oracle_spec(spec, '/kaggle/input')
        original_bootstrap = pinned_json(original['runtime_bootstrap'])
        require(runtime['runtime'] == original_bootstrap['runtime'], 'Original pinned runtime changed')
        candidate = copy.deepcopy(spec['cpu_oracle'])
        for key in ('vae_weights', 'vae_config'):
            require(candidate[key]['sha256'] == original[key]['sha256'], 'Frozen model hash changed')
            candidate[key] = original[key]
        oracle = checked_cpu_overlay(original, candidate, pinned_json(original['matched_plans']),
                                     pinned_json(candidate['matched_plans']))
        require(pinned_json(oracle['execution_feasibility']) ==
                pinned_json(oracle['matched_plans'])[oracle['arm']]['feasibility'],
                'CPU feasibility differs from its matched plan')
        for path, digest in oracle['source_hashes'].items():
            require(sha256_file(path) == digest, 'CPU worker source changed')
        # Generated only after the new contracts and the original runtime proof pass.
        proof = write('cpu-bootstrap.json', dict(status='PASS_SYNTHETIC_PAIRED_CPU_F0_CONTRACTS',
                     tests=tested.testsRun, source_hashes=oracle['source_hashes'],
                     original_bootstrap=original['runtime_bootstrap'], runtime=runtime['runtime'],
                     target_account=spec['account'], device='cpu', metric_calls=0, model_calls=0,
                     training_steps=0, gpu_hours=0))
        oracle['runtime_bootstrap'] = proof
        write('intent.json', dict(status='BOUND_ORIGINAL_CACHE_CPU_RECOVERY',
              original_full_cache=spec['original_full_cache'], original_oracle=spec['oracle'],
              oracle=oracle, tests=tested.testsRun, runtime=runtime, staging=staging,
              elapsed_seconds=time.monotonic() - session_started))
        from paired_cpu_oracle_worker_v22 import main as train
        train(oracle, session_started)
        result = Path(oracle['arm'].lower() + '-f0/result.json')
        write('result.json', dict(status='PAIRED_CPU_WORKER_RETURNED', arm=oracle['arm'],
              worker_result=dict(path=str(result), sha256=sha256_file(result)),
              session_wall_seconds=time.monotonic() - session_started))
    except BaseException as exc:
        write('failure.json', dict(status='PRESERVE_CPU_F0_RECOVERY_EVIDENCE',
              error_type=type(exc).__name__, elapsed_seconds=time.monotonic() - session_started))
        raise
