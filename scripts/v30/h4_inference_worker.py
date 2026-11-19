"""Three new final chunks per TRAIN source; reuse the frozen first chunk and baseline."""
import json
import multiprocessing as mp
import os
from pathlib import Path
import time
from k0_regeneration_worker import sha, save


def worker(rank, spec, stage_root, baseline_root, runtime, rows, oldrows):
    os.environ['CUDA_VISIBLE_DEVICES'] = str(rank)
    import numpy as np
    import soundfile as sf
    import torch
    from core import Engine, Config, fit_length, stitch_chunks, tensor_stats
    from dataclasses import asdict
    from runlog import append_run
    torch.set_num_threads(2)
    out = Path('h4-inference')
    engine = Engine(Path(runtime)/'runtime', 'configs/tangoflux_config.yaml',
                    str(out/'RUN_REGISTRY.csv'), spec)
    engine.load(); records = []; calls = 0
    config = Config.preset('CUSTOM', skip_redundant=False, save_chunks=False)
    config.validate()
    for item in rows[rank::2]:
        sid = item['source_id']; old = oldrows[sid]
        folder = out/'audio'/item['id']; folder.mkdir(parents=True)
        x, sr = sf.read(Path(stage_root)/item['X_file'], dtype='float32', always_2d=True)
        assert sr == 44100 and x.shape == (1323000, 2) and np.isfinite(x).all()
        first_path = Path(baseline_root)/'audio'/item['id']/'S_off-chunks/chunk_0.wav'
        first_pin = next(p for p in old['files'] if p['path'] == str(first_path.relative_to(baseline_root)))
        assert sha(first_path) == first_pin['sha256']
        first, sr = sf.read(first_path, dtype='float32', always_2d=True)
        assert sr == 44100 and first.shape == (1320960, 2) and np.isfinite(first).all()
        audio = torch.from_numpy(x.T.copy()); first_wave = torch.from_numpy(first.T.copy())[None]
        arms = {}; order = ['Z0', 'R1', 'R0']; offset = spec['source_ids'].index(sid) % 3
        order = order[offset:] + order[:offset]
        with torch.inference_mode():
            torch.manual_seed(0); torch.cuda.manual_seed_all(0)
            carry = engine.vae32.encode(first_wave[..., -441000:].to('cuda')).latent_dist.mode().float().transpose(1, 2)
            for arm in order:
                began = time.perf_counter(); torch.manual_seed(0); torch.cuda.manual_seed_all(0)
                tail = audio[:, 882000:]; assert tail.shape[-1] == 441000
                if arm.startswith('R'):
                    n = tail.shape[-1]; positions = torch.arange(n, 1323000)
                    remainder = positions % (2*(n-1))
                    indices = torch.where(remainder < n, remainder, 2*(n-1)-remainder)
                    padded = torch.cat((tail, tail[:, indices]), dim=-1)
                else:
                    padded = fit_length(tail, 1323000)
                latent = engine.vae32.encode(torch.stack((audio, padded)).to('cuda')).latent_dist.mode().float()
                assert latent.shape[0] == 2
                pred = engine.model.inference_flow(latent[1][None].transpose(1, 2), item['prompt'],
                    audiocond_latents=carry if arm.endswith('1') else None,
                    num_inference_steps=10, timesteps=None, guidance_scale=1., duration=30,
                    seed=0, disable_progress=True, num_samples_per_prompt=1,
                    callback_on_step_end=None, solver='Euler')
                calls += 1
                final_chunk = engine.vae32.decode(pred.transpose(2, 1)).sample.float().cpu()
                assert final_chunk.shape == (1, 2, 1320960) and torch.isfinite(final_chunk).all()
                trace = tensor_stats(final_chunk); final_chunk = final_chunk.clamp(-1, 1)
                raw = stitch_chunks([first_wave, final_chunk], [0, 882000], 1323000, 'official')
                wave = fit_length(raw, 1323000)
                torch.cuda.synchronize(); compute_s = time.perf_counter()-began
                path = folder/(arm+'.wav'); cp = folder/(arm+'-final-chunk.wav')
                sf.write(path, wave[0].T.numpy(), sr, subtype='FLOAT')
                sf.write(cp, final_chunk[0].T.numpy(), sr, subtype='FLOAT')
                record = dict(config=asdict(config), starts=[0,882000], model_calls=1,
                    new_first_chunk_calls=0, final_chunk_preclamp=trace,
                    input_frames=1323000, output_frames=1323000, common_frames=1320960,
                    padding='periodic_reflect' if arm.startswith('R') else 'zero',
                    carry_enabled=arm.endswith('1'), reused_first_chunk_sha256=sha(first_path),
                    compute_s=compute_s, pipeline_s_including_export=time.perf_counter()-began,
                    timing_scope='New final chunk only; reused first chunk and common carry setup excluded')
                record['run_id'] = append_run(out/'RUN_REGISTRY.csv',spec,config,item,
                    record['pipeline_s_including_export'],dict(study='H4',arm=arm,
                    new_final_chunk_calls=1,new_first_chunk_calls=0,reused_first_chunk_sha256=sha(first_path)))
                arms[arm] = dict(file=str(path.relative_to(out)), sha256=sha(path), frames=1323000,
                    final_chunk_file=str(cp.relative_to(out)), final_chunk_sha256=sha(cp), record=record)
        row = dict(source_id=sid, item_id=item['id'], arms=arms, order=order,
            baseline=old['arms']['S_off'], reused_first_chunk=first_pin, new_model_calls=3)
        save(out/'records'/(sid+'.json'), row); records.append(row)
        print('H4_SOURCE_COMPLETE', sid, flush=True)
    save(out/f'worker{rank}.json', dict(rows=records, model_calls=calls, model_load_s=engine.load_seconds,
        hardware=dict(gpu=torch.cuda.get_device_name(0), dtype='float32', tf32=torch.backends.cuda.matmul.allow_tf32)))


