"""Measure original cache verification/loading on CPU; no models or metrics."""
import copy
import io
import json
from pathlib import Path
import time
import unittest


def resolve_partition(spec, input_root):
    from sonic_panel.fgd_contracts import pinned_json
    from sonic_panel.fgd_clean_cache import mounted_pin, verify_inputs
    from train_ec_owner_v22 import unique_pin
    from owner_mounted_pin_v22 import owner_result_pin
    cache = copy.deepcopy(spec['cache'])
    audio = owner_result_pin(input_root, spec['owner_refs']['audio'], 'train-audio/result.json', cache['audio_result'])
    cache['audio_mount'] = str(audio.parent.parent)
    for key in ('vae_config', 'vae_weights'):
        asset = spec['model_files'][key]
        path = unique_pin(input_root, asset['name'], asset)
        cache[key] = dict(path=str(path), sha256=asset['sha256'])
    rows = {row['id']: row for row in verify_inputs(cache)}
    ec_file = owner_result_pin(input_root, spec['owner_refs']['ec'], 'train-ec/result.json', spec['ec_result'])
    ec = pinned_json(dict(path=str(ec_file), sha256=spec['ec_result']['sha256']))
    if (ec['status'] != 'VERIFIED_TRAIN_PARTITION_AUDIO_AND_EC'
            or ec['manifest_sha256'] != cache['manifest']['sha256']
            or ec['audio_result']['sha256'] != cache['audio_result']['sha256']
            or len(ec['rows']) != len(rows)
            or {row['id'] for row in ec['rows']} != set(rows)):
        raise ValueError('Original clean-latent support/provenance differs')
    clean_identities = {}
    for item in rows.values():
        clean_identities.setdefault(item['source_id'], set()).add(
            (item['C']['sha256'], item['first_seen_C']['sha256']))
    latent_owners = {}
    for old in ec['rows']:
        row = rows[old['id']]
        for key in ('X', 'C', 'first_seen_X', 'first_seen_C', 'stored_shard_receipt'):
            if row[key]['sha256'] != old[key]['sha256']:
                raise ValueError('EC receipt refers to different original audio')
        for key in ('EC', 'clean_latent_receipt'):
            row[key] = mounted_pin(old[key], '.', ec_file.parent.parent)
        receipt = pinned_json(row['clean_latent_receipt'])
        if (receipt['source_id'] != row['source_id']
                or receipt['EC']['sha256'] != row['EC']['sha256']
                or (receipt['C']['sha256'], receipt['first_seen_C']['sha256'])
                    not in clean_identities[row['source_id']]
                or receipt['vae_weights']['sha256'] != cache['vae_weights']['sha256']
                or receipt['vae_config']['sha256'] != cache['vae_config']['sha256']
                or receipt['shape'] != [1, 64, 645] or receipt['dtype'] != 'float32'):
            raise ValueError('Original clean latent receipt mismatch')
        owner = (row['EC']['sha256'], row['clean_latent_receipt']['sha256'])
        if latent_owners.setdefault(row['source_id'], owner) != owner:
            raise ValueError('Conflicting clean latent owners for one source')
    return rows


