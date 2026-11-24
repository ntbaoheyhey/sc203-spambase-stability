"""Private K7b pilot on already gated, locked TRAIN proxy sources."""
import hashlib
import json
import multiprocessing as mp
import os
from pathlib import Path
import time
from k0_regeneration_worker import sha, save


def worker(rank, spec, stage_root, runtime, staged_rows, barrier):
    os.environ['CUDA_VISIBLE_DEVICES'] = str(rank)
    import numpy as np
    import soundfile as sf
    import torch
    from core import Engine, Config
    from runlog import append_run
    from k7_latent_adapter import generator_source
    from k7_latent_inference import initialize, identity, infer_arm
    torch.set_num_threads(2)
    out = Path('latent-inference'); indexed = {r['id']: r for r in staged_rows}
    engine = Engine(Path(runtime)/'runtime', 'configs/tangoflux_config.yaml', str(out/'RUN_REGISTRY.csv'), spec)
    engine.load(); source = generator_source(Path('model.py').read_text())
    mine = spec['source_ids'][rank::2]
    def assemble(sid):
        pins = [r for r in spec['cohort']['long_proxy_rows'] if r['source_id'] == sid]
        assert len(pins) == 3 and len({r['id'] for r in pins}) == 3
        waves = {}
        for role in ['C', 'X']:
            pieces = []
            for pin in pins:
                row = indexed[pin['id']]; path = Path(stage_root)/row[role+'_file']
                assert sha(path) == row[role+'_sha256'] and row['official_split'] == 'train'
                wave, sr = sf.read(path, dtype='float32', always_2d=True)
                assert sr == 44100 and wave.shape == (1323000, 2) and np.isfinite(wave).all()
                pieces.append(wave)
            waves[role] = np.concatenate(pieces)
        return dict(indexed[pins[0]['id']], id=sid+'-long-proxy'), pins, waves
    first, _, data = assemble(mine[0])
    initial, plan, _ = initialize(engine, torch.from_numpy(data['X'].T.copy()))
    proof = identity(engine, initial, plan, first['prompt'], source)
    proof.update(worker=rank, source_id=mine[0], adapter_source_sha256=sha('k7_latent_adapter.py'),
                 method_source_sha256=hashlib.sha256(source.encode()).hexdigest())
    identity_item = dict(first, outputs_ref=spec['kernel_ref']+f'/latent-inference/identity-worker{rank}.json')
    proof['run_id'] = append_run(out/'RUN_REGISTRY.csv', spec,
        Config.preset('EXACT', stitch='fix', vae_batch_size=1), identity_item, proof['wall_s'],
        dict(operation='K7b_GPU_identity', source_id=mine[0], worker=rank,
             direct_nfe=proof['direct']['nfe'], adapted_nfe=proof['adapted']['nfe'], all_pass=proof['all_pass']))
    save(out/f'identity-worker{rank}.json', proof)
    barrier.wait(timeout=1200)
    del initial, data
    rows = []
    for sid in mine:
        begin = time.perf_counter(); item, pins, data = assemble(sid)
        folder = out/'audio'/sid; folder.mkdir(parents=True)
        for role in ['C', 'X']: sf.write(folder/(role+'.wav'), data[role], 44100, subtype='FLOAT')
        assembly_s = time.perf_counter()-begin
        initial, plan, init_trace = initialize(engine, torch.from_numpy(data['X'].T.copy()))
        arms = {}
        for arm in ['W_grid', 'L_grid']:
            wave, trace = infer_arm(engine, initial, plan, item['prompt'], source, arm, init_trace['initialization_s'])
            assert trace['initial_hashes'] == init_trace['initial_hashes']
            path = folder/(arm+'.wav'); begin = time.perf_counter()
            sf.write(path, wave[0].T.numpy(), 44100, subtype='FLOAT')
            trace['export_s'] = time.perf_counter()-begin
            trace['pipeline_s_including_export'] = trace['pipeline_s_before_export']+trace['export_s']
            registry_item = dict(item, outputs_ref=spec['kernel_ref']+'/latent-inference/audio/'+sid+'/'+arm+'.wav')
            trace['run_id'] = append_run(out/'RUN_REGISTRY.csv', spec,
                Config.preset('EXACT', stitch='fix', vae_batch_size=1), registry_item,
                trace['pipeline_s_including_export'],
                dict(operation='K7b_matched_latent_proxy', source_id=sid, arm=arm, nfe=trace['flow']['nfe'],
                     natural_contiguous_90s=False, runtime_shared_initialization=True))
            arms[arm] = dict(file=str(path.relative_to(out)), sha256=sha(path), record=trace)
        row = dict(source_id=sid, item_id=item['id'], item_ids=[p['id'] for p in pins],
            vocal_class=item['vocal_class'], prompt=item['prompt'], input_groups=[p['group'] for p in pins],
            arms=arms, initialization=init_trace, input_assembly_s=assembly_s,
            common_frames=3966960, original_frames=3969000, natural_contiguous_90s=False,
            files=[dict(path=str(p.relative_to(out)), sha256=sha(p), bytes=p.stat().st_size)
                   for p in sorted(folder.glob('*.wav'))])
        rows.append(row); save(out/'records'/(sid+'.json'), row)
        print('K7_LATENT_PROXY_INFERRED', sid, flush=True)
        del initial, data
    save(out/f'worker{rank}.json', dict(rows=rows, model_load_s=engine.load_seconds))


