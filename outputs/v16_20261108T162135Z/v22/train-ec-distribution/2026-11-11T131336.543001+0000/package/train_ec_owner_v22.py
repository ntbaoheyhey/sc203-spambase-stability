"""Encode each original train source once with the pinned frozen CPU Oobleck."""
import copy
import io
import json
from pathlib import Path
import time
import unittest


def unique_pin(root, name, pin):
    from sonic_panel.fgd_contracts import sha256_file
    candidates = [p for p in Path(root).rglob(name)
        if p.is_file() and not p.is_symlink()
        and ('bytes' not in pin or p.stat().st_size == pin['bytes'])
        and sha256_file(p) == pin['sha256']]
    if len(candidates) != 1:
        raise ValueError('Missing or ambiguous original mounted bytes: '+name)
    return candidates[0]


def check_runtime(runtime, account):
    if (runtime['status'] != 'PASS_OFFLINE_PINNED_BOOTSTRAP'
        or runtime['target_account'] != account
        or runtime['runtime']['device_for_metrics'] != 'cpu'):
        raise ValueError('Account-specific pinned runtime required')


def main(spec):
    started = time.monotonic()
    from sonic_panel.fgd_contracts import pinned_json, sha256_file
    from sonic_panel.fgd_clean_cache import build_clean_cache, write_new
    from stage_original_metadata_v22 import restore
    if Path('STOP').exists():
        raise RuntimeError('Root STOP')
    for name, digest in spec['source_hashes'].items():
        if sha256_file(name) != digest:
            raise ValueError('Changed clean-cache execution source')
    runtime = json.loads(Path('offline-bootstrap/result.json').read_text())
    check_runtime(runtime, spec['account'])
    out = Path('train-ec-owner')
    out.mkdir(exist_ok=False)
    timings = []
    try:
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name)
            for name in spec['test_modules'])
        stream = io.StringIO()
        tested = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
        (out/'tests.log').write_text(stream.getvalue())
        if not tested.wasSuccessful() or tested.testsRun != spec['expected_tests']:
            raise ValueError('Pinned clean-cache contracts failed')
        ap, lp = spec['gate_archive'], spec['gate_members']
        archive = unique_pin('/kaggle/input', ap['name'], ap)
        listing = unique_pin('/kaggle/input', lp['name'], lp)
        staged = restore(archive, ap, listing, lp, Path.cwd())
        cache = copy.deepcopy(spec['cache'])
        audio = unique_pin('/kaggle/input', 'train-audio/result.json', cache['audio_result'])
        if json.loads(audio.read_text()) != pinned_json(cache['audio_result']):
            raise ValueError('Mounted original train result differs')
        cache['audio_mount'] = str(audio.parent.parent)
        for key in ('vae_config', 'vae_weights'):
            pin = spec['model_files'][key]
            path = unique_pin('/kaggle/input', pin['name'], pin)
            cache[key] = dict(path=str(path), sha256=pin['sha256'])
        from sonic_panel.fgd_clean_cache import verify_inputs
        # Verify audio/provenance before loading even a frozen model.
        rows = verify_inputs(cache)
        if len(rows) != 7*len(cache['source_ids']):
            raise ValueError('Incomplete train source support')
        write_new(out/'intent.json', dict(status='FROZEN_CPU_EC_OWNER_INTENT', spec=spec,
            resolved_cache=cache, runtime=runtime, metadata_stage=staged,
            training_steps=0, metric_calls=0, audio_downloads=0))
        import numpy as np
        import torch
        from diffusers import AutoencoderOobleck
        from safetensors.torch import load_file
        torch.set_num_threads(2)
        torch.manual_seed(0)
        vae = AutoencoderOobleck.from_config(pinned_json(cache['vae_config'])).eval()
        vae.load_state_dict(load_file(cache['vae_weights']['path']), strict=True)
        vae = vae.to('cpu').requires_grad_(False)

        def encode_mode(wave):
            if (Path('STOP').exists() or time.monotonic()-started
                    + spec['per_source_bound_seconds'] > spec['max_worker_seconds']):
                raise RuntimeError('STOP or complete-source CPU headroom exhausted')
            tick = time.monotonic()
            with torch.inference_mode():
                latent = vae.encode(torch.from_numpy(wave)).latent_dist.mode()
            timings.append(time.monotonic()-tick)
            return np.ascontiguousarray(latent.numpy(), dtype=np.float32)

        result = build_clean_cache(cache, encode_mode, Path('train-ec'))
        write_new(out/'result.json', dict(status='COMPLETE_FROZEN_TRAIN_EC_PARTITION',
            partition=spec['partition'], sources=result['sources'], samples=result['samples'],
            result=dict(path='train-ec/result.json', sha256=sha256_file('train-ec/result.json')),
            original_audio_result=cache['audio_result'], source_hashes=spec['source_hashes'],
            tests=tested.testsRun, source_seconds=timings, wall_seconds=time.monotonic()-started,
            runtime=runtime['runtime'], model_calls=len(timings), training_steps=0,
            metric_calls=0, audio_downloads=0, gpu_hours=0, full_train_cache=False))
        print(json.dumps(dict(status='COMPLETE_FROZEN_TRAIN_EC_PARTITION', sources=result['sources'])), flush=True)
    except BaseException as exc:
        write_new(out/'failure.json', dict(status='PARKED_PRESERVE_ORIGINAL_EC',
            error_type=type(exc).__name__, completed_encode_calls=len(timings),
            wall_seconds=time.monotonic()-started, metric_calls=0, training_steps=0))
        raise
