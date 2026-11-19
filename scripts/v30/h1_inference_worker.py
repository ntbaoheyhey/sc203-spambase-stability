"""PR5 native geometry on the frozen TRAIN64; no repeated K inference."""
import json
import multiprocessing as mp
import os
from pathlib import Path
import time
from k0_regeneration_worker import sha, save


def worker(rank, spec, stage_root, runtime, rows):
    os.environ['CUDA_VISIBLE_DEVICES'] = str(rank)
    import numpy as np
    import soundfile as sf
    import torch
    from core import Engine, Config, tensor_stats
    from fullsong_chunking import make_vae_native_geometry, make_overlapping_chunks, crossfade_and_trim
    from runlog import append_run
    torch.set_num_threads(2)
    out = Path('h1-inference')
    engine = Engine(Path(runtime) / 'runtime', 'configs/tangoflux_config.yaml',
                    str(out / 'RUN_REGISTRY.csv'), spec)
    engine.load(); records = []
    geometry = make_vae_native_geometry(engine.vae32.hop_length, engine.model.audio_seq_len,
                                       engine.vae32.sampling_rate)
    assert (geometry.chunk_size, geometry.overlap, geometry.stride) == (1320960, 440320, 880640)
    config = Config.preset('CUSTOM', skip_redundant=False, save_chunks=True)
    config.validate()
    for item in rows[rank::2]:
        folder = out / 'audio' / item['id']; folder.mkdir(parents=True)
        x, sr = sf.read(Path(stage_root) / item['X_file'], always_2d=True, dtype='float32')
        assert sr == 44100 and x.shape == (1323000, 2) and np.isfinite(x).all()
        audio = torch.from_numpy(x.T.copy()); length = audio.shape[-1]
        starts = list(range(0, length, geometry.stride)); covered = []
        for start in starts:
            covered.append(start)
            if start + geometry.chunk_size >= length:
                break
        # Integer plan identity, not an audio/parity fixture or a new threshold.
        assert starts == covered == [0, 880640]
        timings = {}; trace = []; started = time.perf_counter()
        def stamp(label, begin):
            torch.cuda.synchronize()
            timings[label] = timings.get(label, 0.) + time.perf_counter() - begin
        with torch.inference_mode():
            torch.manual_seed(0); torch.cuda.manual_seed_all(0)
            begin = time.perf_counter()
            chunks = make_overlapping_chunks(audio, geometry)
            dist = engine.vae32.encode(torch.stack(chunks).to('cuda')).latent_dist
            latent = dist.mode().float(); assert latent.shape[-1] == 645
            stamp('vae_encode_s', begin)
            decoded = []; carry = None
            for i, z in enumerate(latent):
                begin = time.perf_counter()
                pred = engine.model.inference_flow(z[None].transpose(1, 2), item['prompt'],
                    audiocond_latents=carry, num_inference_steps=10, timesteps=None,
                    guidance_scale=1., duration=30, seed=0, disable_progress=True,
                    num_samples_per_prompt=1, callback_on_step_end=None, solver='Euler')
                stamp('inference_s', begin); begin = time.perf_counter()
                wave = engine.vae32.decode(pred.transpose(2, 1)).sample.float().cpu()
                assert wave.shape == (1, 2, geometry.chunk_size) and torch.isfinite(wave).all()
                trace.append(dict(stage='decoded_preclamp', chunk=i, input_start=starts[i], **tensor_stats(wave)))
                wave = wave.clamp(-1, 1); decoded.append(wave); stamp('vae_decode_s', begin)
                begin = time.perf_counter()
                chunk_folder = folder / 'P5-chunks'; chunk_folder.mkdir(exist_ok=True)
                sf.write(chunk_folder / f'chunk_{i}.wav', wave[0].T.numpy(), sr, subtype='FLOAT')
                timings['io_s'] = timings.get('io_s', 0.) + time.perf_counter() - begin
                begin = time.perf_counter()
                # Preserve the exact upstream PR5 loop's final, unused carry encode.
                carry_latent = engine.vae32.encode(wave[..., -geometry.overlap:].to('cuda')).latent_dist.mode()
                assert carry_latent.shape[-1] == 215
                carry = carry_latent.float().transpose(1, 2); stamp('carry_encode_s', begin)
            begin = time.perf_counter()
            final = crossfade_and_trim(decoded, geometry, length)
            assert final.shape == (1, 2, length); stamp('stitch_s', begin)
        wall = time.perf_counter() - started; begin = time.perf_counter()
        path = folder / 'P5.wav'; sf.write(path, final[0].T.numpy(), sr, subtype='FLOAT')
        export = time.perf_counter() - begin
        record = dict(config=__import__('dataclasses').asdict(config), geometry=__import__('dataclasses').asdict(geometry),
            input_frames=length, output_frames=length, common_frames=1320960, starts=starts,
            strict_coverage_starts=covered, n_chunks=len(decoded), decoded_frames=[geometry.chunk_size] * len(decoded),
            timings=timings, trace=trace, wall_s=wall, export_s=export,
            pipeline_s_including_export=wall + export, final_unused_carry_preserved=True,
            output_length_rule='PR5 native crossfade and exact full-input trim; no hidden underflow')
        record['run_id'] = append_run(out / 'RUN_REGISTRY.csv', spec, config, item, wall,
            dict(study='H1', arm='P5', alias='P5K1', n_chunks=len(decoded), extra_alias_model_calls=0))
        save(out / 'records' / (item['id'] + '-P5.json'), record)
        arm = dict(file=str(path.relative_to(out)), sha256=sha(path), frames=length, record=record)
        row = dict(source_id=item['source_id'], item_id=item['id'], vocal_class=item['vocal_class'],
            arms=dict(P5=arm, P5K1=dict(arm, alias_of='P5')),
            new_execution_arms=['P5'], reused_old_arms=['S_off', 'S_on'],
            alias_basis='Identical native-clock chunk plan on fixed 1323000-sample inputs')
        save(out / 'records' / (item['id'] + '-exports.json'), row); records.append(row)
        print('H1_PR5_SOURCE_COMPLETE', item['source_id'], flush=True)
    save(out / f'worker{rank}.json', dict(rows=records, model_load_s=engine.load_seconds,
        gpu_name=torch.cuda.get_device_name(0)))


