"""Audit and profile all original train caches; no encoding or scientific score."""
import io
import json
from pathlib import Path
import time
import unittest


def main(spec, session_started):
    from sonic_panel.fgd_contracts import pinned_json, sha256_file
    from train_ec_owner_v22 import unique_pin, check_runtime
    from stage_original_metadata_v22 import restore
    from f0_cache_io_worker_v22 import resolve_partition
    from fgd_train_cache_v22 import assemble_train_cache
    out = Path('full-train-cache-owner')
    out.mkdir(exist_ok=False)

    def write(name, data):
        with (out / name).open('x') as stream:
            json.dump(data, stream, indent=2, allow_nan=False)
            stream.write('\n')

    def headroom():
        if Path('STOP').exists() or time.monotonic() - session_started > spec['worker_deadline_seconds']:
            raise RuntimeError('STOP or full-cache CPU verification deadline')

    try:
        headroom()
        for path, digest in spec['source_hashes'].items():
            if sha256_file(path) != digest:
                raise ValueError('Full-cache verification source changed')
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
            raise ValueError('Pinned full-support and loader contracts failed')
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
        tick = time.monotonic()
        archive, members = spec['gate_archive'], spec['gate_members']
        staged = restore(unique_pin('/kaggle/input', archive['name'], archive), archive,
                         unique_pin('/kaggle/input', members['name'], members), members, Path.cwd())
        stage_seconds = time.monotonic() - tick
        write('intent.json', dict(spec=spec, staged=staged, runtime=runtime['runtime'],
            model_calls=0, scientific_training_steps=0, metric_calls=0, gpu_hours=0))
        timings = []

        def timed_resolve(partition, input_root):
            headroom()
            tick = time.monotonic()
            result = resolve_partition(partition, input_root)
            row = dict(owner_refs=partition['owner_refs'], seconds=time.monotonic() - tick,
                sources=len({item['source_id'] for item in result.values()}), samples=len(result))
            timings.append(row)
            with (out / 'partition-timings.jsonl').open('a') as stream:
                stream.write(json.dumps(row, allow_nan=False) + '\n')
            print(json.dumps(dict(event='partition_verified', **row)), flush=True)
            return result

        tick = time.monotonic()
        cache = assemble_train_cache(spec['cache'], '/kaggle/input', timed_resolve)
        verification_seconds = time.monotonic() - tick
        write('cache.json', cache)
        from sonic_panel.paired_decoder_training import window_schedule
        from sonic_panel.fgd_training_io import load_training_window
        import hashlib
        import numpy as np
        manifest = pinned_json(spec['cache']['manifest'])
        rows = {row['id']: row for row in cache['rows']}
        loads = []
        for step in range(1, spec['profile_steps'] + 1):
            headroom()
            tick = time.monotonic()
            schedule = window_schedule(manifest['rows'], spec['seed'], step,
                spec['batch_size'], 645, spec['latent_window'])
            loaded = [load_training_window(rows[w['sample_id']], w['offset'], spec['latent_window'])
                for w in schedule]
            batch = [np.stack([item[index] for item in loaded]) for index in range(3)]
            loads.append(dict(step=step, seconds=time.monotonic() - tick, windows=schedule,
                window_sha256=[hashlib.sha256(array.tobytes()).hexdigest() for array in batch]))
        write('result.json', dict(status='PASS_COMPLETE_ORIGINAL_TRAIN_CACHE_CPU_AUDIT',
            cache=dict(path=str(out / 'cache.json'), sha256=sha256_file(out / 'cache.json')),
            sources=cache['sources'], samples=cache['samples'], partitions=len(timings),
            source_hashes=spec['source_hashes'], runtime=runtime['runtime'], tests=tested.testsRun,
            partition_timings=timings, verification_seconds=verification_seconds,
            metadata_stage_seconds=stage_seconds, load_timings=loads,
            session_wall_seconds=time.monotonic() - session_started,
            complete_original_source_support=True, model_calls=0, metric_calls=0,
            scientific_training_steps=0, audio_downloads=0, gpu_hours=0,
            limitation='CPU I/O only. F0 still requires independent matched GPU budget, real quota and scientific gates.'))
    except BaseException as exc:
        write('failure.json', dict(status='PARKED_PRESERVE_FULL_TRAIN_CACHE',
            error_type=type(exc).__name__, model_calls=0, metric_calls=0,
            scientific_training_steps=0, gpu_hours=0))
        raise
