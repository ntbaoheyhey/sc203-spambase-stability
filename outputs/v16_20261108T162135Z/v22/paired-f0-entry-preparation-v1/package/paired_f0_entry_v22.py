"""Bind original complete-cache evidence to the unchanged paired F0 worker."""
import copy
import io
import json
from pathlib import Path
import time
import unittest


def require(value, message):
    if not value:
        raise ValueError(message)


def prepare_oracle_spec(spec, input_root):
    from sonic_panel.fgd_contracts import pinned_json, sha256_file
    from owner_mounted_pin_v22 import owner_result_pin
    from train_ec_owner_v22 import unique_pin
    oracle = copy.deepcopy(spec['oracle'])
    original = spec['original_full_cache']
    values = {}
    for key, relative in [('result', 'result.json'), ('cache', 'cache.json'),
                          ('bootstrap', 'bootstrap.json')]:
        pin = original[key]
        mounted = owner_result_pin(input_root, original['owner_ref'],
                                   'full-train-cache-owner/' + relative, pin)
        values[key] = pinned_json(pin)
        require(json.loads(mounted.read_text()) == values[key], 'Original full-cache bytes differ')
    result, cache, bootstrap = (values[k] for k in ('result', 'cache', 'bootstrap'))
    require(result['status'] == 'PASS_COMPLETE_ORIGINAL_TRAIN_CACHE_CPU_AUDIT'
            and result['sources'] == 570 and result['samples'] == 3990
            and result['partitions'] == 21 and result['tests'] == 39
            and result['complete_original_source_support'] is True
            and result['model_calls'] == result['metric_calls'] == result['scientific_training_steps'] == 0,
            'Original complete-support CPU audit required')
    require(result['cache']['sha256'] == original['cache']['sha256'], 'Cache result binding changed')
    require(cache['status'] == 'VERIFIED_TRAIN_AUDIO_AND_EC'
            and cache['sources'] == 570 and cache['samples'] == 3990
            and cache['manifest_sha256'] == oracle['train_manifest']['sha256'],
            'Complete train-only cache identity required')
    require(oracle['train_cache'] == original['cache']
            and oracle['runtime_bootstrap'] == original['bootstrap'],
            'Worker must use the exact original cache and runtime proof')
    require(bootstrap['status'] == 'PASS_SYNTHETIC_PAIRED_F0_CONTRACTS'
            and bootstrap['tests'] == 39
            and bootstrap['source_hashes'] == result['source_hashes'] == oracle['source_hashes'],
            'Original certified worker sources differ')
    require(bootstrap['target_account'] == spec['account'], 'Cache runtime owner differs')
    feasibility = pinned_json(oracle['execution_feasibility'])
    require(feasibility['account'] == spec['account'], 'Training account differs from bound budget')
    for key in ('vae_config', 'vae_weights'):
        pin = spec['model_files'][key]
        require(pin['sha256'] == oracle[key]['sha256'], 'Frozen model identity changed')
        path = unique_pin(input_root, pin['name'], pin)
        oracle[key] = dict(path=str(path), sha256=sha256_file(path))
    return oracle


def main(spec, session_started):
    from sonic_panel.fgd_contracts import sha256_file
    from train_ec_owner_v22 import check_runtime, unique_pin
    from stage_original_metadata_v22 import restore
    require(not Path('STOP').exists(), 'Root STOP')
    for path, digest in spec['entry_source_hashes'].items():
        require(sha256_file(path) == digest, 'F0 entry source changed')
    runtime = json.loads(Path('offline-bootstrap/result.json').read_text())
    check_runtime(runtime, spec['account'])
    out = Path('paired-f0-launch')
    out.mkdir(exist_ok=False)

    def write(name, value):
        with (out / name).open('x') as stream:
            json.dump(value, stream, indent=2, allow_nan=False)
            stream.write('\n')

    try:
        suite = unittest.defaultTestLoader.loadTestsFromName('test_paired_f0_entry_v22')
        log = io.StringIO()
        checked = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
        (out / 'tests.log').write_text(log.getvalue())
        require(checked.wasSuccessful() and checked.testsRun == 8, 'F0 entry contracts failed')
        ap, lp = spec['gate_archive'], spec['gate_members']
        staging = restore(unique_pin('/kaggle/input', ap['name'], ap), ap,
                          unique_pin('/kaggle/input', lp['name'], lp), lp, Path.cwd())
        oracle = prepare_oracle_spec(spec, '/kaggle/input')
        require(runtime['runtime'] == json.loads(Path(oracle['runtime_bootstrap']['path']).read_text())['runtime'],
                'Current pinned runtime differs from original cache certification')
        write('intent.json', dict(status='BOUND_ORIGINAL_FULL_CACHE_AND_FROZEN_MODEL',
            original_full_cache=spec['original_full_cache'], oracle=oracle,
            tests=checked.testsRun, runtime=runtime, staging=staging,
            elapsed_seconds=time.monotonic() - session_started))
        from paired_oracle_worker_v22 import main as train
        train(oracle, session_started)
        result = Path(oracle['arm'].lower() + '-f0/result.json')
        write('result.json', dict(status='PAIRED_WORKER_RETURNED', arm=oracle['arm'],
            worker_result=dict(path=str(result), sha256=sha256_file(result)),
            session_wall_seconds=time.monotonic() - session_started))
    except BaseException as exc:
        write('failure.json', dict(status='PRESERVE_ORIGINAL_F0_LAUNCH_EVIDENCE',
            error_type=type(exc).__name__, elapsed_seconds=time.monotonic() - session_started))
        raise