def main(spec):
    assert Path('/kaggle/input').is_dir()
    started = time.perf_counter(); out = Path('h1-inference'); out.mkdir(exist_ok=False)
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    stages = [p for p in Path('/kaggle/input').rglob('fresh-stage/result.json') if sha(p) == spec['stage_sha256']]
    runtimes = [p.parent for p in Path('/kaggle/input').rglob('k0-stage/result.json') if sha(p) == spec['runtime_sha256']]
    assert len(stages) == len(runtimes) == 1
    stage = json.loads(stages[0].read_text())
    assert stage['item'] == 'k1plus' and stage['cohort_sha256'] == spec['cohort_sha256']
    assert [r['source_id'] for r in stage['rows']] == spec['source_ids']
    assert len(spec['source_ids']) == 16
    for row in stage['rows']:
        assert row['official_split'] == 'train'
        for version in ['C', 'X']:
            assert sha(stages[0].parent / row[version + '_file']) == row[version + '_sha256']
    for pin in json.loads((runtimes[0] / 'result.json').read_text())['assets']:
        assert sha(runtimes[0] / pin['path']) == pin['sha256']
    ctx = mp.get_context('spawn')
    processes = [ctx.Process(target=worker, args=(rank, spec, str(stages[0].parent), str(runtimes[0]), stage['rows'])) for rank in range(2)]
    for process in processes: process.start()
    for process in processes: process.join()
    assert all(p.exitcode == 0 for p in processes), 'Retain all partial H1 evidence'
    workers = [json.loads((out / f'worker{i}.json').read_text()) for i in range(2)]
    rows = {r['source_id']: r for w in workers for r in w['rows']}
    assert set(rows) == set(spec['source_ids'])
    save(out / 'result.json', dict(status='COMPLETE_H1_PR5_INFERENCE', source_ids=spec['source_ids'],
        rows=[rows[sid] for sid in spec['source_ids']], n_sources=16, part=spec['part'],
        source_hashes=spec['source_hashes'], cohort_sha256=spec['cohort_sha256'],
        prereg_sha256=spec['prereg_sha256'], pr5_head=spec['pr5_head'],
        stage_sha256=spec['stage_sha256'], runtime_sha256=spec['runtime_sha256'],
        reused_inference=spec['reused_inference'], new_execution_arms=['P5'], aliases={'P5K1': 'P5'},
        official_split='train', test_accessed=False, training_steps=0, baseline_inference_calls=0,
        model_load_s_by_worker=[w['model_load_s'] for w in workers], gpu_names=[w['gpu_name'] for w in workers],
        wall_s=time.perf_counter() - started, registry_sha256=sha(out / 'RUN_REGISTRY.csv')))


if __name__ == '__main__':
    raise RuntimeError('Use a committed Kaggle package')
