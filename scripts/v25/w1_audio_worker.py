"""Regenerate the locked descriptive W1 cohort; repeat trials reuse exact audio."""
import json
import multiprocessing as mp
import os
from pathlib import Path
import shutil
import time
from k0_regeneration_worker import sha, save


def worker(rank, spec, runtime, items):
    os.environ['CUDA_VISIBLE_DEVICES'] = str(rank)
    import numpy as np
    import soundfile as sf
    import torch
    from core import Engine, Config, fit_length
    from runlog import append_run
    torch.set_num_threads(2)
    out = Path('w1-audio')
    engine = Engine(Path(runtime)/'runtime', 'configs/tangoflux_config.yaml',
                    str(out/'RUN_REGISTRY.csv'), spec)
    engine.load()
    records = []
    for original in items[rank::2]:
        item = dict(original, id=original['sample_id'], official_split='test')
        folder = out/'audio'/item['id']; folder.mkdir(parents=True)
        waves, exports = {}, {}
        for role in ['C', 'X']:
            source = Path(item[role+'_resolved'])
            assert sha(source) == item['clean_sha256' if role == 'C' else 'input_sha256']
            wave, sr = sf.read(source, dtype='float32', always_2d=True)
            assert sr == 44100 and wave.shape == (1323000, 2) and np.isfinite(wave).all()
            waves[role] = torch.from_numpy(wave.T.copy())
            target = folder/(role+'.wav'); shutil.copyfile(source, target)
            exports[role] = dict(file=str(target.relative_to(out)), sha256=sha(target),
                                 bytes=target.stat().st_size, valid_frames=1323000)
        item['outputs_ref'] = spec['kernel_ref']+'/w1-audio/audio/'+item['id']
        y, inference = engine.infer(waves['X'], item, Config.preset('EXACT'))
        target = folder/'S.wav'; sf.write(target, y[0].T.numpy(), 44100, subtype='FLOAT')
        exports['S'] = dict(file=str(target.relative_to(out)), sha256=sha(target),
                            bytes=target.stat().st_size, valid_frames=1320960)
        for role, parent in [('V', 'X'), ('Cv', 'C')]:
            started = time.perf_counter()
            torch.manual_seed(0); torch.cuda.manual_seed_all(0)
            with torch.inference_mode():
                latent = engine.vae32.encode(waves[parent][None].cuda()).latent_dist.mode()
                decoded = engine.vae32.decode(latent).sample.float().cpu().clamp(-1, 1)
            assert decoded.shape == (1, 2, 1320960) and torch.isfinite(decoded).all()
            target = folder/(role+'.wav')
            sf.write(target, fit_length(decoded, 1323000)[0].T.numpy(), 44100, subtype='FLOAT')
            torch.cuda.synchronize()
            exports[role] = dict(file=str(target.relative_to(out)), sha256=sha(target),
                                 bytes=target.stat().st_size, valid_frames=1320960)
            append_run(out/'RUN_REGISTRY.csv', spec, Config.preset('EXACT'), item,
                       time.perf_counter()-started, dict(operation='VAE_ONLY_FP32', arm=role,
                       parent=parent, latent_mode='mode', output_sha256=sha(target), valid_frames=1320960))
        row = dict(item_id=item['id'], source_id=item['source_id'], cell=item['cell'],
                   arms=exports, inference=inference, old_S_off='UNAVAILABLE_K0_FOUND_S_ON')
        records.append(row)
        with (out/f'worker{rank}.jsonl').open('a') as stream:
            stream.write(json.dumps(row, allow_nan=False)+'\n')
        print('W1_AUDIO', rank, item['id'], len(records), flush=True)
    save(out/f'worker{rank}.json', dict(rows=records, load_s=engine.load_seconds))


def main(spec):
    assert Path('/kaggle/input').exists()
    start = time.perf_counter(); out = Path('w1-audio'); out.mkdir()
    roots = [p for p in Path('/kaggle/input').rglob('k0-stage/result.json')
             if sha(p) == spec['runtime_sha256']]
    assert len(roots) == 1
    runtime = roots[0].parent
    for pin in json.loads(roots[0].read_text())['assets']:
        assert sha(runtime/pin['path']) == pin['sha256']
    names = {Path(r[k]).name for r in spec['items'] for k in ['clean_file', 'input_file']}
    index = {}
    for p in Path('/kaggle/input').rglob('*.wav'):
        if p.name in names: index.setdefault(p.name, []).append(p)
    items = []
    for original in spec['items']:
        item = dict(original)
        for role, prefix in [('C', 'clean'), ('X', 'input')]:
            candidates = [p for p in index.get(Path(item[prefix+'_file']).name, [])
                          if sha(p) == item[prefix+'_sha256']]
            assert candidates, 'Missing locked input: '+item['sample_id']+' '+role
            item[role+'_resolved'] = str(candidates[0])
        items.append(item)
    assert len(items) == len({r['source_id'] for r in items}) == spec['n_items']
    ctx = mp.get_context('spawn')
    workers = [ctx.Process(target=worker, args=(rank, spec, str(runtime), items)) for rank in range(2)]
    for process in workers: process.start()
    for process in workers: process.join()
    assert all(p.exitcode == 0 for p in workers), 'Keep partial outputs; inspect worker failure'
    rows = [r for rank in range(2) for r in json.loads((out/f'worker{rank}.json').read_text())['rows']]
    assert len(rows) == spec['n_items'] and all(set(r['arms']) == {'C','X','V','Cv','S'} for r in rows)
    elapsed = time.perf_counter()-start
    save(out/'result.json', dict(status='COMPLETE_W1_EXACT_AUDIO', n_items=len(rows), rows=rows,
        sample_sha256=spec['sample_sha256'], repeats_sha256=spec['repeats_sha256'],
        repeats='16 hidden repeat trials reuse the same verified waveforms; no extra inference',
        wall_s=elapsed, gpu_h=2*elapsed/3600, engine='EXACT', vae_precision='FP32',
        registry_sha256=sha(out/'RUN_REGISTRY.csv'), labels_received=False, training_steps=0))
