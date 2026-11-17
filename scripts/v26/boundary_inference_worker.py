"""TRAIN K2/K3 pilots; unchanged engine, two-worker identity barriers, Kaggle only."""
import json
import multiprocessing as mp
import os
from pathlib import Path
import time
from k0_regeneration_worker import sha, save


def worker(rank, spec, stage_root, runtime, rows, barrier):
    os.environ['CUDA_VISIBLE_DEVICES'] = str(rank)
    import soundfile as sf
    import torch
    from core import Engine, Config
    from boundary_adapters import infer_clamp_policy, infer_padded, ffmpeg_provenance
    torch.set_num_threads(2)
    item_name = spec['item']
    out = Path('boundary-inference')
    engine = Engine(Path(runtime)/'runtime', 'configs/tangoflux_config.yaml',
                    str(out/'RUN_REGISTRY.csv'), spec)
    engine.load()
    single = Config.preset('EXACT', stitch='fix', vae_batch_size=1)
    carry = Config.preset('OFFICIAL', stitch='fix', vae_batch_size=1)
    mine = rows[rank::2]

    def load_input(item):
        x, sr = sf.read(Path(stage_root)/item['X_file'], dtype='float32', always_2d=True)
        assert x.shape == (1323000, 2) and sr == 44100
        return torch.from_numpy(x.T.copy())

    pin = None
    if item_name == 'k2':
        pin = ffmpeg_provenance()
        assert pin['sha256'] == spec['ffmpeg_sha256'], 'Fixture/runtime FFmpeg mismatch'
        save(out/f'ffmpeg-worker{rank}.json', pin)
    audio = load_input(mine[0])
    cached, checks = {}, []
    identity_start = time.perf_counter()
    configs = [('hard', single), ('carry_hard', carry)] if item_name == 'k2' else [('B645', single)]
    for arm, config in configs:
        baseline, base_record = engine.infer(audio, mine[0], config)
        if item_name == 'k2':
            neutral, neutral_record = infer_clamp_policy(engine, audio, mine[0], config, 'hard', pin)
        else:
            neutral, neutral_record = infer_padded(engine, audio, mine[0], config, 'none')
        check = dict(arm=arm, all_pass=bool(torch.equal(baseline, neutral)),
                     max_abs_difference=float((baseline-neutral).abs().max()),
                     baseline_run_id=base_record['run_id'], neutral_run_id=neutral_record['run_id'])
        checks.append(check)
        assert check['all_pass'], 'Neutral adapter altered baseline'
        cached[arm] = (neutral, neutral_record)
    identity = dict(worker=rank, source_id=mine[0]['source_id'], checks=checks,
                    all_pass=all(c['all_pass'] for c in checks), wall_s=time.perf_counter()-identity_start,
                    scope='Exact tensor equality before scientific variants on either GPU')
    save(out/f'identity-worker{rank}.json', identity)
    barrier.wait(timeout=900)

    if item_name == 'k3':
        # Shape probes are reused as the first source's two preregistered arms.
        for arm, padding in [('Z646', 'zero'), ('R646', 'reflect')]:
            cached[arm] = infer_padded(engine, audio, mine[0], single, padding)
        shape = dict(worker=rank, source_id=mine[0]['source_id'], all_pass=True,
                     arms={arm:dict(decoded_frames=record['decoded_frames'],
                         pad_trace=record['pad_trace'], output_frames=record['output_frames'],
                         audio_ids_length=record['audio_ids_length'],
                         original_audio_ids_restored=record['original_audio_ids_restored'])
                         for arm, (wave, record) in cached.items()})
        save(out/f'shape-worker{rank}.json', shape)
        barrier.wait(timeout=900)

    results = []
    for index, item in enumerate(mine):
        audio = load_input(item)
        folder = out/'audio'/item['id']
        folder.mkdir(parents=True)
        arms = {}
        variants = ([(p, p, single) for p in ['hard', 'peak', 'L1', 'L5']] +
                    [('carry_'+p, p, carry) for p in ['hard', 'peak', 'L1', 'L5']]
                    if item_name == 'k2' else
                    [('B645', 'none', single), ('Z646', 'zero', single), ('R646', 'reflect', single)])
        for arm, policy, config in variants:
            if index == 0 and arm in cached:
                wave, record = cached[arm]
            elif item_name == 'k2':
                wave, record = infer_clamp_policy(engine, audio, item, config, policy, pin)
            else:
                wave, record = infer_padded(engine, audio, item, config, policy)
            if item_name == 'k2':
                assert all(t['post_policy']['whole']['peak']<=1. for t in record['raw_decoder_ranges']), 'Engine clamp would silently alter replacement policy'
            assert wave.shape == (1, 2, 1323000) and torch.isfinite(wave).all()
            path = folder/(arm+'.wav')
            begin = time.perf_counter()
            sf.write(path, wave[0].T.numpy(), 44100, subtype='FLOAT')
            record.update(export_s=time.perf_counter()-begin, arm=arm,
                          source_id=item['source_id'], selection_half=item['source_id'] in spec['source_ids'][:8])
            record['pipeline_s_including_export'] = record['wall_s']+record['export_s']
            save(out/'records'/(item['id']+'-'+arm+'.json'), record)
            arms[arm] = dict(file=str(path.relative_to(out)), sha256=sha(path), record=record)
        row = dict(item_id=item['id'], source_id=item['source_id'], vocal_class=item['vocal_class'],
                   group=item['group'], stratum=item['stratum'], arms=arms)
        save(out/'records'/(item['id']+'-exports.json'), row)
        results.append(row)
        print('BOUNDARY_INFERRED', item_name, item['id'], len(results), flush=True)
    save(out/f'worker{rank}.json', dict(rows=results, model_load_s=engine.load_seconds))