def main(spec, session_started):
    from sonic_panel.fgd_contracts import sha256_file, pinned_json
    from train_ec_owner_v22 import unique_pin, check_runtime
    from stage_original_metadata_v22 import restore
    out = Path('f0-cache-io')
    out.mkdir(exist_ok=False)
    def write(name, value):
        with (out / name).open('x') as stream:
            json.dump(value, stream, indent=2, allow_nan=False)
            stream.write('\n')
    try:
        for name, digest in spec['source_hashes'].items():
            if sha256_file(name) != digest:
                raise ValueError('Profile/paired source changed')
        runtime = json.loads(Path('offline-bootstrap/result.json').read_text())
        check_runtime(runtime, spec['account'])
        import torch
        torch.set_num_threads(2)
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name)
            for name in spec['test_modules'])
        log = io.StringIO()
        tested = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
        (out / 'tests.log').write_text(log.getvalue())
        if not tested.wasSuccessful() or tested.testsRun != spec['expected_tests']:
            raise ValueError('Pinned shared I/O/paired contracts failed')
        from paired_oracle_worker_v22 import main as guarded_worker
        for arm in ('FGD', 'DFT'):
            try:
                guarded_worker(dict(arm=arm))
            except RuntimeError as exc:
                if not str(exc).startswith('F0 remains gated:'):
                    raise
            else:
                raise ValueError('Unbound training worker did not refuse')
        write('bootstrap.json', dict(status='PASS_SYNTHETIC_PAIRED_F0_CONTRACTS',
            source_hashes=spec['source_hashes'], tests=tested.testsRun,
            runtime=runtime['runtime'], target_account=spec['account'],
            scientific_metric_calls=0, pretrained_models_loaded=False, new_gpu_hours=0,
            real_audio_used=False, training_gate_opened=False))
        stage_start = time.monotonic()
        ap, lp = spec['gate_archive'], spec['gate_members']
        staged = restore(unique_pin('/kaggle/input', ap['name'], ap), ap,
                         unique_pin('/kaggle/input', lp['name'], lp), lp, Path.cwd())
        stage_seconds = time.monotonic() - stage_start
        verify_start = time.monotonic()
        rows = resolve_partition(spec, '/kaggle/input')
        verification_seconds = time.monotonic() - verify_start
        from sonic_panel.fgd_training_io import load_training_window
        from sonic_panel.paired_decoder_training import window_schedule
        import hashlib
        import numpy as np
        manifest = pinned_json(spec['cache']['manifest'])
        subset = [row for row in manifest['rows'] if row['id'] in rows]
        write('intent.json', dict(spec=spec, metadata_stage=staged,
            sources=len({row['source_id'] for row in rows.values()}),
            samples=len(rows), scientific_training_steps=0, metric_calls=0, gpu_hours=0))
        timings = []
        for step in range(1, spec['profile_steps'] + 1):
            if Path('STOP').exists() or time.monotonic() - session_started > spec['worker_deadline_seconds']:
                raise RuntimeError('STOP or bounded CPU profile deadline')
            tick = time.monotonic()
            schedule = window_schedule(subset, spec['seed'], step, spec['batch_size'], 645, spec['latent_window'])
            loaded = [load_training_window(rows[w['sample_id']], w['offset'], spec['latent_window']) for w in schedule]
            batch = [np.stack([entry[index] for entry in loaded]) for index in range(3)]
            duration = time.monotonic() - tick
            timings.append(dict(step=step, seconds=duration, samples=[w['sample_id'] for w in schedule],
                window_sha256=[hashlib.sha256(array.tobytes()).hexdigest() for array in batch]))
        write('result.json', dict(status='PASS_ORIGINAL_TRAIN_CACHE_CPU_IO_PROFILE',
            source_hashes=spec['source_hashes'], runtime=runtime['runtime'],
            sources=len({row['source_id'] for row in rows.values()}), samples=len(rows),
            batch_size=spec['batch_size'], latent_window=spec['latent_window'],
            profile_steps=spec['profile_steps'], timings=timings,
            metadata_stage_seconds=stage_seconds, partition_verification_seconds=verification_seconds,
            bootstrap_and_setup_seconds=verify_start - session_started,
            full_session_seconds=time.monotonic() - session_started,
            audio_result=spec['cache']['audio_result'], ec_result=spec['ec_result'],
            exact_shared_loader=True, full_train_cache=False,
            limitation='One original partition; full-cache integrity remains mandatory. Bounds must include conservative full-support startup and observed GPU step/checkpoint timing.',
            model_calls=0, metric_calls=0, scientific_training_steps=0, gpu_hours=0))
        print(json.dumps(dict(status='PASS_ORIGINAL_TRAIN_CACHE_CPU_IO_PROFILE',
            steps=len(timings), max_batch_seconds=max(t['seconds'] for t in timings))), flush=True)
    except BaseException as exc:
        write('failure.json', dict(status='PARKED_PRESERVE_IO_PROFILE', error_type=type(exc).__name__,
            model_calls=0, metric_calls=0, scientific_training_steps=0, gpu_hours=0))
        raise
