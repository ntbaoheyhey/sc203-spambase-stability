"""Render original staged SonicMaster VAL rows in a single frozen role on cuda:0."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time


def main(spec, out):
    root = Path.cwd().parent / 'input'
    if root.parent.name != 'kaggle' or not root.is_dir():
        raise RuntimeError('PR5 requires Kaggle')
    for name, source in spec.pop('files').items():
        path = Path(name)
        if path.is_absolute() or '..' in path.parts:
            raise ValueError('Invalid packaged path')
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source)
    sys.path.insert(0, str(Path.cwd()))
    from ext_shared_v35 import digest, json_file, load_pr5, reload_export, render_x
    from src.lanes.c3.latent.worker import prepare_assets
    import numpy as np
    import soundfile as sf

    out.mkdir(exist_ok=True)
    schedule = spec['items']
    stage_ref = spec['stage']
    role = spec['role']
    if (role, out.name) not in {('separator_selection','selector_pr5'),('held_out_for_design','val_eval_pr5')}:
        raise ValueError('Wrong destination for the registered PR5 role')
    stage_directory = 'selector_stage' if role == 'separator_selection' else 'val_eval_stage'
    mounted, = [p for p in root.rglob(stage_directory + '/manifest.json') if stage_ref.split('/')[1] in p.parts]
    if digest(mounted) != spec['stage_sha256']:
        raise ValueError('Selector stage manifest differs')
    stage = json.loads(mounted.read_text())
    if stage['role'] != role or stage['roster_sha256'] != spec['stage_roster_sha256'] or stage['ref'] != stage_ref:
        raise ValueError('Unexpected stage role, roster or producing ref')
    staged = {r['row_id']: r for r in stage['rows']}
    rows = {r['row_id']: dict(row_id=r['row_id'], source_id=r['source_id'], prompt=r['prompt'], types=r['types'],
                              status='PENDING', reason='NOT_RENDERED', x=None, s=None, latent=None)
            for r in schedule}
    for item in schedule:
        key = item['row_id']
        if staged[key]['source_id'] != item['source_id']:
            raise ValueError('Staged source differs')
        if staged[key]['status'] != 'READY':
            rows[key].update(status=staged[key]['status'], reason=staged[key]['reason'])
    references = None
    if role == 'held_out_for_design':
        from sonic_val_codec_v35 import CleanReferences
        references = CleanReferences(spec,out,mounted,staged,root)
    # Prior manifests have been hashed by the submitter; retain original producing refs and timings.
    for prior in spec['previous']:
        src, = [p for p in root.rglob(out.name + '/manifest.json') if prior['ref'].split('/')[1] in p.parts]
        if digest(src) != prior['sha256']:
            raise ValueError('Selector PR5 checkpoint digest differs')
        old = json.loads(src.read_text())
        if old['role'] != role or old['recipe'] != spec['recipe'] or old['roster_sha256'] != spec['roster_sha256'] or old['ref'] != prior['ref']:
            raise ValueError('Selector PR5 checkpoint uses a different recipe')
        for row in old['rows']:
            key = row['row_id']
            if key not in rows or row['status'] != 'READY':
                continue
            if rows[key]['status'] == 'READY' and rows[key] != row:
                raise ValueError('Conflicting selector PR5 results')
            if row['source_id'] != staged[key]['source_id'] or row['x']['sha256'] != staged[key]['x']['sha256']:
                raise ValueError('Resumed PR5 used a different X')
            rows[key] = row

    clock = time.perf_counter_ns
    allocated = json.loads(subprocess.check_output([sys.executable, '-c',
                'import json,torch; print(json.dumps([torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]))'], text=True))
    if not allocated:
        raise RuntimeError('No allocated GPU')
    hardware = dict(allocated_devices=allocated, active_device='cuda:0', batch_rows=1, native_seconds_per_row=30,
                    precision='FP32', tf32=True, amp=False, warm_up_rows=0, image=spec['image'],
                    timing_protocol='C4-v35-015',
                    matches_registered_hardware=len(allocated) == 2 and all('T4' in dev for dev in allocated))
    retained = sum(row['status'] == 'READY' for row in rows.values())
    started = clock()
    load_s = None
    setup_s = None
    deadline = started + spec['worker_seconds'] * 10**9

    def save(ended=None):
        stop = clock() if ended is None else ended
        ready = [r for r in rows.values() if r['status'] == 'READY']
        new_rows = [r for r in ready if r['timing_ref'] == spec['ref']]
        elapsed = (stop - started) / 1e9
        json_file(out/'manifest.json', dict(
            design_commit=spec['design_commit'], pipeline_sha256=spec['pipeline_sha256'], dataset_revision=spec['revision'],
            role=role, revision=spec['revision'], ref=spec['ref'], version=1,
            recipe=spec['recipe'], roster_sha256=spec['roster_sha256'], stage_ref=stage_ref,
            stage_sha256=spec['stage_sha256'], status='FINAL' if len(ready) == len(rows) else 'PARTIAL',
            scoring_support=[0, 1320960], native_frames=1323000, sample_rate=44100, channels=2,
            n_requested=len(rows), n_ready=len(ready), n_reused=retained, n_new=len(new_rows),
            n_sources_ready=len({r['source_id'] for r in ready}), hardware=hardware, setup_s=setup_s,
            model_load_s=load_s, pr5_worker_wall_s=elapsed,
            timing_boundary='before private PR5 runtime setup through export, readback and per-row checkpoints', new_audio_seconds=30*len(new_rows),
            gpu_hours=len(allocated)*elapsed/3600, rows=list(rows.values())))

    save()
    try:
        checkpoint = prepare_assets(spec)
        import torch
        torch.cuda.synchronize(0)
        load_start = clock()
        setup_s = (load_start - started) / 1e9
        nets = load_pr5(checkpoint)
        torch.cuda.synchronize(0)
        load_s = (clock() - load_start) / 1e9
        hardware.update(active_gpu=torch.cuda.get_device_name(0), torch_version=str(torch.__version__),
                        cuda_version=torch.version.cuda, chunk_starts=[0, 880640], valid_samples=[1320960, 442360])
        for item in schedule:
            key = item['row_id']
            if clock() >= deadline: break
            if rows[key]['status'] == 'READY' or staged[key]['status'] != 'READY': continue
            t0 = clock()
            try:
                origin = staged[key]['x']
                relative = Path(stage_directory) / 'items' / key / 'X.flac'
                if origin['ref'] != stage_ref or origin['version'] != 1 or origin['path'] != relative.as_posix():
                    raise ValueError('Invalid X locator')
                src = mounted.parent.parent / relative
                folder = out / 'items' / key
                folder.mkdir(parents=True, exist_ok=True)
                x_path = folder / 'X.flac'
                shutil.copyfile(src, x_path)
                if digest(x_path) != origin['sha256']:
                    raise ValueError('X checksum differs')
                x, rate = sf.read(x_path, dtype='float32', always_2d=True)
                if rate != 44100 or x.shape != (1323000, 2) or not np.isfinite(x).all():
                    raise ValueError('Invalid X support')
                torch.cuda.synchronize(0)
                t1 = clock()
                restored, predicted, _ = render_x(x, item['prompt'], *nets)
                torch.cuda.synchronize(0)
                t2 = clock()
                reload_export(folder/'S.wav', restored, 'PCM_16', 'WAV')
                latent_path = folder / 'latents.npz'
                np.savez(latent_path, z_hat=predicted)
                with np.load(latent_path, allow_pickle=False) as archive:
                    z = archive['z_hat']
                    if z.shape != (2, 64, 645) or z.dtype != np.float32 or not np.array_equal(z, predicted):
                        raise ValueError('Invalid PR5 latent after export')
                locs = {role: dict(ref=spec['ref'], version=1, path=p.as_posix(), sha256=digest(p))
                        for role, p in [('x', x_path), ('s', folder/'S.wav'), ('latent', latent_path)]}
                t3 = clock()
                rows[key].update(locs, status='READY', reason='', timing_ref=spec['ref'],
                                 input_io_s=(t1-t0)/1e9, pr5_inference_s=(t2-t1)/1e9,
                                 output_io_s=(t3-t2)/1e9, row_wall_s=(t3-t0)/1e9)
            except (OSError, ValueError, RuntimeError) as exc:
                rows[key].update(status='ERROR', reason=f'{type(exc).__name__} {str(exc)[:180]}',
                                 attempt_s=(clock()-t0)/1e9, timing_ref=spec['ref'])
            save()
            print('SELECTOR_PR5', key, rows[key]['status'], flush=True)
        if references is not None:
            try:
                references.render(nets[1], nets[2], deadline)
            except (OSError,RuntimeError,ValueError) as exc:
                for row in references.rows.values():
                    if row['status'] == 'PENDING':
                        row.update(status='ERROR',reason=f'{type(exc).__name__} {str(exc)[:160]}')
                references.save()
    finally:
        save(clock())
