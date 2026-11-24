"""Kaggle-only T0 waveform parity and two-GPU throughput acceptance."""
from pathlib import Path
import argparse
from dataclasses import replace
import hashlib
import json
import multiprocessing as mp
import os
import time
import traceback


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(8*1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def save(path, data):
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2, allow_nan=False)+'\n')


def materialize(spec):
    # Mounted inputs only; no network/model fallback.
    files = [p for p in Path('/kaggle/input').rglob('*') if p.is_file()]
    sizes = {}
    for p in files:
        sizes.setdefault(p.stat().st_size, []).append(p)
    runtime = Path('/kaggle/temp/v25-runtime')
    for pin in spec['assets']['files']:
        if pin['path'].endswith('.md'):
            continue
        matches = [p for p in sizes.get(pin['bytes'], []) if sha(p) == pin['sha256']]
        assert matches, 'Missing pinned model asset: '+pin['role']+'/'+pin['path']
        dst = runtime/pin['role']/pin['path']; dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists():
            dst.symlink_to(matches[0])
    rows = {r['id']: dict(r) for r in spec['items']}
    summaries = [p for p in files if p.name == 'result.json' and p.parent.name == 'fgd-audio']
    seen = set()
    for p in summaries:
        if sha(p) not in spec['input_results']:
            continue
        data = json.loads(p.read_text())
        assert data['status'] == 'COMPLETE_VERIFIED_TRAIN_AUDIO'
        for row in data['rows']:
            if row['id'] not in rows:
                continue
            item = rows[row['id']]
            assert item['official_split'] == row['official_split'] == 'train'
            assert item['source_id'] == row['source_id']
            assert item['metadata_row_sha256'] == row['metadata_row_sha256']
            assert row['revision'] == spec['dataset_revision']
            for role in ['X', 'C']:
                audio = p.parent/row['id']/(role+'-pcm16.wav')
                expected = row['hashes'][role]['pcm16_wav_sha256']
                assert sha(audio) == expected, 'Audio bytes mismatch'
                item[role+'_path'] = str(audio)
                item[role+'_sha256'] = expected
            seen.add(row['id'])
    assert seen == set(rows), 'Missing train items: '+str(sorted(set(rows)-seen))
    return str(runtime), [rows[r['id']] for r in spec['items']]