def main(spec):
    assert Path('/kaggle/input').is_dir()
    for name, digest in spec['source_hashes'].items(): assert sha(name) == digest
    out = Path('h4-inference'); out.mkdir(exist_ok=False); started = time.perf_counter()
    def locate(pattern, digest):
        hits = [p for p in Path('/kaggle/input').rglob(pattern) if sha(p) == digest]
        assert len(hits) == 1
        return hits[0]
    stage_path = locate('fresh-stage/result.json', spec['stage_sha256'])
    old_path = locate('k1plus-inference/result.json', spec['baseline_sha256'])
    runtime = locate('k0-stage/result.json', spec['runtime_sha256'])
    stage = json.loads(stage_path.read_text()); old = json.loads(old_path.read_text())
    assert stage['cohort_sha256'] == old['cohort_sha256'] == spec['parent_cohort_sha256']
    assert [r['source_id'] for r in stage['rows']] == old['source_ids'] == spec['source_ids']
    assert len(spec['source_ids']) == len(set(spec['source_ids'])) == 16
    oldrows = {r['source_id']:r for r in old['rows']}
    for row in stage['rows']:
        assert row['official_split'] == 'train' and row['id'] == oldrows[row['source_id']]['item_id']
        for version in ['C','X']: assert sha(stage_path.parent/row[version+'_file']) == row[version+'_sha256']
        for pin in oldrows[row['source_id']]['files']: assert sha(old_path.parent/pin['path']) == pin['sha256']
    for pin in json.loads(runtime.read_text())['assets']: assert sha(runtime.parent/pin['path']) == pin['sha256']
    ctx = mp.get_context('spawn')
    processes = [ctx.Process(target=worker, args=(rank,spec,str(stage_path.parent),str(old_path.parent),
        str(runtime.parent),stage['rows'],oldrows)) for rank in range(2)]
    for process in processes: process.start()
    for process in processes: process.join()
    if any(p.exitcode != 0 for p in processes):
        save(out/'partial.json',dict(status='INCOMPLETE_H4_INFERENCE',exitcodes=[p.exitcode for p in processes],
            completed_source_records=[p.name for p in (out/'records').glob('*.json')]))
        raise RuntimeError('H4 child failed; preserve all partial source records')
    workers = [json.loads((out/f'worker{i}.json').read_text()) for i in range(2)]
    rows = {r['source_id']:r for w in workers for r in w['rows']}
    assert set(rows) == set(spec['source_ids']) and sum(w['model_calls'] for w in workers) == 48
    save(out/'result.json',dict(status='COMPLETE_H4_INFERENCE',study='H4',model='sonicmaster',
        source_ids=spec['source_ids'],rows=[rows[s] for s in spec['source_ids']],n_sources=16,
        source_hashes=spec['source_hashes'],cohort_sha256=spec['cohort_sha256'],prereg_sha256=spec['prereg_sha256'],
        source_pin_sha256=spec['source_pin_sha256'],stage_sha256=spec['stage_sha256'],
        baseline_sha256=spec['baseline_sha256'],runtime_sha256=spec['runtime_sha256'],
        model_calls=48,baseline_model_calls=0,new_first_chunk_calls=0,
        official_split='train',test_accessed=False,metric_calls=0,bootstrap_calls=0,training_steps=0,
        hardware=[w['hardware'] for w in workers],model_load_s=[w['model_load_s'] for w in workers],
        wall_s=time.perf_counter()-started))


if __name__ == '__main__': raise RuntimeError('Use a committed Kaggle package')
