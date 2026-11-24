"""Exact original F0 sampler replay on Kaggle CPU; no model or metric calls."""
import hashlib
import json
from pathlib import Path
import shutil
import time


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_bounds(offset, window, latent_shape, x_shape, c_shape, hop=2048):
    require(type(offset) is int and type(window) is int and offset >= 0 and window > 0,
            'Invalid window index')
    require(hop == 2048 and tuple(latent_shape) == (64, 645), 'Latent/hop mismatch')
    require(tuple(x_shape) == tuple(c_shape) and len(x_shape) == 2 and x_shape[0] == 2,
            'Paired stereo audio mismatch')
    require(x_shape[1] >= latent_shape[1] * hop, 'Audio shorter than aligned latent support')
    require(offset + window <= latent_shape[1], 'Latent slice exceeds bounds')
    start, end = offset * hop, (offset + window) * hop
    require(0 <= start < end <= x_shape[1], 'Audio slice exceeds bounds')
    return start, end


def array_digest(array):
    import numpy as np
    a = np.ascontiguousarray(array)
    header = json.dumps(dict(shape=list(a.shape), dtype=str(a.dtype)), sort_keys=True).encode()
    return hashlib.sha256(header + b'\n' + a.tobytes()).hexdigest()


def main(spec, session_started):
    import io
    import unittest
    import numpy as np
    import soundfile as sf
    import torch
    from sonic_panel.fgd_contracts import pinned_json, sha256_file
    from sonic_panel.fgd_training_io import load_training_window
    from sonic_panel.paired_decoder_training import window_schedule
    from paired_f0_owner_transport_v22 import stage_bound_metadata
    from train_ec_owner_v22 import check_runtime

    require(not torch.cuda.is_available(), 'CPU-only sampler diagnostic required')
    torch.set_num_threads(2)
    out = Path('f0-sampler-replay')
    out.mkdir(exist_ok=False)
    prepared = Path('prepared-f0-v23')
    prepared.mkdir(exist_ok=False)
    active = dict(arm=None, step=None, sample=None)

    def write(root, name, value):
        path = root / name
        with path.open('x') as stream:
            json.dump(value, stream, indent=2, allow_nan=False)
            stream.write('\n')
        return dict(path=str(path), sha256=sha256_file(path), size=path.stat().st_size)

    def headroom():
        require(not Path('STOP').exists(), 'Root STOP')
        require(time.monotonic() - session_started < spec['deadline_seconds'], 'CPU session envelope exhausted')

    try:
        headroom()
        for name, digest in spec['source_hashes'].items():
            require(sha256_file(name) == digest, 'Diagnostic source changed: ' + name)
        runtime = json.loads(Path('offline-bootstrap/result.json').read_text())
        check_runtime(runtime, spec['account'])
        suite = unittest.defaultTestLoader.loadTestsFromName('test_f0_sampler_replay_v23')
        log = io.StringIO()
        tests = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
        (out / 'tests.log').write_text(log.getvalue())
        require(tests.wasSuccessful() and tests.testsRun == spec['expected_tests'], 'Sampler contracts failed')
        originals = spec['originals']
        require(set(originals) == {'FGD', 'DFT'}, 'Both original arms required')
        left, right = (originals[a]['oracle'] for a in ('FGD', 'DFT'))
        require(left['training'] == right['training'], 'Original paired training differs')
        require(left['train_manifest'] == right['train_manifest'] and left['train_cache'] == right['train_cache'],
                'Original paired data differs')
        cfg = left['training']
        require(cfg['seed'] == 20261111 and cfg['max_steps'] == 77 and cfg['batch_size'] == 4
                and cfg['latent_window'] == 64 and cfg['dtype'] == 'float32', 'Original recipe changed')
        staging = stage_bound_metadata(originals['FGD'], '/kaggle/input', Path.cwd())
        manifest, cache = pinned_json(left['train_manifest']), pinned_json(left['train_cache'])
        original_result = pinned_json(originals['FGD']['original_full_cache']['result'])
        require(original_result['status'] == 'PASS_COMPLETE_ORIGINAL_TRAIN_CACHE_CPU_AUDIT'
                and original_result['complete_original_source_support'] is True, 'Complete original cache required')
        require(cache['status'] == 'VERIFIED_TRAIN_AUDIO_AND_EC' and cache['manifest_sha256'] == left['train_manifest']['sha256'],
                'Original train cache identity changed')
        rows = {r['id']: r for r in cache['rows']}
        expected = {r['id']: r for r in manifest['rows']}
        require(len(rows) == len(cache['rows']) == len(expected) == 3990 and set(rows) == set(expected), 'Training support changed')
        require(manifest['role'] == 'fgd-train' and manifest['sources'] == 570
                and all(r['official_split'] == 'train' and r['role'] == 'fgd-train' for r in manifest['rows']),
                'Official train only')
        sigma = pinned_json(left['sigma_receipt'])
        require(sigma['status'] == 'VERIFIED_TRAIN_LATENT_RMS', 'Original sigma required')
        write(out, 'intent.json', dict(originals=spec['original_submission_pins'], training=cfg,
              original_cache=left['train_cache'], original_manifest=left['train_manifest'],
              sigma=left['sigma_receipt'], source_hashes=spec['source_hashes'], staging=staging,
              model_calls=0, metric_calls=0, gpu_hours=0))
        schedule_records, saved, arms = [], {}, {}
        for arm in ('FGD', 'DFT'):
            active['arm'] = arm
            observed = []
            for step in range(1, cfg['max_steps'] + 1):
                active['step'] = step
                headroom()
                scheduled = window_schedule(manifest['rows'], cfg['seed'], step, cfg['batch_size'], 645, cfg['latent_window'])
                batch = []
                for index, window in enumerate(scheduled):
                    active['sample'] = window
                    row = rows[window['sample_id']]
                    require(row['source_id'] == window['source_id'] == expected[row['id']]['source_id'], 'Source mismatch')
                    shard = pinned_json(row['stored_shard_receipt'])
                    require(shard['status'] == 'VERIFIED_LFS_BYTES' and shard['expected_manifest_sha256'] == left['lfs_manifest']['sha256'],
                            'Original LFS provenance changed')
                    latent_receipt = pinned_json(row['clean_latent_receipt'])
                    x_info, c_info = (sf.info(row[k]['path']) for k in ('X', 'C'))
                    require(x_info.samplerate == c_info.samplerate == 44100
                            and x_info.channels in (1, 2) and c_info.channels in (1, 2), 'Native audio header mismatch')
                    full_z = np.load(row['EC']['path'], allow_pickle=False, mmap_mode='r')
                    z_shape = full_z.shape[1:] if full_z.ndim == 3 and full_z.shape[0] == 1 else full_z.shape
                    bounds = check_bounds(window['offset'], cfg['latent_window'], z_shape,
                                          (2, x_info.frames), (2, c_info.frames))
                    # Exactly the archived loader used by both failed GPU attempts.
                    x, c, z = load_training_window(row, window['offset'], cfg['latent_window'])
                    require(x.shape == c.shape == (2, cfg['latent_window'] * 2048)
                            and z.shape == (64, cfg['latent_window']), 'Returned slice length mismatch')
                    require(all(v.dtype == np.float32 and np.isfinite(v).all() for v in (x, c, z)), 'Invalid slice values')
                    identity = dict(step=step, index=index, **window, audio_bounds=list(bounds),
                                    X=array_digest(x), C=array_digest(c), EC=array_digest(z))
                    key = (step, index)
                    if arm == 'FGD':
                        saved[key] = identity
                        folder = prepared / ('step-%03d-item-%d' % (step, index))
                        folder.mkdir(exist_ok=False)
                        files = {}
                        for kind, value in (('X', x), ('C', c), ('EC', z)):
                            path = folder / (kind + '.npy')
                            with path.open('xb') as stream:
                                np.save(stream, value, allow_pickle=False)
                            files[kind] = dict(path=str(path.relative_to(prepared)), sha256=sha256_file(path), size=path.stat().st_size)
                        schedule_records.append(dict(identity=identity, files=files, original_row=row,
                                                     latent_receipt=latent_receipt))
                    else:
                        require(identity == saved[key], 'FGD/DFT actual sampled bytes differ')
                    batch.append(identity)
                    del full_z, x, c, z
                observed.append(dict(step=step, windows=batch))
                write(out, arm.lower() + '-step-%03d.json' % step, observed[-1])
                print(json.dumps(dict(event='sampler_step', arm=arm, step=step, windows=len(batch))), flush=True)
            arms[arm] = dict(steps=len(observed), windows=sum(len(r['windows']) for r in observed),
                             trace_sha256=hashlib.sha256(json.dumps(observed, sort_keys=True).encode()).hexdigest())
        require(arms['FGD'] == arms['DFT'], 'Paired traces differ')
        # Reuse all original EC bytes once, without encoding, for the versioned cache.
        ec_records = []
        by_source = {}
        for row in cache['rows']:
            old = by_source.setdefault(row['source_id'], row['EC'])
            require(old == row['EC'], 'One clean latent per source required')
        require(len(by_source) == 570, 'Incomplete EC support')
        ec_dir = prepared / 'full-EC'
        ec_dir.mkdir(exist_ok=False)
        for source, pin in sorted(by_source.items()):
            headroom()
            require(sha256_file(pin['path']) == pin['sha256'], 'Original full EC changed')
            path = ec_dir / (source + '.npy')
            shutil.copyfile(pin['path'], path)
            require(sha256_file(path) == pin['sha256'], 'Prepared EC copy differs')
            ec_records.append(dict(source_id=source, path=str(path.relative_to(prepared)),
                                   sha256=pin['sha256'], size=path.stat().st_size, original=pin))
        shutil.copyfile(left['sigma_receipt']['path'], prepared / 'sigma.json')
        require(sha256_file(prepared / 'sigma.json') == left['sigma_receipt']['sha256'], 'Sigma copy differs')
        prepared_pin = write(prepared, 'manifest.json', dict(status='PREPARED_EXACT_F0_WINDOWS_AND_ORIGINAL_EC',
            official_split='train', original_manifest=left['train_manifest'], original_cache=left['train_cache'],
            sigma=left['sigma_receipt'], training=cfg, window_records=schedule_records, full_ec=ec_records,
            scope='Exact original F0 schedule; other F1 schedules require separately bound windows, never silently resample this cache.',
            new_encodings=0, metric_calls=0, model_calls=0))
        result = dict(status='PASS_EXACT_ORIGINAL_F0_SAMPLER_REPLAY', tests=tests.testsRun, arms=arms,
            violations=[], hop=2048, seed=cfg['seed'], runtime=runtime['runtime'],
            original_submission_pins=spec['original_submission_pins'], source_hashes=spec['source_hashes'],
            prepared_manifest=prepared_pin, prepared_files_bytes=sum(p.stat().st_size for p in prepared.rglob('*') if p.is_file()),
            session_wall_seconds=time.monotonic() - session_started, model_calls=0, metric_calls=0,
            training_steps=0, gpu_hours=0, scientific_gate_result=None,
            conclusion='No out-of-bounds slice found on exact original schedule. CUDA root cause remains unproven.')
        write(out, 'result.json', result)
        print(json.dumps(dict(status=result['status'], arms=arms)), flush=True)
    except BaseException as exc:
        write(out, 'failure.json', dict(status='PRESERVE_SAMPLER_DIAGNOSTIC_FAILURE', active=active,
              error_type=type(exc).__name__, message=str(exc), elapsed_seconds=time.monotonic()-session_started,
              model_calls=0, metric_calls=0, training_steps=0, gpu_hours=0))
        raise