def worker(rank, spec, runtime, items, barrier):
    os.environ['CUDA_VISIBLE_DEVICES'] = str(rank)
    import numpy as np
    import soundfile as sf
    import torch
    from core import Engine, Config
    import reference
    from runlog import append_run
    out = Path('t0'); log = out/f'gpu{rank}.jsonl'
    try:
        assert torch.cuda.device_count() == 1 and 'T4' in torch.cuda.get_device_name(0)
        torch.set_num_threads(2)
        context = {k: spec[k] for k in ['job', 'account', 'code_commit']}
        engine = Engine(runtime, 'configs/tangoflux_config.yaml', str(out/'RUN_REGISTRY.csv'), context)
        engine.load()
        def load(item):
            start = time.perf_counter()
            wave, sr = sf.read(item['X_path'], dtype='float32', always_2d=True)
            assert sr == 44100 and wave.shape == (1323000, 2)
            return torch.from_numpy(wave.T.copy()), time.perf_counter()-start
        def emit(data):
            with log.open('a') as stream:
                stream.write(json.dumps(data, allow_nan=False)+'\n')
        emit(dict(type='load', gpu=rank, load_s=engine.load_seconds,
            torch=torch.__version__, device=torch.cuda.get_device_name(0)))
        for mode in ['EXACT', 'OFFICIAL']:
            for item in items[:16][rank::2]:
                x, read_s = load(item)
                config = Config.preset(mode, save_chunks=True)
                folder = out/'audio'/item['id']/mode
                y, record = engine.infer(x, item, config, folder/'chunks')
                start = time.perf_counter()
                control = reference.single(x, item, engine.model, engine.vae32) if mode == 'EXACT' else reference.official(x, item, engine.model, engine.vae32)
                torch.cuda.synchronize()
                elapsed = time.perf_counter()-start
                append_run(out/'RUN_REGISTRY.csv', context, replace(config, mode='REFERENCE_'+mode),
                    item, elapsed, dict(reference='val64' if mode == 'EXACT' else 'infer_single'))
                common = min(control.shape[-1], record['common_frames'])
                a = y[..., :common].numpy().astype('float64').ravel()
                b = control[..., :common].numpy().astype('float64').ravel()
                error = float(np.max(np.abs(a-b)))
                corr = float(np.corrcoef(a, b)[0, 1])
                emit(dict(type='parity', gpu=rank, item=item['id'], source_id=item['source_id'],
                    mode=mode, max_abs=error, correlation=corr, common_frames=common,
                    reference_frames=control.shape[-1], pass_parity=error <= 1e-4 and corr >= .99999,
                    io_read_s=read_s, record=record))
                print(json.dumps(dict(gpu=rank, phase='parity', mode=mode, item=item['id'], max_abs=error, correlation=corr)), flush=True)
        # Barrier guarantees the same 200-item phase interval on both GPU workers.
        for mode in ['EXACT', 'APPROX']:
            warm = items[rank]
            x, _ = load(warm)
            _, record = engine.infer(x, dict(warm, id=warm['id']+'::warmup'), Config.preset(mode))
            emit(dict(type='warmup', gpu=rank, mode=mode, record=record))
            barrier.wait(timeout=2400)
            start = time.perf_counter()
            for index in range(rank, len(items), 2):
                item = items[index]
                x, read_s = load(item)
                target = out/'audio'/item['id']/(mode+'.wav')
                record_item = dict(item, outputs_ref=str(target) if index < 64 else 'discarded_after_timing')
                y, record = engine.infer(x, record_item, Config.preset(mode))
                write_s = 0.
                if index < 64:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    io_start = time.perf_counter()
                    sf.write(target, y[0].T.numpy(), 44100, subtype='FLOAT')
                    write_s = time.perf_counter()-io_start
                emit(dict(type='sample', gpu=rank, mode=mode, index=index,
                    item=item['id'], source_id=item['source_id'], io_read_s=read_s,
                    io_write_s=write_s, record=record))
                if index % 20 == rank:
                    print(json.dumps(dict(gpu=rank, phase=mode, index=index)), flush=True)
            elapsed = time.perf_counter()-start
            emit(dict(type='phase_end', gpu=rank, mode=mode, wall_s=elapsed, n_items=len(items[rank::2])))
            barrier.wait(timeout=2400)
        save(out/f'worker{rank}.json', dict(status='COMPLETE', gpu=rank, load_s=engine.load_seconds))
    except BaseException as error:
        save(out/f'worker{rank}.json', dict(status='ERROR', gpu=rank,
            error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc()))
        barrier.abort()
        raise


def main(spec):
    started = time.perf_counter()
    assert Path('/kaggle/input').exists(), 'Compute is Kaggle-only'
    out = Path('t0'); out.mkdir(exist_ok=False)
    runtime, items = materialize(spec)
    save(out/'items.json', items)
    ctx = mp.get_context('spawn'); barrier = ctx.Barrier(2)
    processes = [ctx.Process(target=worker, args=(rank, spec, runtime, items, barrier)) for rank in range(2)]
    for process in processes:
        process.start()
    for process in processes:
        process.join()
    logs = []
    for path in sorted(out.glob('gpu*.jsonl')):
        logs.extend(json.loads(line) for line in path.read_text().splitlines())
    parity = [r for r in logs if r['type'] == 'parity']
    phases = [r for r in logs if r['type'] == 'phase_end']
    metrics = {}
    for mode in ['EXACT', 'APPROX']:
        values = [r for r in phases if r['mode'] == mode]
        if len(values) == 2:
            wall = max(r['wall_s'] for r in values)
            metrics[mode] = dict(n_items=sum(r['n_items'] for r in values),
                wall_s=wall, s_per_item=wall/200, gpu_h=sum(r['wall_s'] for r in values)/3600)
    passed = len(parity) == 32 and all(r['pass_parity'] for r in parity)
    completed = all(p.exitcode == 0 for p in processes)
    hashes = [{'path':str(p), 'bytes':p.stat().st_size, 'sha256':sha(p)} for p in sorted(out.rglob('*')) if p.is_file()]
    save(out/'result.json', dict(status='COMPLETE_PARITY_THROUGHPUT' if completed else 'ERROR',
        parity_pass=passed, parity=parity, throughput=metrics,
        n_sources=len({r['source_id'] for r in items[:64]}), precision_audio_pairs=64 if completed else None,
        precision_metrics_status='PENDING_PINNED_SCORER', wall_s=time.perf_counter()-started,
        job=spec['job'], account=spec['account'], code_commit=spec['code_commit'],
        official_split='train', training_steps=0, outputs=hashes))
    if not completed:
        raise RuntimeError('One or more T0 workers failed; inspect worker JSON and logs')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('spec')
    args = parser.parse_args(); main(json.loads(Path(args.spec).read_text()))
