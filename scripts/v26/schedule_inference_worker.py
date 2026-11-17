"""K5 paired ten-NFE schedules, with two-GPU identity before scientific arms."""
import csv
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
    from schedule_adapter import infer_scheduled
    torch.set_num_threads(2)
    out = Path('schedule-inference')
    engine = Engine(Path(runtime)/'runtime', 'configs/tangoflux_config.yaml',
                    str(out/'RUN_REGISTRY.csv'), spec)
    engine.load()
    config = Config.preset('EXACT', stitch='fix', vae_batch_size=1)
    source = Path('scheduled_flow_source.txt').read_text()
    assert sha('scheduled_flow_source.txt') == spec['patch_sha256']
    mine = rows[rank::2]

    def load_input(item):
        x, sr = sf.read(Path(stage_root)/item['X_file'], dtype='float32', always_2d=True)
        assert x.shape == (1323000, 2) and sr == 44100
        return torch.from_numpy(x.T.copy())

    audio = load_input(mine[0])
    started = time.perf_counter()
    baseline, base_record = engine.infer(audio, mine[0], config)
    neutral, neutral_record = infer_scheduled(engine, audio, mine[0], config, 'U10', source)
    identity = dict(worker=rank, source_id=mine[0]['source_id'],
        all_pass=bool(torch.equal(baseline, neutral)),
        max_abs_difference=float((baseline-neutral).abs().max()),
        baseline_run_id=base_record['run_id'], neutral_run_id=neutral_record['run_id'],
        baseline_wall_s=base_record['wall_s'], neutral_wall_s=neutral_record['wall_s'],
        wall_s=time.perf_counter()-started,
        scope='Uniform adapter tensor equality to pinned original on each GPU before either nonuniform arm')
    save(out/f'identity-worker{rank}.json', identity)
    assert identity['all_pass'], 'Uniform schedule adapter changed official output'
    barrier.wait(timeout=900)
    results = []
    for index, item in enumerate(mine):
        audio = load_input(item)
        folder = out/'audio'/item['id']
        folder.mkdir(parents=True)
        arms = {}
        for mesh in ['U10', 'T10', 'R10']:
            if index == 0 and mesh == 'U10':
                wave, record = neutral, neutral_record
            else:
                wave, record = infer_scheduled(engine, audio, item, config, mesh, source)
            assert wave.shape == (1, 2, 1323000) and torch.isfinite(wave).all()
            assert record['decoded_frames'] == [1320960] and record['nfe'] == 10
            assert record['method_restored'] and record['mesh'] == mesh
            path = folder/(mesh+'.wav')
            begin = time.perf_counter()
            sf.write(path, wave[0].T.numpy(), 44100, subtype='FLOAT')
            record.update(export_s=time.perf_counter()-begin, arm=mesh, source_id=item['source_id'],
                selection_half=item['source_id'] in spec['source_ids'][:8],
                runtime_scope='Engine wall includes schedule grid and NFE instrumentation; export added separately')
            record['pipeline_s_including_export'] = record['wall_s']+record['export_s']
            save(out/'records'/(item['id']+'-'+mesh+'.json'), record)
            arms[mesh] = dict(file=str(path.relative_to(out)), sha256=sha(path), record=record)
        row = dict(item_id=item['id'], source_id=item['source_id'], vocal_class=item['vocal_class'],
            group=item['group'], stratum=item['stratum'], arms=arms)
        save(out/'records'/(item['id']+'-exports.json'), row)
        results.append(row)
        print('SCHEDULE_INFERRED', item['id'], len(results), flush=True)
    save(out/f'worker{rank}.json', dict(rows=results, model_load_s=engine.load_seconds))


def main(spec):
    assert Path('/kaggle/input').exists() and spec['item'] == 'k5'
    started = time.perf_counter()
    out = Path('schedule-inference'); out.mkdir()
    stages = [p for p in Path('/kaggle/input').rglob('fresh-stage/result.json') if sha(p)==spec['stage_sha256']]
    runtimes = [p.parent for p in Path('/kaggle/input').rglob('k0-stage/result.json') if sha(p)==spec['runtime_sha256']]
    assert len(stages) == len(runtimes) == 1
    stage = json.loads(stages[0].read_text())
    assert stage['status']=='COMPLETE_FRESH_TRAIN_STAGING' and stage['item']=='k5'
    assert stage['phase']=='pilot' and stage['cohort_sha256']==spec['cohort_sha256']
    assert [r['source_id'] for r in stage['rows']]==spec['source_ids'] and stage['n_sources']==16
    for item in stage['rows']:
        assert item['official_split']=='train'
        for role in ['C', 'X']:
            assert sha(stages[0].parent/item[role+'_file'])==item[role+'_sha256']
    for pin in json.loads((runtimes[0]/'result.json').read_text())['assets']:
        assert sha(runtimes[0]/pin['path'])==pin['sha256']
    for name in ['scheduled_flow_source.txt', 'scheduled_flow.diff']:
        (out/name).write_bytes(Path(name).read_bytes())
    ctx = mp.get_context('spawn'); barrier = ctx.Barrier(2)
    processes = [ctx.Process(target=worker, args=(r,spec,str(stages[0].parent),str(runtimes[0]),stage['rows'],barrier)) for r in range(2)]
    for proc in processes: proc.start()
    for proc in processes: proc.join()
    assert all(p.exitcode==0 for p in processes), 'K5 worker failed; retain partial evidence'
    workers = [json.loads((out/f'worker{r}.json').read_text()) for r in range(2)]
    rows = [row for w in workers for row in w['rows']]
    assert len(rows)==16 and {r['source_id'] for r in rows}==set(spec['source_ids'])
    identity = [json.loads((out/f'identity-worker{r}.json').read_text()) for r in range(2)]
    assert all(r['all_pass'] for r in identity)
    bindings = {a['record']['run_id']:dict(mesh=mesh,source_id=row['source_id'],purpose='paired_science',nfe=10)
                for row in rows for mesh,a in row['arms'].items()}
    for check in identity:
        bindings[check['baseline_run_id']]=dict(mesh='original_uniform',source_id=check['source_id'],purpose='identity_control',nfe=10)
    registry = out/'RUN_REGISTRY.csv'
    with registry.open() as stream:
        reader=csv.DictReader(stream);fields=reader.fieldnames;logs=list(reader)
    assert len(logs)==50 and {r['run_id'] for r in logs}==set(bindings)
    for row in logs:
        params=json.loads(row['other_params_json']);params.update(bindings[row['run_id']])
        row['other_params_json']=json.dumps(params,sort_keys=True)
    with registry.open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(logs)
    wall=time.perf_counter()-started
    save(out/'result.json', dict(status='COMPLETE_SCHEDULE_PILOT_INFERENCE',item='k5',phase='pilot',
        rows=rows,n_items=16,n_sources=16,source_ids=spec['source_ids'],arms_per_source=3,
        identity_checks=identity,wall_s=wall,gpu_h=2*wall/3600,
        model_load_s_by_worker=[w['model_load_s'] for w in workers],
        cohort_sha256=spec['cohort_sha256'],stage_sha256=spec['stage_sha256'],
        fixture_sha256=spec['fixture_sha256'],patch_sha256=spec['patch_sha256'],
        registry_sha256=sha(registry),training_steps=0,official_split='train',
        verdict='NOT_SCORED',clean_used_for_generation=False))