def main(spec):
    assert Path('/kaggle/input').exists() and spec['item'] in ['k2', 'k3']
    started = time.perf_counter()
    out = Path('boundary-inference')
    out.mkdir()
    stages = [p for p in Path('/kaggle/input').rglob('fresh-stage/result.json') if sha(p)==spec['stage_sha256']]
    runtimes = [p.parent for p in Path('/kaggle/input').rglob('k0-stage/result.json') if sha(p)==spec['runtime_sha256']]
    assert len(stages) == len(runtimes) == 1
    stage = json.loads(stages[0].read_text())
    assert stage['status']=='COMPLETE_FRESH_TRAIN_STAGING' and stage['item']==spec['item']
    assert stage['phase']=='pilot' and stage['cohort_sha256']==spec['cohort_sha256']
    assert [r['source_id'] for r in stage['rows']]==spec['source_ids'] and stage['n_sources']==16
    for item in stage['rows']:
        assert item['official_split']=='train'
        for role in ['C','X']:
            assert sha(stages[0].parent/item[role+'_file'])==item[role+'_sha256']
    for pin in json.loads((runtimes[0]/'result.json').read_text())['assets']:
        assert sha(runtimes[0]/pin['path'])==pin['sha256']
    ctx = mp.get_context('spawn')
    barrier = ctx.Barrier(2)
    processes = [ctx.Process(target=worker, args=(rank,spec,str(stages[0].parent),str(runtimes[0]),stage['rows'],barrier)) for rank in range(2)]
    for proc in processes: proc.start()
    for proc in processes: proc.join()
    assert all(p.exitcode==0 for p in processes), 'Boundary worker failed; retain partial evidence'
    rows = [row for rank in range(2) for row in json.loads((out/f'worker{rank}.json').read_text())['rows']]
    assert len(rows)==16 and {r['source_id'] for r in rows}==set(spec['source_ids'])
    identity = [json.loads((out/f'identity-worker{rank}.json').read_text()) for rank in range(2)]
    assert all(r['all_pass'] for r in identity)
    shape = [json.loads((out/f'shape-worker{rank}.json').read_text()) for rank in range(2)] if spec['item']=='k3' else []
    wall = time.perf_counter()-started
    save(out/'result.json', dict(status='COMPLETE_BOUNDARY_PILOT_INFERENCE', item=spec['item'], rows=rows,
        n_items=16,n_sources=16,source_ids=spec['source_ids'],identity_checks=identity,shape_checks=shape,
        arms_per_source=8 if spec['item']=='k2' else 3,wall_s=wall,gpu_h=2*wall/3600,
        model_load_s_by_worker=[json.loads((out/f'worker{r}.json').read_text())['model_load_s'] for r in range(2)],
        cohort_sha256=spec['cohort_sha256'],stage_sha256=spec['stage_sha256'],registry_sha256=sha(out/'RUN_REGISTRY.csv'),
        training_steps=0,official_split='train',verdict='NOT_SCORED',clean_used_for_generation=False))