def main(spec):
    assert Path('/kaggle/input').exists() and spec['item'] == 'k7b'
    scale = spec.get('phase') == 'scale'
    if scale:
        from k7_scale_plan import scale_plan
        assert scale_plan(spec['cohort'], spec['pilot_gate'], spec['scale_part']) == spec['plan']
        assert spec['source_ids'] == spec['plan']['source_ids']
    started = time.perf_counter(); out = Path('latent-inference'); out.mkdir()
    def find(relative, digest):
        hits = [p for p in Path('/kaggle/input').rglob(relative) if sha(p) == digest]
        assert len(hits) == 1
        return hits[0]
    stage = find('fresh-stage/result.json', spec['stage_sha256'])
    runtime = find('k0-stage/result.json', spec['runtime_sha256'])
    staged = json.loads(stage.read_text())
    assert staged['status'] == 'COMPLETE_FRESH_TRAIN_STAGING'
    assert staged['item'] == 'k7' and staged['phase'] == ('scale_proxy' if scale else 'long_proxy')
    if scale: assert staged['scale_part'] == spec['scale_part']
    assert staged['cohort_sha256'] == spec['cohort_sha256'] and staged['n_sources'] == 16
    assert {r['source_id'] for r in staged['rows']} == set(spec['source_ids'])
    if not scale: assert spec['source_ids'] == spec['cohort']['pilot_source_ids']
    for row in json.loads(runtime.read_text())['assets']:
        assert sha(runtime.parent/row['path']) == row['sha256']
    ctx = mp.get_context('spawn'); barrier = ctx.Barrier(2)
    processes = [ctx.Process(target=worker, args=(rank, spec, str(stage.parent), str(runtime.parent),
                  staged['rows'], barrier)) for rank in range(2)]
    for p in processes: p.start()
    for p in processes: p.join()
    assert all(p.exitcode == 0 for p in processes), 'Keep partial evidence; no automatic retry'
    workers = [json.loads((out/f'worker{rank}.json').read_text()) for rank in range(2)]
    proofs = [json.loads((out/f'identity-worker{rank}.json').read_text()) for rank in range(2)]
    rows = [r for w in workers for r in w['rows']]
    assert all(p['all_pass'] for p in proofs) and len(rows) == 16
    assert {r['source_id'] for r in rows} == set(spec['source_ids'])
    import csv
    with (out/'RUN_REGISTRY.csv').open() as stream:
        registry = list(csv.DictReader(stream))
    expected_runs = {p['run_id'] for p in proofs} | {v['record']['run_id'] for r in rows for v in r['arms'].values()}
    assert len(registry) == len(expected_runs) == 34
    assert {r['run_id'] for r in registry} == expected_runs
    elapsed = time.perf_counter()-started
    save(out/'result.json', dict(status='COMPLETE_K7_LATENT_SCALE_PART_INFERENCE' if scale else 'COMPLETE_K7_LATENT_PILOT_INFERENCE', item='k7b',
        phase='scale' if scale else 'pilot', source_ids=spec['source_ids'], n_sources=16, rows=rows,
        identity_checks=proofs, cohort_sha256=spec['cohort_sha256'], stage_sha256=spec['stage_sha256'],
        model_load_s_by_worker=[w['model_load_s'] for w in workers], wall_s=elapsed, gpu_h=2*elapsed/3600,
        prerequisite_results=spec['prerequisite_results'], registry_sha256=sha(out/'RUN_REGISTRY.csv'),
        plan=spec.get('plan'), scale_part=spec.get('scale_part'), pilot_gate_sha256=spec.get('pilot_gate_sha256'),
        training_steps=0, official_split='train', quality_verdict='NOT_SCORED',
        natural_contiguous_90s=False, source_hashes=spec['source_hashes']))
